/** The joints from the parts list (docs/format.md), for posing the model and checking its nodes. */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const folder = join(import.meta.dirname, '../parts');

/** Every joint by id: `{ part, node, joint, axis: { value }, limits, … }`. */
export function motions() {
	const found = new Map();
	for (const file of existsSync(folder) ? readdirSync(folder).filter((f) => f.endsWith('.json')) : []) {
		const { assemblies = [] } = JSON.parse(readFileSync(join(folder, file), 'utf8'));
		for (const part of assemblies.flatMap(({ parts = [] }) => parts)) for (const motion of part.motion ?? []) found.set(motion.id, { part: part.id, ...motion });
	}
	return found;
}

/** `{ joint id: how far, in deg or mm }` as the `pose` of stills.mjs. */
export function poseOf(joints) {
	const all = motions();
	return Object.fromEntries(
		Object.entries(joints).map(([id, by]) => {
			const { node, joint, axis } = all.get(id) ?? {};
			if (!node || !axis?.value || !['turn', 'slide'].includes(joint)) throw new Error(`${id} isn't a turn or a slide with a node and an axis in the parts list`);
			return [node, joint === 'turn' ? { turn: by, about: axis.value } : { slide: axis.value.map((one) => (one * by) / 1000) }];
		})
	);
}
