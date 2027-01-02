/**
 * Rains on the car, pours water into the doors, and follows it by gravity: where it stands, where it gets in, and where it runs out.
 *
 *   node blender/rain.mjs                       # all, one after the other, about a minute, and docs/rain.md with all that's wrong
 *   node blender/rain.mjs front-door-slot       # one. Names are in rain-systems.mjs
 *   node blender/rain.mjs cowl --tilt 5,0       # nose up by 5 degrees, leaning left by 0
 *
 * The leak test's cubes (voxels.mjs), and flow.mjs. What it can't see: docs/modeling.md, "Where does rain go?".
 */
import { readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { solids } from './cross.mjs';
import { drips, falls, pools, rims, run, trace } from './flow.mjs';
import { RAIN } from './rain-systems.mjs';
import { Grid } from './voxels.mjs';

const root = join(import.meta.dirname, '..');
const bare = (name) => name.replace(/^look-/, '');
const everything = () => readdirSync(join(root, 'assemblies'), { withFileTypes: true }).filter((one) => one.isDirectory() && !['details', 'hardware'].includes(one.name) && readdirSync(join(root, 'assemblies', one.name)).some((file) => file.endsWith('.glb'))).map(({ name }) => name);

/** The cubes that water starts in. */
function start(grid, pour) {
	const [nx, ny, nz] = grid.n, out = [];
	if (pour === 'sky') { for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) out.push(grid.index(x, ny - 1, z)); return out; }
	if (pour.line) { const [a, b] = pour.line; for (let k = 0; k <= 100; k++) { const i = grid.free(a.map((v, j) => v + ((b[j] - v) * k) / 100), 5); if (i >= 0) out.push(i); } return out; }
	const y = grid.cell([0, pour.y, 0])[1], [glass, sheet] = [pour.outside, pour.behind].map((name) => grid.names.indexOf(name));
	for (let z = grid.cell([0, 0, pour.z[0]])[2]; z < grid.cell([0, 0, pour.z[1]])[2]; z++) {
		// From outside inward: through the skin, to the last free cube before the glass.
		let past = false, last = -1;
		for (let x = nx - 1; x >= 0; x--) {
			const i = grid.index(x, y, z);
			if (grid.kind[i]) { if (grid.part[i] === sheet) (past = true), (last = -1); else if (grid.part[i] === glass) { if (past && last >= 0) out.push(last); break; } else last = -1; } else last = i;
		}
	}
	return out;
}

/** A hole of about 10 mm, from a place straight down through what's below it. */
export function opened(grid, low, r = 5) {
	for (let y = low[1] + r, free = 0; y > low[1] - 45 && free < 3; y -= grid.h) {
		const here = grid.cell([low[0], y, low[2]]);
		if (!grid.has(here)) break;
		free = y < low[1] - 1.5 * grid.h && !grid.kind[grid.index(...here)] ? free + 1 : 0;
		const n = Math.max(1, Math.round(r / grid.h));
		for (let dz = -n; dz <= n; dz++) for (let dx = -n; dx <= n; dx++) if (grid.has([here[0] + dx, here[1], here[2] + dz])) grid.kind[grid.index(here[0] + dx, here[1], here[2] + dz)] = 0;
	}
}

/** Holes in a fold, as the finer test `id` finds them: `drips` of 25 mm and more. Shorter ones are the cubes' own steps along a slope. */
const known = new Map();
async function holes(id) {
	if (!known.has(id)) { const { grid, flow } = await rain(id, { mesh: true }); known.set(id, foldOf(id, grid, flow)); }
	return known.get(id);
}
const foldOf = (id, grid, flow) => { const { fold } = RAIN[id].drains.find((one) => one.fold) ?? {}; return fold ? drips(grid, flow, fold).filter(({ long }) => long >= 25) : null; };

