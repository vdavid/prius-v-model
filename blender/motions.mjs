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

/** Where a place `along` a closed path lies, in mm. Straight between its points. */
export function onPath(path, along) {
	if (!path.lengths) {
		let sum = 0;
		const lengths = path.value.map((p, k) => (sum += Math.hypot(...p.map((value, i) => path.value[(k + 1) % path.value.length][i] - value))));
		Object.defineProperty(path, 'lengths', { value: lengths });
	}
	const { lengths, value: points } = path;
	const whole = lengths.at(-1);
	const at = ((along % whole) + whole) % whole;
	let k = 0;
	for (let step = 1 << Math.floor(Math.log2(points.length)); step; step >>= 1) if (k + step <= points.length && lengths[k + step - 1] <= at) k += step;
	const from = k ? lengths[k - 1] : 0;
	const t = (at - from) / (lengths[k] - from || 1);
	return points[k].map((value, i) => value + (points[(k + 1) % points.length][i] - value) * t);
}

/** Where link number `nth` of a chain stands: its first pin, and its angle around the chain's axis. */
function link({ axis, path, pitch_mm: pitch }, along) {
	const [a, b] = [onPath(path, along), onPath(path, along + pitch.value)];
	const [x, y, z] = axis.value;
	const way = b.map((value, i) => value - a[i]);
	// The two directions across the axis, in the order that makes a turn from one to the other positive.
	const [p, q] = Math.abs(x) > 0.5 ? [way[1], way[2] * x] : Math.abs(y) > 0.5 ? [way[2], way[0] * y] : [way[0], way[1] * z];
	return { at: a, angle: (Math.atan2(q, p) * 180) / Math.PI };
}

/** How a joint that stands `by` deg or mm from rest places its node, the `nth` of its nodes: `{ turn, about, slide, scale }`, the slide in meters. */
export function place({ id, joint, axis, path, pitch_mm: pitch, full_mm: full }, by, nth = 0) {
	if (joint === 'path') {
		const [rest, now] = [0, by].map((far) => link({ axis, path, pitch_mm: pitch }, nth * pitch.value + far));
		return { turn: now.angle - rest.angle, about: axis.value, slide: now.at.map((value, i) => (value - rest.at[i]) / 1000) };
	}
	// Never quite 0: a shape without any thickness has no normals.
	if (joint === 'shrink') return { slide: [0, 0, 0], scale: axis.value.map((one) => 1 - Math.abs(one) * Math.min(by / full.value, 0.999)) };
	if (!axis?.value || !['turn', 'slide', 'screw'].includes(joint)) throw new Error(`${id} isn't a turn, a slide, or a screw with an axis in the parts list`);
	if (joint === 'screw' && !pitch?.value) throw new Error(`${id} has no known pitch in the parts list`);
	const along = joint === 'slide' ? by : joint === 'screw' ? (by / 360) * pitch.value : 0;
	return { ...(joint !== 'slide' && { turn: by, about: axis.value }), slide: axis.value.map((one) => (one * along) / 1000) };
}

/** A joint's id in a pose: `'wheel-nut-screw/wheel-nut-front-1'` means only one of several nodes, `'front-strut-turn@right'` the right side's (right.mjs). */
export function readId(id) {
	const [first, only] = id.split('/');
	const right = first.endsWith('@right');
	return { name: right ? first.slice(0, -6) : first, only, right };
}

/** `{ joint id: how far, in deg or mm }` as the `pose` of stills.mjs. The ids are as in `readId`. */
export function poseOf(joints, all = motions()) {
	return Object.fromEntries(
		Object.entries(joints).flatMap(([id, by]) => {
			const { name, only, right } = readId(id);
			const motion = all.get(name);
			const nodes = motion && nodesOf(motion);
			if (!nodes?.some((node) => !only || node === only)) throw new Error(`${id} has no node in the parts list`);
			return nodes.flatMap((node, nth) => (only && node !== only ? [] : [[right ? `${node}@right` : node, place(motion, by, nth)]]));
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
		// `…-press` holds the node beside it, for the pedal's part of its way. Moving both would move it twice.
		for (const node of nodes) if (!node.endsWith('-press')) out[node] = way;
		// A bolt comes out along its axis first, and is then held 5 cm from its place.
		for (const bolt of undo) if (!gone.has(bolt)) for (const motion of get(bolt).motion ?? []) for (const node of nodesOf(motion)) out[node] = motion.axis.value.map((one) => one * 0.05);
	}
	return { gone: [...gone].flatMap((id) => get(id).nodes ?? []), out };
}
