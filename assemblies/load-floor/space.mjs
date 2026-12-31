/**
 * How much fits: free space over the load floor, measured in the built models, for all seats up, five up, and two up.
 *
 *     node assemblies/load-floor/space.mjs                      the sizes, beside Toyota's
 *     node assemblies/load-floor/space.mjs 1700x900x600         does a box of this length, width, and height fit, and where
 *     node assemblies/load-floor/space.mjs 1700x900x600 '{"middle-seat-left-tilt": 40, …}'     with seats of your choice
 *
 * It looks down on a grid of 1 cm: the highest thing in each cell is the floor there, and the roof is above it. So nothing counts as free
 * that's below an overhang, and a box has to lie level. A box also has to pass the tailgate's published opening, straight in.
 */
import { join } from 'node:path';
import { ROWS, seats } from '../../blender/seats.test.mjs';

const root = join(import.meta.dirname, '..');
const { top: FLOOR, tail: TAIL, opening: OPENING } = ROWS.floor;
const { tilt, fold } = ROWS.middle;
const STEP = 10;
const [X0, Z0, ACROSS, ALONG] = [-850, TAIL, 170, 260];
const cell = (x, z) => z * ACROSS + x;

const third = { 'third-seat-left-fold': ROWS.third.fold, 'third-seat-right-fold': ROWS.third.fold, 'third-buckle-left-stow': 90, 'third-buckle-right-stow': 90 };
const back = { 'front-seat-left-slide': ROWS.front.slide[0], 'front-seat-right-slide': ROWS.front.slide[0] };
export const REAR = Object.fromEntries(['left', 'right', 'center'].map((one) => [`middle-seat-${one}-slide`, ROWS.middle.slide[0]]));
export const POSES = {
	'seven seats': {},
	'five seats, second row all the way back': { ...third, ...REAR },
	'two seats, front ones all the way back': { ...third, ...back, 'middle-seat-left-tilt': tilt, 'middle-seat-left-fold': fold, 'middle-seat-right-tilt': tilt, 'middle-seat-right-fold': fold, 'middle-seat-center-fold': tilt + fold }
};

/** All triangles of a model as [left, up, front] in mm, without what `skip` matches. */
function* triangles({ nodes }, skip) {
	for (const [name, node] of nodes) {
		const mesh = node.getMesh();
		// What bends is a skin, and its points aren't where its node is.
		if (!mesh || node.getSkin() || skip?.test(name)) continue;
		const m = node.getWorldMatrix();
		for (const one of mesh.listPrimitives()) {
			const at = one.getAttribute('POSITION');
			const index = one.getIndices().getArray();
			const p = [];
			const points = Array.from({ length: at.getCount() }, (_, k) => {
				const [x, y, z] = at.getElement(k, p);
				return [0, 1, 2].map((a) => 1000 * (m[a] * x + m[4 + a] * y + m[8 + a] * z + m[12 + a]));
			});
			for (let k = 0; k < index.length; k += 3) yield [points[index[k]], points[index[k + 1]], points[index[k + 2]]];
		}
	}
}

/** Calls `mark(cell, height)` for all cells that a triangle covers, seen from above. */
function rasterize([a, b, c], mark) {
	const flat = [a, b, c].map(([x, y, z]) => [(x - X0) / STEP - 0.5, (z - Z0) / STEP - 0.5, y]);
	const [p, q, r] = flat;
	const area = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]);
	const range = (k, most) => [Math.max(0, Math.ceil(Math.min(p[k], q[k], r[k]))), Math.min(most - 1, Math.floor(Math.max(p[k], q[k], r[k])))];
	// Steep and small ones cover no cell's middle, so their edges count too.
	for (const [s, t] of [[p, q], [q, r], [r, p]]) {
		const steps = Math.ceil(Math.max(Math.abs(t[0] - s[0]), Math.abs(t[1] - s[1])) * 1.5) + 1;
		for (let k = 0; k <= steps; k++) {
			const [x, z, y] = s.map((value, i) => value + ((t[i] - value) * k) / steps);
			const [i, j] = [Math.round(x), Math.round(z)];
			if (i >= 0 && i < ACROSS && j >= 0 && j < ALONG) mark(cell(i, j), y);
		}
	}
	if (Math.abs(area) < 1e-6) return;
	const [[x0, x1], [z0, z1]] = [range(0, ACROSS), range(1, ALONG)];
	for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) {
		const u = ((x - p[0]) * (r[1] - p[1]) - (z - p[1]) * (r[0] - p[0])) / area;
		const v = ((q[0] - p[0]) * (z - p[1]) - (q[1] - p[1]) * (x - p[0])) / area;
		if (u >= -1e-9 && v >= -1e-9 && u + v <= 1 + 1e-9) mark(cell(x, z), p[2] + u * (q[2] - p[2]) + v * (r[2] - p[2]));
	}
}