export async function rain(id, { tilt = [0, 0], voxel, mesh = false } = {}) {
	const system = RAIN[id], h = voxel ?? system.voxel;
	const pieces = await solids(system.assemblies ?? everything());
	const [low, high] = system.box;
	const grid = new Grid(low, high, h);
	const [up, left] = tilt.map((deg) => Math.tan((deg * Math.PI) / 180)), middle = low.map((v, k) => (v + high[k]) / 2);
	for (const { name, points, faces } of pieces) {
		// Small tilts as a slant: heights change, and nothing leaves its place.
		const at = up || left ? points.map((v, k) => (k % 3 === 1 ? v + (points[k + 1] - middle[2]) * up - (points[k - 1] - middle[0]) * left : v)) : points;
		grid.add(bare(name), at, faces);
	}
	for (const one of system.narrow ?? []) for (const { at } of await holes(one)) for (const side of [1, -1]) {
		// From a little inside the fold, straight down.
		const place = [at[0] * side, at[1] + h, at[2]];
		if (grid.has(grid.cell(place))) opened(grid, place, h);
	}
	const sources = start(grid, system.pour).filter((i) => !grid.kind[i]);
	if (!sources.length) throw new Error(`${id}: nothing to pour onto. Did the parts move?`);
	let rim = rims(grid), flow = run(grid, rim, sources);
	const found = { id, name: system.name, h, standing: pools(grid, rim, flow), out: falls(grid, flow, system.out), wet: flow.wet.length, ways: [], holes: foldOf(id, grid, flow) };
	if (found.holes && !known.has(id)) known.set(id, found.holes);
	for (const one of found.standing) one.on = grid.around(one.low, 2.5 * h).slice(0, 2);
	if (mesh) return Object.assign(found, { grid, flow, rim, sources });
	const again = () => ((rim = rims(grid)), (flow = run(grid, rim, sources.filter((i) => !grid.kind[i]))));
	for (const { name, box: [a, b] } of system.dry) {
		const [from, to] = [grid.cell(a), grid.cell(b)], got = [];
		let more = true;
		for (let n = 0; n < (system.most ?? 6); n++) {
			let end = -1;
			for (const i of flow.wet) { const c = grid.cell(grid.middle(i)); if (c.every((v, k) => v >= from[k] && v <= to[k])) { end = i; break; } }
			if (end < 0) { more = false; break; }
			const way = trace(grid, flow, end), between = grid.around(way.at, way.wide / 2 + 2 * h).filter((one) => one !== 'stopper').slice(0, 2);
			// A long slit between the same parts is one way in.
			const same = got.find((one) => one.between.toSorted().join() === between.toSorted().join());
			if (same) (same.spots.push(way.at), (same.wide = Math.max(same.wide, way.wide)));
			else got.push({ spots: [way.at], wide: way.wide, between });
			grid.plug(way.at, Math.max(40, 4 * h));
			again();
		}
		found.ways.push({ name, got, more });
	}
	// Would a hole in the lowest place empty it? The ones above a named drain only.
	const wanted = found.standing.filter(({ low, liters }) => liters >= 0.02 && system.drains.some(({ y }) => Math.abs(low[1] - y) < 40));
	if (wanted.length) {
		for (const { low } of wanted) opened(grid, low);
		again();
		found.after = pools(grid, rim, flow).filter(({ low }) => wanted.some((one) => Math.abs(low[1] - one.low[1]) < 40 && Math.hypot(low[0] - one.low[0], low[2] - one.low[2]) < 700)).reduce((sum, { liters }) => sum + liters, 0);
	}
	return found;
}

