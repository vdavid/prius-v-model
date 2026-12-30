/**
 * Works out where parts sit from what they touch, and compares that with a finished assembly:
 *
 *   node factory/place.mjs front-corner
 *
 * contacts/<name>.json starts at one known place, `root`. Each part then lies `on` a face: the root, or a face that a part before
 * it named in `faces`. `from` and `to` are how far it reaches from there along the axis, `at` or `circle` (radius, degrees from the
 * front, up is 90) its place across it, both from the root's axis. A `shape` from shapes.json sits with its `seat` there, and its
 * head looks `way`. Millimeters in the car's axes.
 */
import { readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { open } from '../blender/gltf.mjs';
import { assembly } from '../blender/stills.mjs';

const read = (name) => JSON.parse(readFileSync(join(import.meta.dirname, name), 'utf8'));

/** Each part's reach along the axis, and its place across it where that's known. */
export function solve({ root, axis, parts }, shapes) {
	const k = 'xyz'.indexOf(axis);
	const across = [0, 1, 2].filter((other) => other !== k);
	const faces = new Map([['root', root.at[k]]]);
	return parts.map(({ node, on, from, to, faces: own = {}, at, circle, shape, way = 1, seat = 0, knows }) => {
		if (!faces.has(on)) throw new Error(`${node} lies on ${on}, and no part before it has that face`);
		const zero = faces.get(on) + seat;
		for (const [name, off] of Object.entries(own)) faces.set(`${node}.${name}`, zero + off);
		if (shape) {
			const { sizes } = shapes.find(({ id }) => id === shape) ?? {};
			if (!sizes) throw new Error(`no shape ${shape}`);
			const ends = [zero - way * sizes.length.value, zero + way * sizes.head_height.value];
			[from, to] = [Math.min(...ends) - zero, Math.max(...ends) - zero];
		}
		if (circle) at = [circle[0] * Math.sin((circle[1] * Math.PI) / 180), circle[0] * Math.cos((circle[1] * Math.PI) / 180)];
		return { node, knows, along: from === undefined ? null : [zero + from, zero + to], across: at ? across.map((other, i) => root.at[other] + at[i]) : null };
	});
}

if (import.meta.filename === process.argv[1]) {
	const contacts = read(`contacts/${process.argv[2]}.json`);
	const { bounds } = await open(resolve(assembly(contacts.assembly).file));
	const k = 'xyz'.indexOf(contacts.axis);
	const others = [0, 1, 2].filter((other) => other !== k);
	const offs = [];
	for (const { node, along, across, knows } of solve(contacts, read('shapes.json'))) {
		const { min, max } = bounds(node);
		const said = [];
		if (along) {
			const off = [along[0] - min[k] * 1000, along[1] - max[k] * 1000];
			said.push(`ends off by ${off.map((v) => v.toFixed(1)).join(' and ')} mm`);
			offs.push(...off.map(Math.abs));
		}
		if (across) {
			const off = Math.hypot(...others.map((other, i) => across[i] - ((min[other] + max[other]) / 2) * 1000));
			said.push(`middle off by ${off.toFixed(1)} mm`);
			offs.push(off);
		}
		console.log(`${node.padEnd(28)} ${said.join(', ').padEnd(56)} ${knows}`);
	}
	offs.sort((a, b) => a - b);
	console.log(`${offs.length} places: half are within ${offs[offs.length >> 1].toFixed(1)} mm of the finished model, all within ${offs.at(-1).toFixed(1)} mm`);
}
