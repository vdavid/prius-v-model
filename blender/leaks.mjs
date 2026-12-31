/**
 * Pours a fluid into the model, and sees where it gets: leaks, what blocks it, and how much fits in.
 *
 *   node blender/leaks.mjs                          # every system, four at a time, and docs/leaks.md with all that's wrong
 *   node blender/leaks.mjs engine-coolant           # one. Names are in leak-systems.mjs, and `cylinders` is the valves' and pistons' test
 *   node blender/leaks.mjs intake-air --pictures    # also draws them: renders/leaks.webp, and single ones in .out/leaks/
 *   node blender/leaks.mjs engine-oil --fill 0.3 --tilt 10,0    # how high it stands when 30% full, nose up by 10 degrees and leaning left by 0
 *   node blender/leaks.mjs --with cooling         # every system that runs through this assembly
 *   node blender/leaks.mjs --changed              # before each push: only what changed since its last test, and ends with 1 when anything leaks
 *   node blender/leaks.mjs engine-coolant cylinders --video     # films them into private/videos/, about a minute each
 *   node blender/leaks.mjs engine-coolant --video --public      # the same with captions in Hungarian, for posts, into private/videos/hu/. `--again`: from the last test, without running it
 *   node blender/leaks.mjs --voxel 2                # smaller cubes than each system's own
 *
 * How it works, and what it can't see: docs/modeling.md, "Does it hold water?".
 */
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { CYLINDERS, LATER, SYSTEMS } from './leak-systems.mjs';
import { follow } from './couplings.mjs';
import { scene, whole } from './scene.mjs';
import { Grid, KIND, skin } from './voxels.mjs';

const root = join(import.meta.dirname, '..');
export const out = join(import.meta.dirname, '.out/leaks');
const mm = (v) => Math.round(v * 10) / 10;
export const wanted = (list) => { const tests = list.map((one) => (one.endsWith('*') ? (name) => name.startsWith(one.slice(0, -1)) : (name) => name === one)); return (name) => tests.some((test) => test(name)); };
const bounds = (points) => { const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < points.length; i++) { const k = i % 3; if (points[i] < lo[k]) lo[k] = points[i]; if (points[i] > hi[k]) hi[k] = points[i]; } return [lo, hi]; };
/** Which way is down, in the car's axes, with its nose up by `pitch` and leaning to its left by `roll` degrees. */
export const down = ([pitch = 0, roll = 0] = []) => { const [p, r] = [pitch, roll].map((v) => (v * Math.PI) / 180); return [Math.sin(r) * Math.cos(p), -Math.cos(p) * Math.cos(r), -Math.sin(p)]; };

/** The grid of a system, with all that holds its fluid in it. */
export async function gridOf(system, voxel = system.voxel) {
	const { parts } = await scene(system.assemblies, { wants: wanted(system.parts) });
	const things = whole(parts(system.joints).filter(({ name, material }) => !material.startsWith('fluid-') && !system.without?.includes(name) && !system.ignore?.includes(material)));
	// The right side of what's in the files only once, on the left.
	const both = wanted(system.mirrored ?? []);
	for (const one of things.filter(({ name }) => both(name))) things.push({ ...one, name: `${one.name}@right`, points: Float64Array.from(one.points, (v, k) => (k % 3 ? v : -v)), index: Uint32Array.from(one.index, (_, k) => one.index[k % 3 ? k + (k % 3 === 1 ? 1 : -1) : k]) });
	const boxes = new Map(things.map((one) => [one.name, bounds(one.points)]));
	const margin = (system.open ?? 20) + 3 * voxel;
	const low = [0, 1, 2].map((k) => Math.min(...[...boxes.values()].map(([lo]) => lo[k])) - margin), high = [0, 1, 2].map((k) => Math.max(...[...boxes.values()].map(([, hi]) => hi[k])) + margin);
	const grid = new Grid(low, high, voxel);
	const thin = [], turned = [];
	for (const { name, materials, points, index } of things) {
		const hollow = system.skins?.includes(name) || (materials.has('plastic-tank') && !system.walled?.includes(name));
		if (hollow) thin.push(name);
		if (insideOut(points, index)) turned.push(name);
		grid.add(name, points, index, { skin: hollow });
	}
	return { grid, things, boxes, thin, turned };
}

/** The middle of a hose near a place: the mean of all its points around, over and over. */
function axisOf(points, near) {
	let best = Infinity, at = near;
	for (let i = 0; i < points.length; i += 3) { const d = Math.hypot(points[i] - near[0], points[i + 1] - near[1], points[i + 2] - near[2]); if (d < best) [best, at] = [d, [points[i], points[i + 1], points[i + 2]]]; }
	for (let round = 0; round < 12; round++) {
		const sum = [0, 0, 0];
		let n = 0;
		for (let i = 0; i < points.length; i += 3) if (Math.hypot(points[i] - at[0], points[i + 1] - at[1], points[i + 2] - at[2]) < 28) { n++; for (let k = 0; k < 3; k++) sum[k] += points[i + k]; }
		at = sum.map((v) => v / n);
	}
	return at;
}

/** Whether a closed skin looks inward: its volume, summed up over its faces, is below 0. A skin with open edges can't tell. */
function insideOut(points, index) {
	const edges = new Map();
	const ids = new Map();
	const id = (i) => { const key = [0, 1, 2].map((k) => Math.round(points[i * 3 + k] * 20)).join(); if (!ids.has(key)) ids.set(key, ids.size); return ids.get(key); };
	let six = 0;
	for (let t = 0; t < index.length; t += 3) {
		const [a, b, c] = [index[t] * 3, index[t + 1] * 3, index[t + 2] * 3];
		six += points[a] * (points[b + 1] * points[c + 2] - points[b + 2] * points[c + 1]) - points[a + 1] * (points[b] * points[c + 2] - points[b + 2] * points[c]) + points[a + 2] * (points[b] * points[c + 1] - points[b + 1] * points[c]);
	}
	if (six >= 0) return false;
	for (let t = 0; t < index.length; t++) {
		const [a, b] = [id(index[t]), id(index[t % 3 === 2 ? t - 2 : t + 1])];
		if (a !== b) { const key = Math.min(a, b) * 4e6 + Math.max(a, b); edges.set(key, (edges.get(key) ?? 0) + (a < b ? 1 : -1)); }
	}
	return edges.values().every((sum) => sum === 0);
}