const at = (p) => `(${p.map((v) => Math.round(v)).join(', ')})`;
const much = (l) => (l >= 1 ? `${l.toFixed(1)} l` : `${Math.round(l * 1000)} ml`);
export function lines({ id, name, h, standing, out, ways, after, holes: found }) {
	const { drains } = RAIN[id], say = [`## ${name}`, '', `\`${id}\`, cubes of ${h} mm.`, ''];
	const big = standing.filter(({ liters }) => liters >= 0.02);
	if (big.length) say.push(`**Stands in ${big.length} place${big.length > 1 ? 's' : ''}**, the biggest first. Water leaves such a place only over its rim, so the real one is either drained at its lowest place, or not as deep:`, '', ...big.slice(0, 8).map((one) => `- ${much(one.liters)}, up to ${Math.round(one.deep)} mm deep. Lowest at ${at(one.low)}, on ${one.on.map((part) => `\`${part}\``).join(' and ') || 'nothing we know'}.${one.over ? ` Spills at ${at(one.over)}` : ''}`), '');
	else say.push('Stands nowhere.', '');
	for (const { name: where, got, more } of ways) {
		if (!got.length) { say.push(`**Stays dry**: ${where}.`, ''); continue; }
		say.push(`**Gets into ${where}** in ${more ? 'at least ' : ''}${got.length} way${got.length > 1 ? 's' : ''}:`, '', ...got.map((one) => `- through a gap of about ${one.wide} mm between ${one.between.map((part) => `\`${part}\``).join(' and ') || 'nothing'}, at ${one.spots.slice(0, 3).map(at).join(', ')}${one.spots.length > 3 ? `, and ${one.spots.length - 3} more` : ''}`), '');
	}
	if (out.length) say.push(`**Runs out below** at ${out.length} place${out.length > 1 ? 's' : ''}: ${out.slice(0, 6).map((one) => `${at(one.at)}, ${one.size.map(Math.round).join(' × ')} mm`).join('; ')}`, '');
	else say.push('**Nothing runs out below.**', '');
	for (const one of drains) {
		const near = standing.filter(({ low, liters }) => Math.abs(low[1] - one.y) < 40 && liters >= 0.02), sum = near.reduce((all, { liters }) => all + liters, 0);
		const long = (found ?? []).reduce((all, one) => all + one.long, 0);
		say.push(`- ${one.name} (${one.why}): ${sum > 0.1 ? `**missing or closed**. ${much(sum)} stand there. With a hole of 10 mm in each lowest place, ${much(after)} are left` : one.fold && found.length ? `${found.length} holes, ${found.map((hole) => `${Math.round(hole.long)} mm at ${at(hole.at)}`).join(', ')}. Else its edge is ${long < 300 ? 'shut' : '**open**'}` : out.length ? 'water runs out there' : '**nothing comes out**'}`);
	}
	if (drains.length) say.push('');
	return say;
}

if (import.meta.filename === process.argv[1]) {
	const { values, positionals } = parseArgs({ allowPositionals: true, options: { tilt: { type: 'string' }, voxel: { type: 'string' } } });
	const names = positionals.length ? positionals : Object.keys(RAIN), all = [];
	const unknown = names.filter((name) => !RAIN[name]);
	if (unknown.length) { console.error(`No rain named ${unknown.join(', ')}. There are: ${Object.keys(RAIN).join(', ')}`); process.exit(1); }
	for (const id of names) {
		const began = performance.now(), one = await rain(id, { tilt: values.tilt?.split(',').map(Number), voxel: values.voxel && Number(values.voxel) });
		for (const pool of one.standing) delete pool.cubes;
		all.push(one);
		console.log(`${lines(one).join('\n')}(${((performance.now() - began) / 1000).toFixed(0)} s)\n`);
	}
	if (!positionals.length && !values.tilt && !values.voxel) writeFileSync(join(root, 'docs/rain.md'), `${['# Where rain goes', '', 'Made by `node blender/rain.mjs`, never by hand. Water falls, spreads, fills hollows, and spills. Places are in the car\'s millimeters: left, up, front. What it can\'t see: [modeling.md](modeling.md), "Where does rain go?".', '', ...all.flatMap(lines)].join('\n').trimEnd()}\n`);
}
