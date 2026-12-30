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
	return { nodes, bounds, parts: mine,
		agrees() {
			assert.deepEqual(badJoints(nodes), []);
			for (const part of mine) {
				assert.deepEqual(part.nodes.filter((name) => !nodes.has(name)), [], part.id);
				for (const motion of part.motion ?? []) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
			}
		}
	};
}