/** Whether a skin is closed all around: each edge is there once in each direction. */
const tight = new WeakMap();
function closedSkin(one) {
	if (tight.has(one)) return tight.get(one);
	const { points, index } = one, edges = new Map(), ids = new Map();
	const id = (i) => { const key = [0, 1, 2].map((k) => Math.round(points[i * 3 + k] * 20)).join(); if (!ids.has(key)) ids.set(key, ids.size); return ids.get(key); };
	for (let t = 0; t < index.length; t++) {
		const [a, b] = [id(index[t]), id(index[t % 3 === 2 ? t - 2 : t + 1])];
		if (a !== b) { const key = Math.min(a, b) * 4e6 + Math.max(a, b); edges.set(key, (edges.get(key) ?? 0) + (a < b ? 1 : -1)); }
	}
	tight.set(one, edges.values().every((sum) => sum === 0));
	return tight.get(one);
}

/** Whether a place lies in the metal of a part whose skin is closed: by how often a slanted line from there crosses it. */
function inMetal(things, boxes, at) {
	const way = [0.0137, 1, 0.0171], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
	return things.some((one) => {
		const { name, points, index } = one, [lo, hi] = boxes.get(name);
		if (at.some((v, k) => v < lo[k] || v > hi[k])) return false;
		let crossed = 0;
		for (let t = 0; t < index.length; t += 3) {
			const [i, j, k] = [index[t] * 3, index[t + 1] * 3, index[t + 2] * 3];
			// Far beside the line: most of them.
			const reach = Math.max(points[i + 1], points[j + 1], points[k + 1]) - at[1];
			if (reach < 0) continue;
			const [x, z] = [at[0] + way[0] * reach, at[2] + way[2] * reach];
			if (Math.min(points[i], points[j], points[k]) > x || Math.max(points[i], points[j], points[k]) < at[0] || Math.min(points[i + 2], points[j + 2], points[k + 2]) > z || Math.max(points[i + 2], points[j + 2], points[k + 2]) < at[2]) continue;
			const [p, q, r] = [i, j, k].map((n) => [points[n] - at[0], points[n + 1] - at[1], points[n + 2] - at[2]]);
			const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
			const [u, w, v] = [dot(way, cross(q, r)), dot(way, cross(r, p)), dot(way, cross(p, q))];
			if ((u > 0) !== (w > 0) || (w > 0) !== (v > 0)) continue;
			const n = cross(q.map((c, a) => c - p[a]), r.map((c, a) => c - p[a])), down = dot(n, way);
			if (down && dot(n, p) / down > 0) crossed += Math.sign(down);
		}
		return crossed !== 0 && closedSkin(one);
	});
}

/** A finer grid around one place, with skins only: a solid's inside takes more than what's nearby. */
function zoom(things, boxes, at, half, h) {
	const small = new Grid(at.map((v) => v - half), at.map((v) => v + half), h);
	// The grid's last cubes reach over the edge. Without the triangles there, the fluid gets out along that edge, and any thin pipe "leaks" 15 mm from where one looked.
	const reach = half + 2 * h;
	for (const { name, points, index } of things) {
		const [lo, hi] = boxes.get(name);
		if (at.some((v, k) => v + reach < lo[k] || v - reach > hi[k])) continue;
		const near = [];
		for (let t = 0; t < index.length; t += 3) {
			let ok = true;
			for (let k = 0; k < 3 && ok; k++) { const a = points[index[t] * 3 + k], b = points[index[t + 1] * 3 + k], c = points[index[t + 2] * 3 + k]; ok = Math.min(a, b, c) <= at[k] + reach && Math.max(a, b, c) >= at[k] - reach; }
			if (ok) near.push(index[t], index[t + 1], index[t + 2]);
		}
		small.add(name, points, near, { skin: true });
	}
	return small;
}

/** The same hole in cubes a fifth as big: how wide it really is, and between what. */
function measured(grid, things, boxes, hole) {
	const half = Math.min(45, Math.max(12, hole.wide / 2 + 4 * grid.h));
	const small = zoom(things, boxes, hole.at, half, Math.max(grid.h / 5, half / 60));
	const within = (i) => grid.middle(i).every((v, k) => Math.abs(v - hole.at[k]) < half - 2 * small.h);
	const last = (way) => { let end = way[0]; for (const i of way) if (within(i)) end = i; else break; return small.free(grid.middle(end), grid.h); };
	const [a, b] = [last(hole.inside), last(hole.outside)];
	if (a < 0 || b < 0 || a === b) return hole;
	const goal = new Uint8Array(small.size);
	goal[b] = 1;
	const fine = small.escape(a, small.clearance(80), goal);
	return fine ? { ...hole, at: fine.at, wide: fine.wide, between: small.around(fine.at, fine.wide / 2 + 3 * small.h).slice(0, 3) } : hole;
}

/** Closes each way out of `seed`, one after the other, and lists them. Those between the same parts are one. */
function leaksFrom(grid, things, boxes, seed, far, open, most = 150) {
	const found = [];
	for (let k = 0; k < most; k++) {
		const hole = grid.escape(seed, far, open);
		if (!hole) return { found, closed: true };
		// As wide as the air around: that's no hole, it stands in the open.
		if (hole.wide >= ((2 * far[0]) / 3 - 1) * grid.h) return { found: [], closed: false };
		const { at, wide, between = grid.around(hole.at, hole.wide / 2 + 2 * grid.h).slice(0, 3) } = measured(grid, things, boxes, hole);
		const same = found.find((one) => one.between.toSorted().join() === between.toSorted().join());
		if (same) (same.spots.push(at), wide > same.wide && Object.assign(same, { at, wide }));
		else found.push({ at, wide, between, spots: [at] });
		const id = grid.name('stopper');
		for (const i of grid.ball(hole.at, hole.wide / 2 + 1.3 * grid.h)) if (!grid.kind[i]) (grid.kind[i] = KIND.PLUG), (grid.part[i] = id), (far[i] = 0);
	}
	return { found, closed: false };
}

