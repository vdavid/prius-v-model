/**
 * Where nodes of a built assembly are, in the car's mm (left, up, front): its origin, and the box around its shape with all below it.
 *
 *   node blender/where.mjs bay-electrics-and-fluids 'booster|tank'        # nodes whose names fit
 *   node blender/where.mjs --near 330 600 900 150                         # what of all assemblies is within 150 mm of a place
 *
 * For whoever hangs a part on a neighbor's, or needs a free place. Bolts from the shared library count with their origin only, and a
 * box says nothing about hollows: two boxes that cross may still be apart.
 */
import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { open } from './gltf.mjs';

const root = join(import.meta.dirname, '..');
const files = readdirSync(join(root, 'assemblies')).flatMap((name) => readdirSync(join(root, 'assemblies', name)).filter((one) => one.endsWith('.glb')).map((one) => [name, join(root, 'assemblies', name, one)]));
const mm = (at) => at.map((one) => String(Math.round(one * 1000)).padStart(5)).join(' ');
const line = (name, node, { min, max }) => `${name.padEnd(34)} at ${mm(node.getWorldTranslation())}   box ${Number.isFinite(min[0]) ? `${mm(min)}  to ${mm(max)}` : 'none'}`;

if (process.argv[2] === '--near') {
	const [x, y, z, far] = process.argv.slice(3).map((one) => one / 1000);
	for (const [name, file] of files.filter(([name]) => name !== 'hardware')) {
		const { nodes, bounds } = await open(file);
		for (const [id, node] of nodes) {
			if (!node.getMesh()) continue;
			const box = bounds(id);
			const gap = Math.hypot(...[x, y, z].map((one, k) => Math.max(box.min[k] - one, one - box.max[k], 0)));
			if (gap <= far) console.log(`${String(Math.round(gap * 1000)).padStart(4)} mm  ${line(`${name}/${id}`, node, box)}`);
		}
	}
} else {
	const [, , assembly, fits = ''] = process.argv;
	const found = files.find(([name]) => name === assembly);
	if (!found || !existsSync(found[1])) throw new Error(`No built assembly ${assembly}. There are: ${files.map(([name]) => name).join(', ')}`);
	const { nodes, bounds } = await open(found[1]);
	for (const [name, node] of nodes) if (new RegExp(fits).test(name)) console.log(line(name, node, bounds(name)));
}
