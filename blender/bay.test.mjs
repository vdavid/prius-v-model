/** What the engine bay's tests share. Places are in the bay's millimeters, as in docs/measurements/engine-bay.md. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { badJoints, open } from './gltf.mjs';
import { nodesOf } from './motions.mjs';

const root = join(import.meta.dirname, '..');
const layout = JSON.parse(readFileSync(join(root, 'assemblies/spark-plug-area/layout.json'), 'utf8'));
/** From the file's meters to the bay's millimeters. */
export const toBay = ([x, y, z]) => [x * 1000, y * 1000 - layout.lift, z * 1000 + layout.axle + (layout.back ?? 0)];

/** The parts of some assemblies in the list. `only` keeps these of the last assembly, whose others are in another file. */
export function listed(system, ids, only) {
	const { assemblies } = JSON.parse(readFileSync(join(root, 'parts', `${system}.json`), 'utf8'));
	const found = ids.map((id) => assemblies.find((one) => one.id === id).parts);
	return [...found.slice(0, only ? -1 : undefined).flat(), ...(only ? found.at(-1).filter(({ id }) => only.includes(id)) : [])];
}

export async function bay(file) {
	const { nodes, bounds } = await open(file);
	const at = (name) => {
		assert.ok(nodes.has(name), `no node ${name}`);
		return toBay(nodes.get(name).getWorldTranslation());
	};
	return {
		nodes, at,
		near(name, wanted, within) {
			const found = at(name);
			const off = Math.hypot(...found.map((value, k) => value - wanted[k]));
			assert.ok(off <= within, `${name} is ${off.toFixed(1)} mm from ${wanted}: ${found.map((value) => value.toFixed(0))}`);
		},
		box(...names) {
			const all = names.map((name) => bounds(name)).map(({ min, max }) => [toBay(min), toBay(max)]);
			return { min: [0, 1, 2].map((k) => Math.min(...all.map(([low]) => low[k]))), max: [0, 1, 2].map((k) => Math.max(...all.map(([, high]) => high[k]))) };
		},
		agrees(parts) {
			assert.deepEqual(badJoints(nodes), []);
			assert.deepEqual(parts.flatMap((part) => part.nodes ?? []).filter((name) => !nodes.has(name)), [], 'in the list, but not in the file');
			for (const part of parts) for (const motion of part.motion ?? []) if (part.nodes) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
		}
	};
}