/** Looks through a finer grid at the places where two parts meet and only a thin wall is between a room and the outside. */
function slits(grid, things, boxes, rooms, cubes, most = 60, but = new Set(), ends = []) {
	const { h, step: [, sy, sz] } = grid;
	const deep = Math.ceil(12 / h);
	const spots = [];
	for (const i of cubes) for (const s of [1, -1, sy, -sy, sz, -sz]) {
		if (rooms[i + s] || but.has(i)) continue;
		const met = new Set();
		let j = i + s, k = 1;
		while (k <= deep && j > 0 && j < grid.size && grid.kind[j] && grid.kind[j] !== KIND.PLUG) (met.add(grid.part[j]), (j += s), k++);
		if (rooms[j] !== 1) continue;
		for (const d of [1, -1, sy, -sy, sz, -sz]) for (let t = 1; t < k; t++) for (const b of [1, 2]) { const id = grid.part[i + s * t + d * b]; if (id && grid.kind[i + s * t + d * b] !== KIND.PLUG) met.add(id); }
		if (met.size < 2) continue;
		const at = grid.middle(i + s * (k >> 1));
		if (!spots.some((one) => Math.hypot(...one.map((v, a) => v - at[a])) < 14)) spots.push(at);
		if (spots.length >= 400) break;
	}
	const found = [];
	// `narrow` has looked along its ways with smaller cubes already, and they're wider here than they are.
	const known = [...but].filter((_, k) => !(k % 3)).map((i) => grid.middle(i));
	const seen = spots.filter((at) => !known.some((one) => Math.hypot(...one.map((v, k) => v - at[k])) < 12));
	spots.splice(0, spots.length, ...seen);
	const every = Math.max(1, spots.length / most);
	const look = (at, fine) => {
		const half = 15, small = zoom(things, boxes, at, half, fine);
		// The ends that something else closes, such as a drive shaft in its seal, are closed here too.
		for (const one of ends) if (one.at.every((v, k) => Math.abs(v - at[k]) < one.r + half)) small.plug(one.at, one.r, one.name);
		// Only a big cube's middle is surely on the side that the big cube is on.
		const marks = new Uint8Array(small.size), inside = [], outside = new Uint8Array(small.size);
		const [from, to] = [grid.cell(at.map((v) => v - half + fine)), grid.cell(at.map((v) => v + half - fine))];
		for (let z = from[2]; z <= to[2]; z++) for (let y = from[1]; y <= to[1]; y++) for (let x = from[0]; x <= to[0]; x++) {
			const big = grid.has([x, y, z]) ? grid.index(x, y, z) : -1;
			const c = big < 0 || !rooms[big] || but.has(big) ? null : small.cell(grid.middle(big));
			// Right beside a wall, its middle and the small cube's may lie on different sides.
			if (!c || !small.has(c) || small.kind[small.index(...c)] || small.next(small.index(...c)).some((i) => i < 0 || small.kind[i])) continue;
			if (rooms[big] === 1) outside[small.index(...c)] = 1;
			else inside.push(small.index(...c));
		}
		if (!inside.length || !small.flood(inside, marks, 1).some((i) => outside[i])) return null;
		const hole = small.escape(inside[0], small.clearance(20), outside) ?? small.escape(inside.at(-1), small.clearance(20), outside);
		return hole && { at: hole.at, wide: hole.wide, between: small.around(hole.at, hole.wide / 2 + 3 * fine).slice(0, 3), spots: [hole.at], slit: true, way: [...hole.inside, ...hole.outside].filter((_, k) => !(k % 4)).map((i) => small.middle(i)) };
	};
	const fine = Math.min(h / 5, 0.5);
	for (let n = 0; n < spots.length; n += every) {
		// Twice, with other cubes: a line can slip through between two triangles that only meet at a point, but hardly ever at the same place again.
		// And never through a part's metal: then a big cube's middle was on the wrong side of a thin wall. With cubes of 2.4, 2.5,
		// and 2.6 mm, the coolant had seven such slits of 1 mm, each at another place.
		const hole = look(spots[Math.floor(n)], fine);
		if (!hole || hole.way.some((at) => inMetal(things, boxes, at))) continue;
		const again = look(spots[Math.floor(n)].map((v) => v + 0.31), fine * 0.87);
		if (again && !again.way.some((at) => inMetal(things, boxes, at))) found.push({ ...hole, way: undefined });
	}
	return { looked: Math.ceil(spots.length / every), of: spots.length, found };
}

/**
 * A way that's narrower than the cubes, such as a radiator's tube or an oil way: looked at in small pieces with cubes of `voxel`, from one end of
 * `line` to the other. When it's open and tight, a row of big cubes is opened along it, walled in, so that the rest of the test runs through it.
 * `liters`: what it holds.
 */
