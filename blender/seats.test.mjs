/** What the seats' tests share: the parts list against the file, and where things are in a pose, in the car's mm as [left, up, front]. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { follow } from './couplings.mjs';
import { badJoints, open } from './gltf.mjs';
import { nodesOf, poseOf } from './motions.mjs';

const root = join(import.meta.dirname, '..');
export const ROWS = JSON.parse(readFileSync(join(import.meta.dirname, 'seats.json'), 'utf8'));

export async function seats(file, assemblies) {
	const { nodes, bounds } = await open(file);
	const parts = JSON.parse(readFileSync(join(root, 'parts/interior.json'), 'utf8')).assemblies.filter(({ id }) => assemblies.includes(id)).flatMap((one) => one.parts ?? []);
	const mine = parts.filter((part) => (part.nodes ?? []).some((name) => nodes.has(name)));
	const rest = new Map([...nodes].map(([name, node]) => [name, [node.getRotation(), node.getTranslation()]]));
	/** Puts the nodes where these joints, and all that follow them, put them. `{}` is at rest again. */
	const pose = (joints) => {
		for (const [name, [turn, at]] of rest) nodes.get(name).setRotation(turn).setTranslation(at);
		for (const [name, { turn = 0, about = [1, 0, 0], slide }] of Object.entries(poseOf(follow(joints)))) {
			const node = nodes.get(name);
			if (!node) continue;
			const [half, at] = [(turn * Math.PI) / 360, rest.get(name)[1]];
			node.setRotation([...about.map((one) => one * Math.sin(half)), Math.cos(half)]).setTranslation(at.map((value, k) => value + slide[k]));
		}
	};
	/** All of some nodes' box in the car's mm. */
	const box = (...names) => {
		const all = names.map((name) => bounds(name));
		return { min: [0, 1, 2].map((k) => 1000 * Math.min(...all.map(({ min }) => min[k]))), max: [0, 1, 2].map((k) => 1000 * Math.max(...all.map(({ max }) => max[k]))) };
	};
	return { nodes, bounds, parts: mine, pose, box,
		agrees() {
			assert.deepEqual(badJoints(nodes), []);
			for (const part of mine) {
				assert.deepEqual(part.nodes.filter((name) => !nodes.has(name)), [], part.id);
				for (const motion of part.motion ?? []) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
			}
		}
	};
}

/** Whether each belt's tongue ends up in its buckle, and whether the parts list says the same as the build's belts.json. */
export function buckles(it, folder, pairs) {
	const belts = JSON.parse(readFileSync(join(folder, 'belts.json'), 'utf8'));
	const couplings = new Map(JSON.parse(readFileSync(join(root, 'parts/couplings.json'), 'utf8')).map((one) => [one.id, one]));
	for (const [name, belt] of Object.entries(belts)) for (const what of ['round', 'tongue', 'lap', 'spool']) if (belt[what]) assert.deepEqual(couplings.get(`${name}-${what}-by-pull`)?.points.value, belt[what], `${name}: run node blender/belts.mjs`);
	for (const [name, buckle] of pairs) {
		it.pose({ [`${name}-pull`]: belts[name.replace('right', 'left')].far });
		const [tongue, box] = [it.box(`look-${name}-tongue`), it.box(`look-${buckle}-button`)];
		const gap = Math.hypot(...[0, 1, 2].map((k) => Math.max(0, tongue.min[k] - box.max[k], box.min[k] - tongue.max[k])));
		assert.ok(gap < 1, `${name} ends ${gap.toFixed(0)} mm from its buckle`);
		// And wherever the seat stands: at both ends of each joint that moves it.
		const limits = new Map(it.parts.flatMap((part) => part.motion ?? []).map(({ id, limits }) => [id, limits]));
		for (const { inputs: [pull, seat] } of [...couplings.values()].filter(({ id }) => id.startsWith(`${name}-`) && id.endsWith('-by-seat'))) for (const end of ['min', 'max']) {
			it.pose({ [pull]: belts[name.replace('right', 'left')].far, [seat]: limits.get(seat)[end] });
			const [a, b] = [it.box(`look-${name}-tongue`), it.box(`look-${buckle}-button`)];
			const far = Math.hypot(...[0, 1, 2].map((k) => Math.max(0, a.min[k] - b.max[k], b.min[k] - a.max[k])));
			assert.ok(far < 2, `${name} ends ${far.toFixed(0)} mm from its buckle with ${seat} at ${limits.get(seat)[end]}`);
		}
	}
	it.pose({});
}