const file = (name) => join(root, name, `${name}.glb`);
const all = ['front-seats', 'seat-belts', 'rear-seats', 'boot-trim', 'cabin-trim'];
const [front, middle, rear, load, trim] = await Promise.all(['front-seats', 'middle-row', 'rear-row', 'load-floor', 'cabin-trim'].map((name) => seats(file(name), all)));

/** Per cell: `low` and `high`, the floor and the roof in mm, and `wall`, whether something stands on the floor. */
export function space(joints) {
	const low = new Float32Array(ACROSS * ALONG).fill(-Infinity);
	const high = new Float32Array(ACROSS * ALONG).fill(Infinity);
	// What stands on the floor: anything between 25 and 85 mm above it.
	const wall = new Uint8Array(ACROSS * ALONG);
	for (const one of [front, middle, rear, load]) {
		one.pose(joints);
		// Belts hang aside, and hooks fold down.
		for (const t of triangles(one, /belt|hook|ring/)) rasterize(t, (k, y) => {
			low[k] = Math.max(low[k], y);
			if (y > FLOOR + 25 && y < FLOOR + 85) wall[k] = 1;
		});
		one.pose({});
	}
	// The headlining, and the covers around the rear side windows, which lean in above the load space. Not the handles, lamps, and visors.
	for (const t of triangles(trim, /^(?!headlining$|quarter-)/)) if (Math.min(...t.map(([, y]) => y)) > 1100) rasterize(t, (k, y) => (high[k] = Math.min(high[k], y)));
	// Its openings, and the last bit to the tailgate, take the nearest height before and behind them.
	for (let x = 0; x < ACROSS; x++) {
		const known = [];
		for (let z = 0; z < ALONG; z++) if (high[cell(x, z)] < Infinity) known.push(z);
		for (let z = 0; z < ALONG && known.length; z++) {
			if (high[cell(x, z)] < Infinity) continue;
			const [after, before] = [known.find((one) => one > z) ?? known.at(-1), known.findLast((one) => one < z) ?? known[0]];
			const t = after === before ? 0 : (z - before) / (after - before);
			high[cell(x, z)] = high[cell(x, before)] * (1 - t) + high[cell(x, after)] * t;
		}
	}
	return { low, high, wall };
}

/** The place for a level box of `length` along the car, `width`, and `height`, or null. The one that needs the least height wins. */
export function fits({ low, high }, length, width, height, opening = true) {
	if (opening && (width > OPENING[0] || height > OPENING[1])) return null;
	const [w, l] = [Math.ceil(width / STEP), Math.ceil(length / STEP)];
	let best = null;
	for (let z = 0; z + l <= ALONG; z++) for (let x = 0; x + w <= ACROSS; x++) {
		let [floor, roof] = [FLOOR, Infinity];
		for (let j = z; j < z + l && roof - floor >= height; j++) for (let i = x; i < x + w; i++) {
			const k = cell(i, j);
			if (low[k] > floor) floor = low[k];
			if (high[k] < roof) roof = high[k];
		}
		if (roof - floor >= height && (!best || floor < best.floor - 1)) best = { floor, from: Z0 + z * STEP, left: X0 + (x + w) * STEP, right: X0 + x * STEP, spare: roof - floor - height };
	}
	return best;
}