function narrow(grid, things, boxes, { in: part, line, voxel, r = 8, inRoom = 0, mouth = 2.5 * grid.h + r / 2 }) {
	const wanted = things.filter(({ name }) => [part].flat().some((one) => (one.endsWith('*') ? name.startsWith(one.slice(0, -1)) : name === one)));
	const spots = [], steps = Math.max(8, r * 1.5);
	line.slice(1).forEach((b, k) => { const a = line[k], n = Math.max(1, Math.ceil(Math.hypot(...b.map((v, i) => v - a[i])) / steps)); for (let i = k ? 1 : 0; i <= n; i++) spots.push(a.map((v, j) => v + ((b[j] - v) * i) / n)); });
	// How far each place is from the nearer end, along the way.
	const gone = [0];
	for (let k = 1; k < spots.length; k++) gone.push(gone[k - 1] + Math.hypot(...spots[k].map((v, i) => v - spots[k - 1][i])));
	const between = (k) => k > 1 && k < spots.length - 1 && gone[k - 1] >= inRoom && gone.at(-1) - gone[k] >= inRoom;
	let liters = 0;
	for (let k = 1; k < spots.length; k++) {
		const [a, b] = [spots[k - 1], spots[k]];
		const at = a.map((v, i) => (v + b[i]) / 2), long = Math.hypot(...b.map((v, i) => v - a[i])), way = b.map((v, i) => (v - a[i]) / long);
		const small = zoom(wanted, boxes, at, long / 2 + r, voxel);
		const [from, to] = [small.free(a, r / 2), small.free(b, r / 2)];
		if (from < 0 || to < 0) return { stuck: from < 0 ? a : b, what: small.around(from < 0 ? a : b, 3)[0] };
		const off = (i) => { const [x, y, z] = small.middle(i), a = x - at[0], b = y - at[1], c = z - at[2], t = a * way[0] + b * way[1] + c * way[2]; return [t, Math.hypot(a - way[0] * t, b - way[1] * t, c - way[2] * t)]; };
		const marks = new Uint8Array(small.size), wet = small.flood([from], marks, 1, (i) => !small.kind[i] && Math.abs(off(i)[0]) < long / 2 + voxel * 2);
		if (!marks[to]) return { stuck: at, what: small.around(at, r / 2)[0] };
		// Both ends open into rooms, so only in between has it to stay close to its line.
		if (between(k) && wet.some((i) => off(i)[1] > r)) return { leak: at };
		// Next to a room, what's wet is mostly the room's.
		if (between(k)) liters += (wet.length * voxel ** 3 * (long / (long + 4 * voxel))) / 1e6;
	}
	const row = new Set(), ends = [spots[0], spots.at(-1)];
	for (let k = 1; k < spots.length; k++) {
		// Stairs through faces, never through corners.
		let c = grid.cell(spots[k - 1]);
		const goal = grid.cell(spots[k]);
		row.add(grid.index(...c));
		while (c.some((v, i) => v !== goal[i])) { const i = c.map((v, j) => Math.abs(goal[j] - v) / (Math.abs(goal[j] - grid.cell(spots[k - 1])[j]) || 1)).reduce((best, v, j, all) => (v > all[best] ? j : best), 0); c[i] += Math.sign(goal[i] - c[i]); row.add(grid.index(...c)); }
	}
	const id = grid.name([part].flat()[0].replace('*', ''));
	for (const i of row) { grid.kind[i] = 0; const m = grid.middle(i); if (ends.every((one) => Math.hypot(...one.map((v, j) => v - m[j])) > mouth)) for (const j of grid.next(i)) if (j >= 0 && !grid.kind[j] && !row.has(j)) (grid.kind[j] = KIND.WALL), (grid.part[j] = id); }
	return { liters, row };
}

/**
 * In which order a pumped fluid or air gets everywhere: from its places `from`, never through the balls `gates`, and at last through
 * those that are `late`. For each cube how much is full by then (0 to 1), and how far it has come (m). `level`: nothing above that counts, in the part `full.in`.
 */
function flowing(grid, places, { from, gates = [] }, skip) {
	const shut = new Map(), away = new Map(), order = [];
	gates.forEach(({ at, r, late }, k) => grid.ball(at, r).forEach((i) => shut.set(i, late ? k : -1)));
	const put = (i, far) => { if (!grid.kind[i] && !away.has(i) && !skip(i)) (away.set(i, far), order.push(i)); };
	for (const name of [from].flat()) put(places[name].cube, 0);
	let k = 0;
	const run = () => { for (; k < order.length; k++) for (const j of grid.next(order[k])) if (j >= 0 && !(shut.get(j) >= -1)) put(j, away.get(order[k]) + grid.h / 1000); };
	run();
	// What's left behind the late ones, in their order.
	gates.forEach(({ late }, n) => { if (!late) return; for (const [i, which] of shut) if (which === n) shut.delete(i); for (let i = 0, all = order.length; i < all; i++) for (const j of grid.next(order[i])) if (j >= 0 && !(shut.get(j) >= -1)) put(j, away.get(order[i]) + grid.h / 1000); run(); });
	return { order, away };
}

