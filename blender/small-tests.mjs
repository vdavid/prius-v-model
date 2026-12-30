/**
 * Small physical tests, a few seconds each, into docs/small-tests.md:
 *
 *   node blender/small-tests.mjs
 *
 * - Air: what stands in front of each radiator, seen straight from ahead.
 * - Chains: whether each is as long as its links, and how much slack is left.
 */
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { solids } from './cross.mjs';
import { motions } from './motions.mjs';
import { Grid } from './voxels.mjs';

const bare = (name) => name.replace(/@right$/, '').replace(/^look-/, '');

/** Of all rows of cubes that hit `target` from the front: what each meets first. `{ rows, free, by: Map(part → rows) }`. `through`: parts that let air through. */
export function ahead(grid, target, through = []) {
	const [nx, ny, nz] = grid.n, own = grid.names.indexOf(target), soft = new Set(through.map((name) => grid.names.indexOf(name)));
	const by = new Map();
	let rows = 0, free = 0;
	for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
		let first = -1;
		for (let z = nz - 1; z >= 0; z--) {
			const i = grid.index(x, y, z);
			if (!grid.kind[i]) continue;
			if (grid.part[i] === own) { rows++; if (first < 0) free++; else by.set(first, (by.get(first) ?? 0) + 1); break; }
			if (first < 0 && !soft.has(grid.part[i])) first = grid.part[i];
		}
	}
	return { rows, free, by: new Map([...by].sort((a, b) => b[1] - a[1]).map(([id, many]) => [grid.names[id], many])) };
}

/** A closed path's length in mm, against `links` of `pitch`. */
export function slack(points, pitch, links) {
	const long = points.reduce((sum, p, k) => sum + Math.hypot(...p.map((v, i) => v - points[(k + 1) % points.length][i])), 0);
	return { long, chain: links * pitch, off: links * pitch - long };
}

if (import.meta.filename === process.argv[1]) {
	const say = ['# Small physical tests', '', 'Made by `node blender/small-tests.mjs`, never by hand.', '', '## Does air reach the radiators?', '', 'Straight from ahead, in cubes of 2.5 mm: how much of each has nothing in front, and what covers the rest. Air bends around things, so a covered part still gets some. But 0% free, with the grille on top of the list, means a grille with a closed sheet behind its slats.', ''];
	const h = 2.5, grid = new Grid([-520, 180, 1500], [520, 860, 2350], h);
	for (const { name, points, faces, bolt } of await solids(['body', 'cooling', 'climate-bay', 'under-covers', 'body-shell', 'lamps', 'bay-electrics-and-fluids'])) if (!bolt) grid.add(bare(name), points, faces);
	for (const [target, through] of [['condenser', []], ['radiator', ['condenser']], ['inverter-radiator', ['condenser']]]) {
		if (!grid.names.includes(target)) { say.push(`- \`${target}\`: not there`); continue; }
		const { rows, free, by } = ahead(grid, target, through);
		say.push(`- \`${target}\`: **${Math.round((free / rows) * 100)}% free**${through.length ? ` behind the ${through.join(' and ')}, which lets air through` : ''}. Covered by ${[...by].slice(0, 5).map(([name, many]) => `\`${name}\` ${Math.round((many / rows) * 100)}%`).join(', ')}`);
	}
	say.push('', '## Are the chains as long as their way?', '', "Their ways were worked out from the number of links, so a fit only says that nobody broke it since.", '');
	for (const { id, joint, path, pitch_mm: pitch, nodes = [] } of motions().values()) if (joint === 'path') {
		const one = slack(path.value, pitch.value, nodes.length);
		say.push(`- \`${id}\`: ${nodes.length} links of ${pitch.value} mm are ${one.chain.toFixed(1)} mm, its way is ${one.long.toFixed(1)} mm. ${Math.abs(one.off) < 0.5 ? 'Fits' : one.off > 0 ? `**${one.off.toFixed(1)} mm too long**` : `**${(-one.off).toFixed(1)} mm too short: it couldn't be put on**`}`);
	}
	say.push('');
	const text = `${say.join('\n').trimEnd()}\n`;
	writeFileSync(join(import.meta.dirname, '../docs/small-tests.md'), text);
	console.log(text);
}