/** The free sizes of a pose, in mm. Length and width at the floor, where Toyota measures. `volume`: to the roof, wherever a block of one liter gets in. */
export function sizes({ low, high, wall }) {
	const column = (x) => Math.floor((x - X0) / STEP);
	const middle = column(0);
	const long = (x) => { let z = 1; while (z < ALONG && !wall[cell(x, z)]) z++; return z * STEP; };
	const wide = (z) => { let [a, b] = [middle, middle]; while (a > 0 && !wall[cell(a - 1, z)]) a--; while (b < ACROSS - 1 && !wall[cell(b + 1, z)]) b++; return (b - a + 1) * STEP; };
	const length = Math.min(long(column(-250)), long(column(250)));
	const rows = Array.from({ length: Math.floor(length / STEP) }, (_, z) => z);
	const tall = rows.map((z) => high[cell(middle, z)] - Math.max(FLOOR, low[cell(middle, z)]));
	// Toyota fills in blocks of one liter, 200 x 100 x 50, so a corner that no block's smallest side gets into doesn't count. For each cell: the lowest floor and
	// the highest roof that a side of 100 x 50 finds, either way around, wherever it still covers the cell. Still more than real blocks, which also leave gaps.
	const [floors, roofs] = [new Float32Array(ACROSS * ALONG).fill(Infinity), new Float32Array(ACROSS * ALONG).fill(-Infinity)];
	for (const [w, l] of [[10, 5], [5, 10]]) for (let z = 0; z + l <= rows.length; z++) for (let x = 0; x + w <= ACROSS; x++) {
		let [floor, roof] = [FLOOR, Infinity];
		for (let j = z; j < z + l && floor < roof; j++) for (let i = x; i < x + w; i++) {
			const k = cell(i, j);
			if (low[k] === -Infinity || high[k] === Infinity) roof = -Infinity;
			floor = Math.max(floor, low[k]);
			roof = Math.min(roof, high[k]);
		}
		if (roof - floor < 50) continue;
		for (let j = z; j < z + l; j++) for (let i = x; i < x + w; i++) [floors[cell(i, j)], roofs[cell(i, j)]] = [Math.min(floors[cell(i, j)], floor), Math.max(roofs[cell(i, j)], roof)];
	}
	let volume = 0;
	for (let k = 0; k < floors.length; k++) if (roofs[k] > floors[k]) volume += (roofs[k] - floors[k]) * STEP * STEP;
	// Behind the arches is the wide part. In front of them, only doors are left.
	return { length, between: wide(Math.floor((-1500 - Z0) / STEP)), widest: Math.max(...rows.filter((z) => z * STEP < 330).map(wide)), height: Math.max(...tall), volume: volume / 1e6 };
}

/**
 * How many blocks of one liter, 200 x 100 x 50, one really gets in, as the VDA method (ISO 3832) counts: whole ones, side by side and level. Each round lays the
 * lattice, turned any of six ways and shifted, that takes the most, and the next one fills what's left on top and beside it. Someone patient finds
 * room for a few more, so the true number lies between this and `volume`.
 */
export function blocks({ low, high }, length) {
	const floor = Float32Array.from(low, (y) => (y === -Infinity ? Infinity : Math.max(FLOOR, y)));
	const roof = high, rows = Math.floor(length / STEP);
	let sum = 0;
	for (let round = 0; round < 24; round++) {
		let best = { count: 0 };
		for (const [w, l, h] of [[20, 10, 50], [10, 20, 50], [20, 5, 100], [5, 20, 100], [10, 5, 200], [5, 10, 200]]) for (let dx = 0; dx < w; dx += 2) for (let dz = 0; dz < l; dz += 2) {
			let count = 0;
			const stacks = [];
			for (let z = dz; z + l <= rows; z += l) for (let x = dx; x + w <= ACROSS; x += w) {
				let [a, b] = [0, Infinity];
				for (let j = z; j < z + l && b - a >= h; j++) for (let i = x; i < x + w; i++) { const k = cell(i, j); if (floor[k] > a) a = floor[k]; if (roof[k] < b) b = roof[k]; }
				const n = b === Infinity ? 0 : Math.floor((b - a) / h);
				if (n > 0) (count += n), stacks.push([x, z, a + n * h]);
			}
			if (count > best.count) best = { count, stacks, w, l };
		}
		if (!best.count) break;
		sum += best.count;
		for (const [x, z, top] of best.stacks) for (let j = z; j < z + best.l; j++) for (let i = x; i < x + best.w; i++) floor[cell(i, j)] = top;
	}
	return sum;
}

if (import.meta.filename === process.argv[1]) {
	const [box, joints] = process.argv.slice(2);
	const poses = joints ? { 'your seats': JSON.parse(joints) } : POSES;
	for (const [name, pose] of Object.entries(poses)) {
		const free = space(pose);
		if (!box) {
			const { length, between, widest, height, volume } = sizes(free);
			console.log(`${name}: ${length} long, ${between} wide between the arches and ${widest} behind them, ${Math.round(height)} high, ${Math.round(volume)} l to the roof, of which ${blocks(free, length)} blocks of one liter get in`);
			continue;
		}
		const [length, width, height] = box.split('x').map(Number);
		const place = fits(free, length, width, height);
		console.log(`${name}: ${place ? `fits. From ${Math.round(place.from - TAIL)} mm inside the sill, between ${place.right} and ${place.left} across, standing ${Math.round(place.floor)} above the ground, ${Math.round(place.spare)} below the roof` : "doesn't fit"}`);
	}
}