/** `cells`: also gives back the `grid`, its rooms as `lists` of cubes, and the `order` that a pump fills them in. It leaves out the slits, and writes no files. */
export async function run(id, { voxel, fill, tilt, mesh = true, cells = false } = {}) {
	const system = SYSTEMS[id];
	const began = performance.now();
	const { grid, things, boxes, thin, turned } = await gridOf(system, voxel);
	const loaded = performance.now();
	for (const { at, r, name } of system.ends ?? []) grid.plug(at, r, name);
	// The narrow ways first: some rooms only meet through them. A row that was opened stays open when a later one passes by.
	const thinWays = (system.narrow ?? []).map((one) => ({ name: one.name, line: one.line, voxel: one.voxel, ...narrow(grid, things, boxes, one) }));
	for (const { row } of thinWays) for (const i of row ?? []) grid.kind[i] = 0;
	const far = grid.clearance((system.open ?? 20) / grid.h);
	const open = grid.air(far);
	const rooms = new Uint8Array(grid.size);
	const places = {}, leaks = [], lists = new Map();
	let next = 2;
	const metal = (at) => { const c = grid.cell(at); return grid.has(c) ? grid.index(...c) : -1; };
	for (const [name, { at: given, in: part, what }] of Object.entries(system.places)) {
		const box = boxes.get(part);
		// Hoses get new ways often, so a place in one is looked up near the old spot.
		const at = given === 'middle' ? box?.[0].map((v, k) => (v + box[1][k]) / 2) : given && box && /hose|coolant-pipe/.test(part) ? axisOf(things.find((one) => one.name === part).points, given) : given;
		const place = (places[name] = { at: at?.map(mm), what });
		if (!at) { Object.assign(place, { state: 'missing', what: what ?? `\`${part}\` isn't built` }); continue; }
		if (!box || at.some((v, k) => v < box[0][k] - 12 || v > box[1][k] + 12)) { Object.assign(place, { state: 'missing', what: box ? `${part} isn't at this place any more: correct it in leak-systems.mjs` : `${part} isn't in the model` }); place.stale = !!box; continue; }
		place.in = part;
		place.cube = grid.free(at, 5);
		if (place.cube < 0) { place.state = 'solid'; place.cube = metal(at); place.part = grid.names[grid.part[place.cube]]; continue; }
		if (rooms[place.cube] > 1) { place.state = 'room'; place.room = rooms[place.cube]; continue; }
		const { found, closed } = leaksFrom(grid, things, boxes, place.cube, far, open);
		if (!closed) { place.state = 'open'; place.leaks = found.length; continue; }
		const cubes = grid.flood([place.cube], rooms, next);
		if (cubes.length < 60) {
			// Only a crack between surfaces, or a cube that both ways to look through a solid missed.
			for (const i of cubes) (rooms[i] = 0), (grid.kind[i] = KIND.SOLID), (grid.part[i] = grid.name(part));
			Object.assign(place, { state: 'solid', part });
			continue;
		}
		leaks.push(...found.map((one) => ({ ...one, from: name })));
		place.state = 'room';
		place.room = next;
		lists.set(next, cubes);
		next++;
	}
	grid.outside(rooms, 1);
	const links = system.links.map(([a, b]) => {
		const [p, q] = [places[a], places[b]];
		if (p.state === 'missing' || q.state === 'missing') return { from: a, to: b, state: 'missing', by: [], what: (p.state === 'missing' ? p : q).what };
		if (p.room && p.room === q.room) return { from: a, to: b, state: 'fine', by: [] };
		return { from: a, to: b, state: 'blocked', by: grid.between(p.cube, q.cube, rooms).map((one) => ({ ...one, mm: Math.round(one.mm) })) };
	});
	const tight = [], rows = new Set(thinWays.flatMap(({ row }) => [...(row ?? [])]));
	let looked = 0;
	const known = new Set(leaks.map(({ between }) => between.toSorted().join()));
	for (const [room, cubes] of cells ? [] : lists) {
		const seam = slits(grid, things, boxes, rooms, cubes, 40, rows, system.ends);
		looked += seam.looked;
		// One slit all around a joint is found at many places.
		for (const one of seam.found) {
			// A slit beside a hole that's in the list already.
			if (known.has(one.between.toSorted().join())) continue;
			const same = tight.find((other) => other.between.toSorted().join() === one.between.toSorted().join());
			if (same) (same.spots.push(...one.spots), one.wide > same.wide && Object.assign(same, { wide: one.wide, at: one.at }));
			else tight.push({ ...one, from: Object.keys(places).find((name) => places[name].room === room) });
		}
	}
	const holds = [...lists].map(([room, cubes]) => ({ room, places: Object.keys(places).filter((name) => places[name].room === room), liters: grid.liters(rows.size ? cubes.filter((i) => !rows.has(i)) : cubes, rooms, room) + thinWays.reduce((sum, { row, liters }) => sum + (row && rooms[row.values().next().value] === room ? liters : 0), 0) }));
	// A tank is filled to its mark, and never to its brim: what's above `full.level` in it doesn't count for the published volume.
	const above = system.full && lists.size ? [...lists.values()].flatMap((cubes) => { const [lo, hi] = boxes.get(system.full.in); return [...cubes.filter((i) => { const m = grid.middle(i); return m[1] > system.full.level && m.every((v, k) => v > lo[k] && v < hi[k]); })]; }).length * grid.h ** 3 / 1e6 : 0;
	const narrowed = thinWays.map(({ row, liters, ...one }) => ({ ...one, open: !!row }));
	const report = { id, narrow: narrowed, name: system.name, voxel: grid.h, cubes: grid.size, thin, turned, places, links, leaks: [...leaks, ...tight].map(({ spots, ...one }) => ({ ...one, at: one.at.map(Math.round), wide: mm(one.wide), spots: spots.map((at) => at.map(Math.round)) })), looked, above, rooms: holds, liters: holds.reduce((sum, one) => sum + one.liters, 0), published: system.published };
	const way = down(tilt);
	const gravity = (report.gravity = []);
	// When its filler is closed, it still shows how the fluid would stand in the room below.
	const pour = places[system.pour].room ? places[system.pour] : places[system.first ?? 'tank'];
	report.filler = pour === places[system.pour] ? 'open' : 'closed';
	for (const [room, cubes] of lists) {
		if (pour?.room !== room) continue;
		const share = fill ?? (system.partly ? Math.min(1, system.published.liters / holds.find((one) => one.room === room).liters) : 1);
		const one = { room, tilt: tilt ?? [0, 0], share, liters: share * holds.find((h) => h.room === room).liters, air: (grid.trapped(cubes, pour.cube, way, true).length * grid.h ** 3) / 1e6 };
		if (share < 1) { const { surface, wet } = grid.level(cubes, share, way); one.surface = Math.round(surface); lists.set(room, wet); }
		gravity.push(one);
	}
	// How high it stands after each twentieth of its volume, for the films.
	for (const one of report.rooms) { const high = grid.heights(lists.get(one.room), down()).sort(); one.rise = Array.from({ length: 21 }, (_, k) => Math.round(high[Math.min(high.length - 1, Math.floor((k / 20) * high.length))])); one.filled = one.liters * Math.min(1, gravity.find(({ room }) => room === one.room)?.share ?? 1); }
	let flow;
	// A pump whose own room is open or blocked pumps nothing: its place is in the list of what's wrong already.
	if (system.flow && [system.flow.from].flat().every((name) => places[name].state === 'room')) {
		const [lo, hi] = system.full ? boxes.get(system.full.in) : [];
		const over = system.full ? (i) => { const m = grid.middle(i); return m[1] > system.full.level && m.every((v, k) => v > lo[k] && v < hi[k]); } : () => false;
		const { order, away } = flowing(grid, places, system.flow, over);
		const share = new Map(order.map((i, k) => [i, k / order.length]));
		flow = { mesh: mesh && !cells && skin(grid, order), share, away, order };
		report.flow = { drains: system.flow.drains ?? [], liters: system.partly || system.flow.drains ? order.length * grid.h ** 3 / 1e6 : holds.find(({ room }) => room === places[[system.flow.from].flat()[0]].room).liters - above, reached: Object.entries(places).filter(([, { cube }]) => share.has(cube)).map(([name, { cube }]) => ({ name, at: mm(share.get(cube) * 1000) / 1000 })).sort((a, b) => a.at - b.at) };
	}
	report.seconds = [loaded - began, performance.now() - loaded].map((v) => mm(v / 1000));
	if (cells) return Object.assign(report, { grid, lists, order: flow?.order });
	mkdirSync(out, { recursive: true });
	writeFileSync(join(out, `${id}.json`), JSON.stringify(report, null, '\t'));
	if (mesh) for (const [room, cubes] of lists) { const { points, index } = skin(grid, cubes); writeFileSync(join(out, `${id}-${room}.mesh`), Buffer.concat([new Uint8Array(Uint32Array.of(points.length, index.length).buffer), new Uint8Array(points.buffer), new Uint8Array(index.buffer)])); }
	if (mesh && flow) {
		const { points, index, owner } = flow.mesh;
		const uv = Float32Array.from(owner.flatMap((i) => [flow.share.get(i), flow.away.get(i)]));
		writeFileSync(join(out, `${id}-flow.mesh`), Buffer.concat([new Uint8Array(Uint32Array.of(points.length, index.length).buffer), new Uint8Array(points.buffer), new Uint8Array(index.buffer), new Uint8Array(uv.buffer)]));
	}
	return report;
}

