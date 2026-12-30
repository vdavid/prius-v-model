/** The joints from the parts list (docs/format.md), for posing the model and checking its nodes. */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const folder = join(import.meta.dirname, '../parts');

/** Every part by id. */
export function parts() {
	const found = new Map();
	for (const file of existsSync(folder) ? readdirSync(folder).filter((f) => f.endsWith('.json')) : []) {
		const { assemblies = [] } = JSON.parse(readFileSync(join(folder, file), 'utf8'));
		for (const part of assemblies.flatMap(({ parts = [] }) => parts)) found.set(part.id, part);
	}
	return found;
}

/** Every joint by id: `{ part, node or nodes, joint, axis: { value }, limits, … }`. */
export function motions() {
	return new Map([...parts().values()].flatMap((part) => (part.motion ?? []).map((motion) => [motion.id, { part: part.id, ...motion }])));
}

/** The nodes that a joint moves: one, or several equal ones that each move on their own. */
export const nodesOf = ({ node, nodes = [] }) => (node ? [node, ...nodes] : nodes);

/** How a joint that stands `by` deg or mm from rest places its node: `{ turn, about, slide, scale }`, the slide in meters. */
export function place({ id, joint, axis, pitch_mm: pitch, full_mm: full }, by) {
	// Never quite 0: a shape without any thickness has no normals.
	if (joint === 'shrink') return { slide: [0, 0, 0], scale: axis.value.map((one) => 1 - Math.abs(one) * Math.min(by / full.value, 0.999)) };
	if (!axis?.value || !['turn', 'slide', 'screw'].includes(joint)) throw new Error(`${id} isn't a turn, a slide, or a screw with an axis in the parts list`);
	if (joint === 'screw' && !pitch?.value) throw new Error(`${id} has no known pitch in the parts list`);
	const along = joint === 'slide' ? by : joint === 'screw' ? (by / 360) * pitch.value : 0;
	return { ...(joint !== 'slide' && { turn: by, about: axis.value }), slide: axis.value.map((one) => (one * along) / 1000) };
}

/** `{ joint id: how far, in deg or mm }` as the `pose` of stills.mjs. `'wheel-nut-screw/wheel-nut-front-1'` moves only one of several nodes. */
export function poseOf(joints) {
	const all = motions();
	return Object.fromEntries(
		Object.entries(joints).flatMap(([id, by]) => {
			const [name, only] = id.split('/');
			const motion = all.get(name);
			const nodes = motion && nodesOf(motion).filter((node) => !only || node === only);
			if (!nodes?.length) throw new Error(`${id} has no node in the parts list`);
			return nodes.map((node) => [node, place(motion, by)]);
		})
	);
}

/**
 * Taking parts off in the real order, by `removal` in the parts list: what has to be off before is in `gone`, and the parts
 * themselves, with the fasteners that hold them, are in `out`: { node: [x, y, z] in m, the car's axes }. `others` can name
 * parts that are off as well, though nothing says that they must be.
 */
export function takenOff(ids, others = []) {
	const all = parts();
	const get = (id) => all.get(id) ?? (() => { throw new Error(`No part ${id} in the parts list`); })();
	const gone = new Set(others);
	const walk = (id) => {
		for (const before of get(id).removal?.after ?? []) if (!ids.includes(before) && !gone.has(before)) {
			gone.add(before);
			walk(before);
		}
	};
	[...ids, ...others].forEach(walk);
	for (const id of [...gone]) for (const bolt of get(id).removal?.undo ?? []) gone.add(bolt);
	const out = {};
	for (const id of ids) {
		const { nodes = [], removal: { out: way = [0, 0, 0], undo = [] } = {} } = get(id);
		for (const node of nodes) out[node] = way;
		// A bolt comes out along its axis first, and is then held 5 cm from its place.
		for (const bolt of undo) if (!gone.has(bolt)) for (const motion of get(bolt).motion ?? []) for (const node of nodesOf(motion)) out[node] = motion.axis.value.map((one) => one * 0.05);
	}
	return { gone: [...gone].flatMap((id) => get(id).nodes ?? []), out };
}