/** Points in the car's millimeters, in the engine's. */
export function toEngine(points) {
	const { matrix, zero } = CYLINDERS.engine;
	const done = new Float64Array(points.length);
	for (let i = 0; i < points.length; i += 3) for (let k = 0; k < 3; k++) done[i + k] = matrix[k][0] * (points[i] - zero[0]) + matrix[k][1] * (points[i + 1] - zero[1]) + matrix[k][2] * (points[i + 2] - zero[2]);
	return done;
}

const MOVES = /^(valve-(intake|exhaust)|piston)/;
/** What of the engine touches cylinder `k`'s box, in its axes. */
export const cylinderParts = (pieces, k, moving) => {
	const [lo, hi] = CYLINDERS.box(k);
	return whole(pieces.filter(({ name }) => MOVES.test(name) === moving && !name.startsWith('valve-spring'))).map((one) => ({ ...one, points: toEngine(one.points) })).filter(({ points }) => { const [a, b] = bounds(points); return a.every((v, i) => v < hi[i] && b[i] > lo[i]); });
};

/** Over two turns: what each cylinder's room is open to, beside what the camshafts say. */
export async function cylinders({ voxel = CYLINDERS.voxel, only = [1, 2, 3, 4], every = CYLINDERS.every } = {}) {
	const car = await scene(CYLINDERS.assemblies, { wants: wanted(CYLINDERS.parts) });
	const still = car.parts();
	const rows = [];
	for (const k of only) {
		const [lo, hi] = CYLINDERS.box(k);
		const base = new Grid(lo, hi, voxel);
		for (const { name, points, index } of cylinderParts(still, k, false)) base.add(name, points, index, { skin: true });
		const [kind, part, names] = [base.kind.slice(), base.part.slice(), [...base.names]];
		const spots = CYLINDERS.at(k);
		for (let turn = 0; turn < 720; turn += every) {
			base.kind.set(kind);
			base.part.set(part);
			base.names = [...names];
			const joints = { 'crankshaft-turn': turn };
			for (const { name, points, index } of cylinderParts(car.parts(joints, (name) => MOVES.test(name) && wanted(CYLINDERS.parts)(name)), k, true)) base.add(name, points, index, { skin: true });
			const seed = base.free(spots.chamber, 8);
			const row = { cylinder: k, turn, lift: ['intake', 'exhaust'].map((side) => mm(follow(joints)[`valve-${side}-${k}-slide`] ?? 0)) };
			rows.push(row);
			if (seed < 0) { row.full = true; continue; }
			const marks = new Uint8Array(base.size);
			const cubes = base.flood([seed], marks, 2);
			const port = (name) => { const i = base.free(spots[name], 4); return i >= 0 && marks[i] === 2; };
			Object.assign(row, { intake: port('intake'), exhaust: port('exhaust'), liters: base.liters(cubes, marks, 2) });
			// The box's lower side is the crankcase, below the piston.
			const [nx, ny] = base.n;
			row.below = cubes.some((i) => ((i / nx) | 0) % ny === 0 && Math.hypot(base.middle(i)[0] - 87.5 * (k - 1), base.middle(i)[2] - 18) < 38);
			row.shut = !row.intake && !row.exhaust && !row.below && !cubes.some((i) => i % nx === 0 || i % nx === nx - 1 || ((i / nx) | 0) % ny === ny - 1);
		}
	}
	return rows;
}

function judged(rows) {
	const least = 2.6; // mm of lift that a gap of two cubes takes, since the seat lies askew
	const wrong = [];
	for (const row of rows) for (const [n, side] of ['intake', 'exhaust'].entries()) {
		if (row.full) continue;
		if (row[side] && row.lift[n] === 0) wrong.push({ ...row, side, why: 'open though its valves are shut' });
		if (!row[side] && row.lift[n] > least) wrong.push({ ...row, side, why: 'closed though its valves are open' });
	}
	for (const row of rows) {
		if (row.below) wrong.push({ ...row, side: 'crankcase', why: 'open past the piston' });
		if (!row.shut && !row.full && !row.intake && !row.exhaust && !row.below) wrong.push({ ...row, side: 'outside', why: 'open to somewhere else' });
	}
	return wrong;
}

// ---------------------------------------------------------------- What it says

const spot = (at) => `(${at.map((v) => (v / 1000).toFixed(3)).join(', ')})`;
const blockers = (by) => by.filter(({ mm }) => mm >= 1).map(({ part, mm }) => (part === 'open' ? `${mm} mm of open air` : `\`${part}\` (${mm} mm)`)).join(', ');
const about = (liters) => (liters < 0.1 ? `${Math.round(liters * 1000)} ml` : `${liters.toFixed(1)} l`);

const far = (spots) => Math.round(Math.max(...spots.flatMap((a) => spots.map((b) => Math.hypot(...a.map((v, k) => v - b[k]))))));

function words(one) {
	const lines = [`## ${one.name}`, ''];
	const reached = one.links.filter(({ state }) => state === 'fine').length;
	const pub = one.published ? ` Published: ${one.published.liters} l (${one.published.why}).` : ' No published volume in our documents.';
	lines.push(`${reached} of ${one.links.length} steps of its way are open. Its closed rooms hold ${about(one.liters)}${one.above ? `, and ${about(one.liters - one.above)} with the tank filled to its mark` : ''}.${pub} Cubes of ${one.voxel} mm, and ${one.looked} joints looked at with ${Math.min(one.voxel / 5, 0.5)} mm.`, '');
	const blocked = one.links.filter(({ state }) => state !== 'fine');
	if (blocked.length) lines.push('**Has to be hollow or connected**, in order of use:', '', ...blocked.map(({ from, to, state, by, what }, k) => `${k + 1}. ${from} > ${to}: ${state === 'missing' ? what : `${one.places[from].state === 'open' || one.places[to].state === 'open' ? 'both in the open, or ' : ''}blocked by ${blockers(by) || 'a thin wall'}${by[0] ? `, first at ${spot(by[0].at)}` : ''}`}`), '');
	if (one.leaks.length) lines.push('**Leaks**, the widest first:', '', ...one.leaks.toSorted((a, b) => b.wide - a.wide).map(({ from, at, wide, between, spots, slit }) => `- ${slit ? 'A slit' : 'A hole'} ${wide} mm wide at ${spot(at)}, ${between.length === 1 ? 'in' : 'between'} ${between.map((name) => `\`${name}\``).join(' and ') || 'nothing'}${spots.length > 1 ? `, the widest of ${spots.length} spots up to ${far(spots)} mm apart` : ''}. It leaves from: ${from}.`), '');
	else lines.push('No leaks in the rooms that are closed.', '');
	for (const [name, some] of Map.groupBy(one.narrow ?? [], (way) => way.name)) {
		const shut = some.filter((way) => !way.open);
		lines.push(`**${name}**: ${some.length === 1 ? '' : `${some.length} narrow ways, `}looked at with cubes of ${some[0].voxel} mm. ${shut.length ? `${shut.length === some.length ? 'Blocked or leaking' : `${shut.length} blocked or leaking`}, first at ${spot(shut[0].stuck ?? shut[0].leak)}${shut[0].leak ? ', where it leaks' : shut[0].what ? `, by \`${shut[0].what}\`` : ''}.` : `Open and tight${some.length > 1 ? ', all of them' : ''}.`}`, '');
	}
	if (one.flow) {
		const dry = Object.entries(one.places).filter(([name, { state }]) => state === 'room' && name !== 'filler' && !one.flow.drains?.includes(name) && !one.flow.reached.some((place) => place.name === name)).map(([name]) => name);
		if (dry.length) lines.push(`**Pumped around, it never gets to**: ${dry.join(', ')}. They're only connected the wrong way around, through the pump's inlet.`, '');
	}
	const open = Object.entries(one.places).filter(([, { state }]) => state === 'open').map(([name]) => name);
	if (open.length) lines.push(`Not closed at all, so not measured: ${open.join(', ')}.`, '');
	for (const { share, liters, surface, air, tilt } of one.gravity) {
		if (one.filler === 'open') lines.push(`Poured in through its filler, ${about(air)} of its room keep air, since they have no way up to it.`, '');
		if (share < 1) lines.push(`${about(liters)} stand ${surface} mm above the ground${tilt.some(Boolean) ? `, measured along gravity, with its nose up by ${tilt[0]} and leaning to its left by ${tilt[1]} degrees` : ''}.`, '');
	}
	if (one.turned.length) lines.push(`**Drawn inside out**, so apps show their far inner side: ${one.turned.map((name) => `\`${name}\``).join(', ')}.`, '');
	return lines;
}

function book(reports, rows) {
	const lines = ['# Does it hold water?', '', 'Made by `node blender/leaks.mjs`, never by hand. It fills each system with small cubes of fluid and sees where they get. Places are in the car\'s meters. What it can\'t see: [modeling.md](modeling.md), "Does it hold water?".', ''];
	for (const one of reports) lines.push(...words(one));
	if (rows) {
		const wrong = judged(rows);
		lines.push('## Cylinders over two turns of the crank', '', `${rows.length} poses. ${wrong.length ? 'Wrong:' : 'Each is closed when both its valves are, opens to the right port when they lift, and never to the crankcase.'}`, '');
		const by = Map.groupBy(wrong, ({ cylinder, side, why }) => `Cylinder ${cylinder}, ${side}: ${why}`);
		for (const [title, some] of by) lines.push(`- ${title}, at ${some.map(({ turn }) => turn).join(', ')} degrees`);
		if (by.size) lines.push('');
		for (const k of new Set(rows.map(({ cylinder }) => cylinder))) {
			const mine = rows.filter(({ cylinder }) => cylinder === k);
			const range = (side) => { const open = mine.filter((row) => row[side]).map(({ turn }) => turn); return open.length ? `${runs(open)}` : 'never'; };
			const shut = mine.filter(({ shut }) => shut);
			const sizes = shut.map(({ liters }) => liters);
			lines.push(`- Cylinder ${k}: intake open at ${range('intake')}, exhaust at ${range('exhaust')}, closed for ${shut.length} of ${mine.length} poses${sizes.length ? `, holding ${Math.round(Math.max(...sizes) * 1000)} to ${Math.round(Math.min(...sizes) * 1000)} cm³` : ''}`);
		}
		lines.push('');
	}
	lines.push('## Not tested yet', '', ...LATER.map((one) => `- ${one}`), '');
	return lines.join('\n');
}
const runs = (turns) => { const gap = CYLINDERS.every; const out = []; for (const t of turns) (out.at(-1)?.[1] === t - gap ? (out.at(-1)[1] = t) : out.push([t, t])); return out.map(([a, b]) => `${a} to ${b}`).join(' and '); };

/**
 * What each system's last test ran on, and what it found wrong: in git, so that `go run ./cmd/parts check` can tell without running anything
 * that a model changed since then, also when it's a neighbor of the one that somebody worked on.
 */
const seenFile = join(import.meta.dirname, 'leaks-seen.json');
const digest = (data) => createHash('sha256').update(data).digest('hex').slice(0, 16);
const plain = (system) => JSON.stringify(system, (_, value) => (typeof value === 'function' || value instanceof RegExp ? String(value) : value));
const TEST = ['leaks', 'voxels', 'scene'].map((name) => readFileSync(join(import.meta.dirname, `${name}.mjs`), 'utf8')).join('');
const inputs = (name) => {
	const system = SYSTEMS[name] ?? CYLINDERS;
	return { settings: digest(plain(system) + TEST), models: Object.fromEntries(system.assemblies.toSorted().flatMap((one) => readdirSync(join(root, 'assemblies', one)).filter((file) => file.endsWith('.glb')).map((file) => [`assemblies/${one}/${file}`, digest(readFileSync(join(root, 'assemblies', one, file)))]))) };
};
const readSeen = () => (existsSync(seenFile) ? JSON.parse(readFileSync(seenFile, 'utf8')) : {});

/** All that a report says is wrong, a line each. */
function wrongs({ links, leaks, narrow = [], places, flow }) {
	const dry = flow ? Object.entries(places).filter(([name, { state }]) => state === 'room' && name !== 'filler' && !flow.drains?.includes(name) && !flow.reached.some((place) => place.name === name)) : [];
	return [
		...links.filter(({ state }) => state !== 'fine').map(({ from, to, by, what }) => `${from} > ${to}: ${what ?? `blocked by ${by.map(({ part }) => part).join(', ')}`}`),
		...leaks.map(({ wide, between, at }) => `leaks at ${spot(at)}, ${wide} mm wide: ${between.join(' and ')}`),
		...narrow.filter(({ open }) => !open).map(({ name, stuck, leak }) => `${name}: ${leak ? 'leaks' : 'is blocked'} at ${spot(stuck ?? leak)}`),
		...dry.map(([name]) => `the pump never reaches ${name}`)
	];
}

const child = (args) => new Promise((done, fail) => {
	const one = spawn(process.execPath, ['--max-old-space-size=8000', import.meta.filename, ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
	one.on('exit', (code) => (code ? fail(new Error(`${args[0]} failed`)) : done()));
});

async function main() {
	const { values, positionals } = parseArgs({ allowPositionals: true, options: { child: { type: 'boolean' }, pictures: { type: 'boolean' }, video: { type: 'boolean' }, public: { type: 'boolean' }, again: { type: 'boolean' }, changed: { type: 'boolean' }, with: { type: 'string' }, voxel: { type: 'string' }, fill: { type: 'string' }, tilt: { type: 'string' } } });
	const all = [...Object.keys(SYSTEMS), 'cylinders'];
	const through = values.with && all.filter((name) => (SYSTEMS[name] ?? CYLINDERS).assemblies.includes(values.with));
	if (through && !through.length) return console.log(`No fluid that leaks.mjs knows runs through ${values.with}`);
	const seen = readSeen();
	const names = through ?? (values.changed ? all.filter((name) => { const { settings, models } = inputs(name); return seen[name]?.settings !== settings || plain(seen[name].models) !== plain(models); }) : positionals.length ? positionals : all);
	const unknown = names.filter((name) => !all.includes(name) && !/^cylinders-\d$/.test(name));
	if (unknown.length) throw new Error(`No system ${unknown}: there's ${all.join(', ')}`);
	const options = { voxel: values.voxel && +values.voxel, fill: values.fill && +values.fill, tilt: values.tilt?.split(',').map(Number) };
	mkdirSync(out, { recursive: true });
	if (values.child) {
		const [, k] = names[0].split('cylinders-');
		if (k) writeFileSync(join(out, `cylinders-${k}.json`), JSON.stringify(await cylinders({ voxel: options.voxel, only: [+k] })));
		else await run(names[0], options);
	} else if (values.video) {
		const { film, speak } = await import('./leak-films.mjs');
		if (values.public) speak('hu');
		for (const name of names) {
			if (name !== 'cylinders' && !values.again) await run(name, options);
			await film(name);
		}
	} else {
		const began = performance.now();
		// Taken before: a model that somebody builds while its test runs counts as changed again.
		const ran = Object.fromEntries(names.map((name) => [name, inputs(name)]));
		// The big ones first, and never more than four at once: others work here too.
		const jobs = names.flatMap((name) => (name === 'cylinders' ? [1, 2, 3, 4].map((k) => `cylinders-${k}`) : [name]));
		const given = ['voxel', 'fill', 'tilt'].flatMap((key) => (values[key] ? [`--${key}=${values[key]}`] : []));
		await Promise.all([0, 1, 2, 3].map(async () => { while (jobs.length) await child([jobs.shift(), '--child', ...given]); }));
		const read = (name) => { const file = join(out, `${name}.json`); return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : null; };
		const reports = Object.keys(SYSTEMS).map(read), rows = [1, 2, 3, 4].map((k) => read(`cylinders-${k}`));
		if (!values.changed) for (const name of names) console.log(name === 'cylinders' ? book([], rows.flat()) : words(read(name)).join('\n'));
		// The list has everything at its own settings, or it isn't written.
		if (!given.length && [...reports, ...rows].every(Boolean)) writeFileSync(join(root, 'docs/leaks.md'), book(reports, rows.flat()));
		if (!given.length) {
			const now = readSeen();
			for (const name of names) now[name] = { ...ran[name], wrong: name === 'cylinders' ? judged(rows.flat()).map(({ cylinder, turn, side, why }) => `cylinder ${cylinder} at ${turn} degrees, ${side}: ${why}`) : wrongs(read(name)) };
			writeFileSync(seenFile, `${JSON.stringify(Object.fromEntries(all.filter((name) => now[name]).map((name) => [name, now[name]])), null, '\t')}\n`);
			if (values.changed) {
				const bad = all.flatMap((name) => (now[name]?.wrong ?? []).map((one) => `${name}: ${one}`));
				console.log(`Tested: ${names.join(', ') || 'nothing, since nothing changed'}. ${bad.length ? `Wrong now:\n${bad.map((one) => `  ${one}`).join('\n')}` : 'All loops are open and tight.'}`);
				if (bad.length) process.exitCode = 1;
			}
		}
		console.log(`${mm((performance.now() - began) / 1000)} seconds${given.length ? '. docs/leaks.md is left alone, since these aren\'t the usual settings' : ''}`);
		if (values.pictures) { const { pictures } = await import('./leak-pictures.mjs'); await pictures(names); }
	}
}

// Not awaited here: the pictures and films import this file themselves.
if (import.meta.filename === process.argv[1]) main();
