/**
 * How the car's seven airbags open, as a cloth of a few hundred points each, into assemblies/airbags/open.bin:
 *
 *   node blender/airbags-open.mjs           # all of them, in about a minute and a half, with what was measured on the way
 *   node blender/airbags-open.mjs driver    # only looks at one, and writes nothing
 *
 * **An illustration, and no crash simulation.** Nobody sits there, the car stands still, and no size but two volumes is published for bags of
 * this kind (docs/airbags.md). What's real is the order of things, the times, and that the cloth fills the room that our cabin leaves.
 *
 * Each bag begins folded in zigzags in its can. Gas pushes on its cloth from within, straps and seams hold it, and it may not enter anything
 * solid: `Room` knows how far each place in the cabin is from the nearest thing. Then the gas leaves through the vents, and the cloth sags.
 */
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { gzipSync } from 'node:zlib';
import { scene, whole } from './scene.mjs';

export const FILE = join(import.meta.dirname, '../assemblies/airbags/open.bin');
const { PI, abs, asin, cos, exp, floor, hypot, max, min, round, sign, sin, sqrt } = Math;
const clamp = (v, low, high) => min(max(v, low), high);
const mix = (a, b, t) => a + (b - a) * t;
/** Zigzag of folds `a` to each side. It never moves two points farther apart than they were, so the cloth is long enough. */
const zig = (v, a) => a - abs(((v + a) % (4 * a) + 4 * a) % (4 * a) - 2 * a);

/** What the cabin is made of around the bags. */
const CABIN = ['dashboard', 'steering-wheel', 'steering-and-suspension', 'front-seats', 'middle-row', 'rear-row', 'cabin-trim', 'glass', 'doors', 'body-shell', 'console'];

/** How far from the nearest solid thing, in mm, for each cube of a box. What can't be reached from the seats counts as solid. */
export class Room {
	constructor(pieces, [low, high], { skip, holes = [], walls = [], seed, cube = 9 }) {
		this.low = low;
		this.cube = cube;
		const n = (this.n = low.map((v, k) => Math.ceil((high[k] - v) / cube)));
		const full = new Uint8Array(n[0] * n[1] * n[2]);
		const at = (x, y, z) => x + n[0] * (y + n[1] * z);
		const mark = (x, y, z, as) => {
			const c = [x, y, z].map((v, k) => floor((v - low[k]) / cube));
			if (c.every((v, k) => v >= 0 && v < n[k])) full[at(...c)] = as;
		};
		for (const { name, points, index } of pieces) {
			if (skip.test(name)) continue;
			for (let i = 0; i < index.length; i += 3) {
				const [a, b, c] = [0, 1, 2].map((k) => points.subarray(index[i + k] * 3, index[i + k] * 3 + 3));
				if ([0, 1, 2].some((k) => max(a[k], b[k], c[k]) < low[k] || min(a[k], b[k], c[k]) > high[k])) continue;
				const long = max(hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]), hypot(a[0] - c[0], a[1] - c[1], a[2] - c[2]));
				const m = Math.ceil(long / (cube * 0.6)) || 1;
				for (let u = 0; u <= m; u++) for (let v = 0; v <= m - u; v++) {
					const [p, q] = [u / m, v / m];
					mark(...[0, 1, 2].map((k) => a[k] * (1 - p - q) + b[k] * p + c[k] * q), 1);
				}
			}
		}
		const each = (work) => { for (let z = 0; z < n[2]; z++) for (let y = 0; y < n[1]; y++) for (let x = 0; x < n[0]; x++) work([x, y, z].map((v, k) => low[k] + (v + 0.5) * cube), at(x, y, z)); };
		each((p, k) => { if (walls.some((test) => test(p))) full[k] = 1; if (holes.some((test) => test(p))) full[k] = 0; });
		// From the seats outward.
		const open = new Uint8Array(full.length), todo = [at(...seed.map((v, k) => floor((v - low[k]) / cube)))];
		if (full[todo[0]]) throw new Error('The seed lies in something');
		open[todo[0]] = 1;
		const steps = [1, -1, n[0], -n[0], n[0] * n[1], -n[0] * n[1]];
		while (todo.length) {
			const k = todo.pop(), x = k % n[0], y = floor(k / n[0]) % n[1], z = floor(k / n[0] / n[1]);
			const fine = [x < n[0] - 1, x > 0, y < n[1] - 1, y > 0, z < n[2] - 1, z > 0];
			steps.forEach((step, s) => { if (fine[s] && !full[k + step] && !open[k + step]) (open[k + step] = 1), todo.push(k + step); });
		}
		this.open = open;
		const [toSolid, toOpen] = [far(n, (k) => !open[k]), far(n, (k) => open[k])];
		this.d = Float32Array.from(toSolid, (v, k) => (sqrt(v) - sqrt(toOpen[k])) * cube);
	}
	/** Distance at a place, straight between the cubes' middles. */
	at(x, y, z) {
		const { low, cube, n, d } = this;
		const u = clamp((x - low[0]) / cube - 0.5, 0, n[0] - 1.001), v = clamp((y - low[1]) / cube - 0.5, 0, n[1] - 1.001), w = clamp((z - low[2]) / cube - 0.5, 0, n[2] - 1.001);
		const i = floor(u), j = floor(v), k = floor(w), a = u - i, b = v - j, c = w - k, o = i + n[0] * (j + n[1] * k), p = n[0], q = n[0] * n[1];
		return mix(mix(mix(d[o], d[o + 1], a), mix(d[o + p], d[o + p + 1], a), b), mix(mix(d[o + q], d[o + q + 1], a), mix(d[o + q + p], d[o + q + p + 1], a), b), c);
	}
}
/** Squared distance to the nearest cube that `is`, in cubes: one direction after the other (Felzenszwalb). */
function far(n, is) {
	const d = new Float64Array(n[0] * n[1] * n[2]).map((_, k) => (is(k) ? 0 : 1e9));
	const line = (from, step, count) => {
		const f = Array.from({ length: count }, (_, k) => d[from + k * step]), v = [0], z = [-Infinity, Infinity];
		for (let q = 1, k = 0; q < count; q++) {
			let s;
			while ((s = (f[q] + q * q - f[v[k]] - v[k] * v[k]) / (2 * q - 2 * v[k])) <= z[k]) k--;
			v[++k] = q; z[k] = s; z[k + 1] = Infinity;
		}
		for (let q = 0, k = 0; q < count; q++) { while (z[k + 1] < q) k++; d[from + q * step] = (q - v[k]) ** 2 + f[v[k]]; }
	};
	for (let z = 0; z < n[2]; z++) for (let y = 0; y < n[1]; y++) line(n[0] * (y + n[1] * z), 1, n[0]);
	for (let z = 0; z < n[2]; z++) for (let x = 0; x < n[0]; x++) line(x + n[0] * n[1] * z, n[0], n[1]);
	for (let y = 0; y < n[1]; y++) for (let x = 0; x < n[0]; x++) line(x + n[0] * y, n[0] * n[1], n[2]);
	return d;
}

/** A ball of 4f² + 2 points with an even net, whose equator is a line of its own: the seam between two panels. `p` one unit long. */
function ball(f) {
	const points = [], known = new Map(), faces = [];
	const put = (a, b, c) => {
		const key = `${a},${b},${c}`;
		if (!known.has(key)) (known.set(key, points.length), points.push([a / f, b / f, c / f]));
		return known.get(key);
	};
	for (const sx of [1, -1]) for (const sy of [1, -1]) for (const sz of [1, -1]) for (let i = 0; i < f; i++) for (let j = 0; j < f - i; j++) {
		const p = (a, b) => put(a * sx || 0, b * sy || 0, (f - a - b) * sz || 0);
		const add = (a, b, c) => faces.push(sx * sy * sz > 0 ? [a, b, c] : [a, c, b]);
		add(p(i, j), p(i + 1, j), p(i, j + 1));
		if (i + j < f - 1) add(p(i + 1, j), p(i + 1, j + 1), p(i, j + 1));
	}
	return { points, faces };
}
/** Two flat panels, sewn together at their rim: `outline(angle)` is how far the rim is from the middle. x and y lie in the panel, z tells which. */
function pillow(f, outline) {
	const { points, faces } = ball(f);
	return { faces, rest: points.map(([a, b, c]) => {
		// On the flat, rings of the net stay rings, evenly apart.
		const r = abs(a) + abs(b), t = Math.atan2(b, a);
		// Along a ring the points stand evenly by share, and not by angle.
		const share = r ? (abs(b) / r) * (PI / 2) : 0, angle = r ? (a >= 0 ? (b >= 0 ? share : -share) : b >= 0 ? PI - share : PI + share) : t;
		const far = r * outline(angle);
		return [cos(angle) * far, sin(angle) * far, sign(c) * 0.5];
	}) };
}
/** Rounded corners: 2 is an ellipse, more is closer to a rectangle. */
const round4 = (a, b, power) => (t) => 1 / ((abs(cos(t)) / a) ** power + (abs(sin(t)) / b) ** power) ** (1 / power);

const add = (p, q, by = 1) => p.map((v, k) => v + q[k] * by);
const dot = (p, q) => p.reduce((sum, v, k) => sum + v * q[k], 0);
const frame = (o, x, y, z) => ({ o, x, y, z, out: ([a, b, c]) => add(add(add(o, x, a), y, b), z, c), in: (p) => { const d = add(p, o, -1); return [dot(d, x), dot(d, y), dot(d, z)]; } });
/** A box in a frame, as a test for places. */
const box = (f, low, high) => (p) => f.in(p).every((v, k) => v >= low[k] && v <= high[k]);

/** The wheel leans as its column does: from (370, 804, 913) up to (370, 1000, 455), off our model. */
const lean = Math.atan2(196, 458);
const wheel = frame([370, 992, 436], [1, 0, 0], [0, cos(lean), sin(lean)], [0, sin(lean), -cos(lean)]);
const dash = frame([-400, 1027, 905], [1, 0, 0], [0, 0, 1], [0, 1, 0]);
const knee = frame([300, 737, 722], [1, 0, 0], [0, 1, 0], [0, 0, -1]);
/** In the seat's outer edge, with its opening ahead. */
const seat = frame([592, 838, -112], [0, 0.98, -0.2], [1, 0, 0], [0, 0.2, 0.98]);

/** The rail above the doors, from the windshield's pillar to behind the third row: off where our folded one lies. */
const RAIL = [[640, 1262, 604], [604, 1345, 430], [566, 1418, 180], [540, 1452, -100], [526, 1464, -500], [522, 1462, -900], [527, 1450, -1250], [537, 1428, -1560]];
const rail = (z) => {
	const k = clamp(RAIL.findIndex((one) => one[2] <= z), 1, RAIL.length - 1), [a, b] = [RAIL[k - 1], RAIL[k]], t = clamp((z - a[2]) / (b[2] - a[2]), 0, 1);
	return [mix(a[0], b[0], t), mix(a[1], b[1], t)];
};
const nearRail = (reach, down) => ([x, y, z]) => { if (z > 640 || z < -1600) return false; const [a, b] = rail(z); return abs(x - a - 8) < reach && y - b < 24 && b - y < down; };
/** The lining and the roof's frame above it, which the bag can't get past. */
const behindRail = ([x, y, z]) => { const [a, b] = rail(z); return y > b + 14 || (y > b - 22 && x < a - 24) || (x > a + 5 && y < b - 16 && y > b - 330 && RAMPS.some(([low, high]) => z > low && z < high)); };
/** Where a pillar's cover stands in the way, a ramp leads the bag over it, or it would fall behind the cover. */
const RAMPS = [[-225, -95], [-1240, -1040], [-1600, -1480]];

/**
 * The bags. `flap`: where its cover's lower half lies once it's open, which the bag then hangs over. `liters`: how full. `fill`: ms from the spark until it's full, and `spark`: ms after the first touch. `vents`: mm² of holes. `keep`: how
 * much stays in it for good. `pack`: half of its can, across, along, and how deep it lies in it.
 */
export const BAGS = {
	driver: {
		frame: wheel, box: [[40, 640, -140], [700, 1420, 640]], seed: [370, 1150, 100], skip: /^wheel-airbag/, spark: 15, fill: 30, liters: 35, vents: 2 * PI * 17 ** 2, pack: [72, 66, 30],
		cloth: () => pillow(13, () => 390), tethers: { ring: 0.33, far: 285 }, straps: 0.1, flap: [[-80, -128, 12], [80, -76, 68]], aim: lens(() => 390, 130, 150)
	},
	passenger: {
		frame: dash, box: [[-790, 560, -160], [20, 1480, 1200]], seed: [-400, 1150, 200], skip: /^passenger-airbag|^dash-wire-airbag/, spark: 25, fill: 32, liters: 75, vents: 2 * PI * 25 ** 2, pack: [130, 55, 25],
		// The dashboard's skin opens above it, and nothing between it and there.
		hole: [[-140, -90, -20], [140, 70, 110]], straps: 0.07, flap: [[-144, -165, 30], [144, -97, 100]],
		cloth: () => {
			const { points, faces } = ball(13);
			// A sack that stands on its mouth: a bit up, then around a bend below the windshield, and back toward the seat, where it's tallest.
			const [first, bend, back] = [40, 110, 470], quarter = (bend * PI) / 2;
			return { faces, rest: points.map((p) => {
				const long = hypot(...p), [a, b, c] = p.map((v) => v / long);
				const share = asin(clamp(c, -1, 1)) / PI + 0.5, turn = Math.atan2(b, a), wide = max(sin(share * PI), 1e-6) ** 0.36;
				const way = share * (first + quarter + back), angle = clamp((way - first) / bend, 0, PI / 2);
				const up = min(way, first) + bend * sin(angle), behind = bend * (1 - cos(angle)) + max(way - first - quarter, 0);
				const r = round4(mix(170, 250, clamp(share * 2, 0, 1)) * wide, mix(62, 205, clamp((share - 0.32) * 2.8, 0, 1)) * wide, 3)(turn);
				const [u, v] = [cos(turn) * r, sin(turn) * r];
				return [u, -behind + v * cos(angle), up + v * sin(angle)];
			}) };
		},
		aim: (one) => one,
		// Out of the dashboard first, or it would push against its can's wall.
		via: ([p, q, r]) => [p * 0.55, clamp(q * 0.2, -70, 45), 95 + max(r, 0) * 0.3]
	},
	knee: {
		frame: knee, box: [[40, 380, 240], [660, 960, 820]], seed: [300, 650, 590], skip: /^knee-airbag/, spark: 15, fill: 25, liters: 17, vents: 2 * PI * 9 ** 2, pack: [118, 26, 20],
		hole: [[-125, -40, -25], [125, 40, 60]], cloth: () => pillow(11, round4(265, 215, 3.6)), tethers: { ring: 0.45, far: 125 }, straps: 0.12, flap: [[-127, -92, 2], [127, -44, 46]], aim: lens(round4(265, 215, 3.6), 62, 78)
	},
	side: {
		frame: seat, box: [[440, 420, -300], [860, 1300, 560]], seed: [560, 1010, 230], skip: /^front-seat-left-airbag|^front-belt-left/, spark: 6, fill: 12, liters: 9, vents: PI * 16 ** 2, pack: [112, 11, 45],
		// The seam in the cover's edge opens, and the foam before it gives way.
		hole: [[-118, -16, -50], [118, 50, 160]], shift: [30, 46, 135],
		cloth: () => pillow(12, round4(235, 180, 3)), tethers: { ring: 0.5, far: 110 }, straps: 0.05, aim: lens(round4(235, 180, 3), 58, 0)
	},
	curtain: {
		curtain: true, box: [[380, 780, -1760], [860, 1580, 760]], seed: [500, 1100, -300], skip: /^curtain-airbag|handle|^visor|belt-left/, spark: 6, fill: 22, liters: 26, vents: 0, keep: 0.86, pack: [0, 0, 0]
	}
};

/**
 * Where a flat pillow's points go when it's full: its rim comes in, and its middle rises. `thick`: half of that, and `lift`: how far its middle is from the
 * frame. The cloth is as long as this shape needs, and 3% longer at its rim, where the real ones pucker along the seam.
 */
function lens(outline, thick, lift) {
	return ([x, y, z]) => {
		const long = hypot(x, y), r = min(long / outline(Math.atan2(y, x)), 1), out = long ? (0.77 * sin((r * PI) / 2) ** 0.95 * outline(Math.atan2(y, x))) / long : 0;
		return [x * out, y * out, lift + sign(z) * thick * max(cos((r * PI) / 2), 0) ** 1.15];
	};
}

/** Along the rail, 77 by 16 points on each side, sewn at its rim and along the lines between its rooms. */
function curtain() {
	const [nz, ny] = [76, 15], points = [], start = [], goal = [], faces = [], fixed = [], sewn = [], uv = [];
	const ahead = 560, behind = -1540, ids = [[], []];
	for (const side of [0, 1]) for (let i = 0; i <= nz; i++) for (let j = 0; j <= ny; j++) {
		const rim = i === 0 || i === nz || j === 0 || j === ny;
		if (side && rim) { ids[1].push(ids[0][i * (ny + 1) + j]); continue; }
		const z = mix(ahead, behind, i / nz), [x, y] = rail(z);
		// Shorter at the front, where the window ends in a point, and behind the last row.
		const deep = 455 * min(1, 0.4 + (ahead - z) / 420, 0.62 + (z - behind) / 500), v = (j / ny) * deep;
		ids[side].push(points.length);
		if (j === 0 && i % 3 === 0) fixed.push(points.length);
		points.push([side ? 1 : 0, -v, z]);
		uv.push([z, v]);
		// Rooms side by side, each round between its seams.
		const swells = 42 * sqrt(abs(sin((i / 6) * PI))) * sqrt(max(sin(clamp((v - 20) / (deep - 20), 0, 1) * PI), 0));
		goal.push([x + 14 + v * 0.16 + (side ? 1 : -1) * swells, y - 6 - v * 0.95, z]);
		start.push([x + 6 - zig(v, 13) * 0.6 + (side ? 2 : 0), y - zig(v, 13) * 0.7 - v * 0.012, z]);
	}
	const nth = (side, i, j) => ids[side][i * (ny + 1) + j];
	for (const side of [0, 1]) for (let i = 0; i < nz; i++) for (let j = 0; j < ny; j++) {
		const q = [nth(side, i, j), nth(side, i, j + 1), nth(side, i + 1, j + 1), nth(side, i + 1, j)];
		const two = (i + j) % 2 ? [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] : [[q[0], q[1], q[3]], [q[1], q[2], q[3]]];
		for (const [a, b, c] of two) faces.push(side ? [a, b, c] : [a, c, b]);
	}
	// Rooms of some 170 mm, open at the top, where the gas comes along, and flat where there's only a pillar beside it.
	const z = (i) => mix(ahead, behind, i / nz), pillars = [[-60, -190], [-1085, -1195]];
	for (let i = 1; i < nz; i++) for (let j = 1; j < ny; j++) {
		const seam = i % 6 === 0 && j > 3 && j < ny - 1, flat = pillars.some(([a, b]) => z(i) < a && z(i) > b) && j > 4;
		if (seam || flat) sewn.push([nth(0, i, j), nth(1, i, j)]);
	}
	return { rest: points, start, goal, faces, fixed, sewn, uv };
}

/** When a picture of it is kept, in ms after its spark: often while it fills. */
export const TIMES = (fill) => [0, ...[0.08, 0.16, 0.25, 0.34, 0.44, 0.55, 0.67, 0.8, 0.93, 1.1, 1.4].map((v) => v * fill), 70, 110, 200, 400, 800, 1500, 2600, 4000];

/** The room that one bag has, with its cover open. */
export function roomOf(id, pieces) {
	const bag = BAGS[id], f = bag.frame;
	const holes = bag.curtain ? [nearRail(34, 70)] : [box(f, ...(bag.hole ?? [[-bag.pack[0] - 8, -bag.pack[1] - 8, -bag.pack[2]], [bag.pack[0] + 8, bag.pack[1] + 8, 60]]))];
	// The can, but for its open side.
	const [a, b, c] = bag.pack, inner = f && box(f, [-a - 8, -b - 8, -c], [a + 8, b + 8, 1e4]), outer = f && box(f, [-a - 30, -b - 30, -c - 25], [a + 30, b + 30, id === 'side' ? -c : c]);
	return new Room(pieces, bag.box, { skip: bag.skip, holes, walls: f ? [(p) => outer(p) && !inner(p), ...(bag.flap ? [box(f, ...bag.flap)] : [])] : [behindRail], seed: bag.seed });
}

/** Lets one bag open. */
export function open(id, pieces) {
	const bag = BAGS[id], f = bag.frame, times = TIMES(bag.fill), [a, b, c] = bag.pack, room = roomOf(id, pieces);
	const cloth = bag.curtain ? curtain() : bag.cloth();
	const flat = cloth.rest, n = flat.length;
	const rest = bag.aim && id !== 'passenger' ? flat.map((one) => bag.aim(one).map((v, k) => v * (k < 2 ? 1 + 0.03 * min(hypot(one[0], one[1]) / 300, 1) : 1))) : flat;
	// Outward has to be outward in the car, too: a frame that's mirrored would blow the bag up inside out.
	const mirrored = f && dot([f.x[1] * f.y[2] - f.x[2] * f.y[1], f.x[2] * f.y[0] - f.x[0] * f.y[2], f.x[0] * f.y[1] - f.x[1] * f.y[0]], f.z) < 0 !== !!bag.shift;
	const faces = mirrored ? cloth.faces.map(([p, q, r]) => [p, r, q]) : cloth.faces;
	const x = new Float64Array(n * 3), v = new Float64Array(n * 3), was = new Float64Array(n * 3), push = new Float64Array(n * 3), area = new Float64Array(n);
	/** The side bag's panel stands along the car, so what's flat about it is another direction than for the others. */
	const placed = flat.map(([p, q, r]) => (bag.shift ? [p + bag.shift[0], r, q + bag.shift[2]] : [p, q, r]));
	placed.forEach(([p, q, r], k) => {
		const at = cloth.start ? cloth.start[k] : bag.shift
			? f.out([zig(p, a - 6), clamp(q * 3, -8, 8) + zig(r, 6) * 0.3, -c + 6 + abs(zig(r, 34)) * 1.1])
			: f.out([zig(p, a - 4), zig(q, b - 4), clamp(-c + 6 + (abs(r) > 1 ? abs(zig(r, c - 6)) : (r > 0 ? 9 : 0) + (hypot(p, q) / 500) * c), -c + 3, c)]);
		x.set(at, k * 3);
	});
	/** Where each point belongs once it's full. A pull leads it along while it fills, since folds without a skin of their own would get caught in each other. */
	const goal = new Float64Array(n * 3), via = bag.via && flat.flatMap((one) => f.out(bag.via(one)));
	flat.forEach((one, k) => {
		const [p, q, r] = bag.aim ? bag.aim(one) : [0, 0, 0];
		goal.set(bag.curtain ? cloth.goal[k] : f.out(bag.shift ? [p + bag.shift[0], r + bag.shift[1], q + bag.shift[2]] : [p, q, r]), k * 3);
	});
	if (bag.curtain) for (let k = 0; k < n; k++) for (let turn = 0; turn < 30 && room.at(...goal.subarray(k * 3, k * 3 + 3)) < 7; turn++) goal[k * 3] -= 5;
	const edges = new Map(), beside = new Map(), apart = (i, j) => hypot(...rest[i].map((one, k) => one - rest[j][k]));
	for (const [p, q, r] of faces) {
		for (const [i, j, k] of [[p, q, r], [q, r, p], [r, p, q]]) {
			const key = i < j ? i * n + j : j * n + i;
			if (!edges.has(key)) edges.set(key, [min(i, j), max(i, j), apart(i, j)]);
			// Across each edge, too: threads that only pull would else let the cloth grow where no edge runs.
			if (beside.has(key)) { const other = beside.get(key); edges.set(-key - 1, [k, other, apart(k, other)]); } else beside.set(key, k);
		}
		const [u, w] = [q, r].map((i) => rest[i].map((one, k) => one - rest[p][k]));
		const size = hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2;
		for (const i of [p, q, r]) area[i] += size / 3;
	}
	const ties = [...edges.values()];
	const strings = [];
	// Straps inside keep it from growing into a ball: from a ring on the panel toward the person back to its mouth.
	if (bag.tethers) flat.forEach((one, k) => {
		const far = hypot(one[0], one[1]), most = max(...flat.map((two) => hypot(two[0], two[1])));
		if (one[2] > 0 && abs(far / most - bag.tethers.ring) < 0.05) {
			const back = flat.findIndex((two) => two[2] < 0 && hypot(two[0] - one[0] * (id === 'driver' ? 0.3 : 1), two[1] - one[1] * (id === 'driver' ? 0.3 : 1)) < 24);
			if (back >= 0) strings.push([k, back, bag.tethers.far]);
		}
	});
	for (const [i, j] of cloth.sewn ?? []) strings.push([i, j, 1]);
	/** Its mouth, held by the can. */
	const held = new Uint8Array(n);
	if (cloth.fixed) for (const k of cloth.fixed) held[k] = 1;
	else {
		const key = placed.map(([p, q, r]) => (id === 'passenger' ? hypot(q, r) : bag.shift ? r + abs(p) * 0.4 : hypot(p, q) + (r > 0 ? 1e4 : 0)));
		const line = [...key].sort((p, q) => p - q)[round(n * bag.straps * 0.5)];
		key.forEach((one, k) => { if (one <= line) held[k] = 1; });
	}
	const mass = Float64Array.from(area, (one) => max(one, 30) * 0.24e-6);
	const volume = () => {
		let sum = 0;
		for (const [p, q, r] of faces) {
			const i = p * 3, j = q * 3, k = r * 3;
			sum += x[i] * (x[j + 1] * x[k + 2] - x[j + 2] * x[k + 1]) + x[i + 1] * (x[j + 2] * x[k] - x[j] * x[k + 2]) + x[i + 2] * (x[j] * x[k + 1] - x[j + 1] * x[k]);
		}
		return sum / 6e6;
	};
	const from = x.slice();
	/** From its can to its goal, on `by` of its way. */
	const onWay = (i, by) => (!via ? mix(from[i], goal[i], by) : by < 0.3 ? mix(from[i], via[i], by / 0.3) : mix(via[i], goal[i], (by - 0.3) / 0.7));
	const frames = [], log = [];
	let gas = 0, time = 0, deepest = 0, most = 0, fullAt;
	// As it's drawn, against what's published: the log says both.
	const size = bag.curtain ? 0 : abs(faces.reduce((sum, [i, j, k]) => { const [a, b, c] = [rest[i], rest[j], rest[k]]; return sum + a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0]); }, 0) / 6e6);
	const full = bag.liters, keep = bag.keep ?? 0;
	const record = () => { const p = new Float32Array(x); frames.push(p); log.push(round(volume() * 10) / 10); };
	record();
	for (let next = 1; next < times.length; ) {
		const filling = time < bag.fill * 1.6, dt = filling ? 0.04 : time < 250 ? 0.1 : 0.25, s = dt / 1000;
		const now = max(volume(), 0.05);
		most = max(most, now);
		if (now > full * 0.95) fullAt ??= time;
		// Most of the gas comes in the first half, more than what gets lost. Pressure in Pa above the air's.
		if (time < bag.fill) gas = full * 1.12 * (time / bag.fill) * (2 - time / bag.fill);
		const pressure = clamp((gas / now - 1) * 1e5, 0, filling ? (bag.curtain ? 45000 : 9000) : 4000);
		// Out of the vents by Bernoulli, and through the cloth. The bag is never sucked empty.
		if (time >= bag.fill && gas > full * keep) gas -= (sqrt((2 * pressure) / 1.1) * (bag.vents + 60) * 0.7 * 1e-6 * s) * 1000 + (time > 200 ? gas * s * (keep ? 0.02 : 0.32) : 0);
		push.fill(0);
		for (const [p, q, r] of faces) {
			const i = p * 3, j = q * 3, k = r * 3;
			const ux = x[j] - x[i], uy = x[j + 1] - x[i + 1], uz = x[j + 2] - x[i + 2], wx = x[k] - x[i], wy = x[k + 1] - x[i + 1], wz = x[k + 2] - x[i + 2];
			const by = (pressure * 1e-6) / 6, fx = (uy * wz - uz * wy) * by, fy = (uz * wx - ux * wz) * by, fz = (ux * wy - uy * wx) * by;
			for (const o of [i, j, k]) (push[o] += fx), (push[o + 1] += fy), (push[o + 2] += fz);
		}
		const slows = exp(-s * (filling ? 14 : 7));
		const by = time / bag.fill, end = bag.curtain ? 3 : 1.5, leads = by < end ? (bag.curtain ? 90000 : 700000) * clamp((by - (bag.curtain ? 0.12 : 0)) / (bag.curtain ? 0.5 : 0.1), 0, 1) * clamp((end - by) / 0.4, 0, 1) * (30 / bag.fill) ** 2 : 0, goes = bag.curtain ? 1 : (1 - (1 - clamp((by - 0.05) / 0.95, 0, 1)) ** 1.7), eases = leads ? (bag.curtain ? 260 : 1100) : 0;
		was.set(x);
		for (let k = 0; k < n; k++) {
			if (held[k]) continue;
			for (let o = 0; o < 3; o++) {
				const i = k * 3 + o;
				if (leads) v[i] += ((onWay(i, goes) - x[i]) / 1000) * leads * s - v[i] * eases * s;
				v[i] = clamp((v[i] + (push[i] / mass[k] - (o === 1 ? 9.81 : 0)) * s) * slows, -75, 75);
				x[i] += v[i] * s * 1000;
			}
		}
		for (let turn = 0; turn < (filling ? 6 : 5); turn++) {
			// Cloth only pulls. It may lie in as many folds as it likes.
			const pull = (i, j, long, soft = 1) => {
				const [p, q] = [i * 3, j * 3], dx = x[q] - x[p], dy = x[q + 1] - x[p + 1], dz = x[q + 2] - x[p + 2], is = hypot(dx, dy, dz);
				if (is <= long) return;
				const [wi, wj] = [held[i] ? 0 : 1 / mass[i], held[j] ? 0 : 1 / mass[j]];
				if (!(wi + wj)) return;
				const by = ((is - long) / is / (wi + wj)) * soft;
				x[p] += dx * by * wi; x[p + 1] += dy * by * wi; x[p + 2] += dz * by * wi;
				x[q] -= dx * by * wj; x[q + 1] -= dy * by * wj; x[q + 2] -= dz * by * wj;
			};
			if (turn % 2) for (let k = ties.length - 1; k >= 0; k--) pull(...ties[k]);
			else for (const one of ties) pull(...one);
			for (const [i, j, long] of strings) pull(i, j, long, long < 5 ? 1 : 0.5);
			for (let k = 0; k < n; k++) {
				if (held[k]) continue;
				const i = k * 3, d = room.at(x[i], x[i + 1], x[i + 2]);
				if (d >= 5) continue;
				const e = 5, gx = room.at(x[i] + e, x[i + 1], x[i + 2]) - room.at(x[i] - e, x[i + 1], x[i + 2]), gy = room.at(x[i], x[i + 1] + e, x[i + 2]) - room.at(x[i], x[i + 1] - e, x[i + 2]), gz = room.at(x[i], x[i + 1], x[i + 2] + e) - room.at(x[i], x[i + 1], x[i + 2] - e), g = hypot(gx, gy, gz) || 1;
				const by = min(5 - d, 14) / g;
				x[i] += gx * by; x[i + 1] += gy * by; x[i + 2] += gz * by;
				// It sticks a bit to what it touches.
				if (!turn) for (let o = 0; o < 3; o++) x[i + o] = mix(x[i + o], was[i + o], filling ? 0.04 : 0.2);
			}
		}
		for (let i = 0; i < x.length; i++) v[i] = (x[i] - was[i]) / 1000 / s;
		time += dt;
		if (time >= times[next] - dt / 2) { record(); next++; }
	}
	for (const one of frames.slice(6)) for (let k = 0; k < n; k++) if (!held[k]) deepest = min(deepest, room.at(one[k * 3], one[k * 3 + 1], one[k * 3 + 2]));
	const stretch = max(...ties.map(([i, j, long]) => (long > 8 ? hypot(x[i * 3] - x[j * 3], x[i * 3 + 1] - x[j * 3 + 1], x[i * 3 + 2] - x[j * 3 + 2]) / long : 1)));
	return { id, size, times, frames, faces, rest: flat, uv: cloth.uv ?? flat.map(([p, q]) => [p, q]), log, most, fullAt, deepest, stretch, spark: bag.spark };
}

/** The points where its vents are: nearest to where they should be on the panels. */
function vents({ id, rest }) {
	const near = ([x, y, z]) => rest.reduce((best, one, k) => { const far = hypot(one[0] - x, one[1] - y, (one[2] - z) * (id === 'driver' ? 100 : 1)); return far < best[1] ? [k, far] : best; }, [0, Infinity])[0];
	return { driver: [[-125, 150, -0.5], [125, 150, -0.5]], passenger: [[-245, -200, 330], [245, -200, 330]], side: [[-150, 60, 0.5]], knee: [], curtain: [] }[id].map(near);
}

/** Numbers in whole mm, each as the change since the picture before, low bytes first and then high ones: that packs best. */
export function pack(made) {
	const head = [], bodies = [];
	let at = 0;
	const put = (data) => { const bytes = Buffer.from(data.buffer, data.byteOffset, data.byteLength), from = at; bodies.push(bytes); at += bytes.length; return [from, bytes.length]; };
	for (const { id, times, frames, faces, uv, rest, spark } of made) {
		const n = uv.length, moves = new Int16Array(frames.length * n * 3);
		let before = new Int32Array(n * 3);
		frames.forEach((one, k) => { const now = Int32Array.from(one, round); for (let axis = 0; axis < 3; axis++) for (let i = 0; i < n; i++) moves[(k * 3 + axis) * n + i] = now[i * 3 + axis] - before[i * 3 + axis]; before = now; });
		const raw = new Uint8Array(moves.buffer), split = new Uint8Array(raw.length);
		for (let i = 0; i < moves.length; i++) (split[i] = raw[i * 2]), (split[moves.length + i] = raw[i * 2 + 1]);
		head.push({ id, spark, times: times.map((t) => round(t * 10) / 10), points: n, moves: put(split), faces: put(Uint16Array.from(faces.flat())), uv: put(Int16Array.from(uv.flat(), round)), vents: vents({ id, rest }) });
	}
	const json = Buffer.from(JSON.stringify(head));
	const long = Buffer.alloc(4);
	long.writeUInt32LE(json.length);
	return gzipSync(Buffer.concat([long, json, ...bodies]), { level: 9 });
}

export async function cabin() {
	const all = await scene(CABIN);
	return whole(all.parts());
}

const tell = (one) => {
	const last = one.frames[14], [low, high] = [min, max].map((pick) => [0, 1, 2].map((k) => round(last.reduce((v, w, i) => (i % 3 === k ? pick(v, w) : v), pick === min ? 1e9 : -1e9))));
	console.log(`${one.id}: ${one.uv.length} points, drawn for ${one.size.toFixed(0)} l, ${one.most.toFixed(0)} l at most, full after ${one.fullAt?.toFixed(0)} ms, ${(-one.deepest).toFixed(1)} mm into things, stretched by ${((one.stretch - 1) * 100).toFixed(0)}%\n  liters ${one.log.join(' ')}\n  after 0.1 s from ${low} to ${high}`);
};
if (!isMainThread && workerData?.airbag) parentPort.postMessage(open(workerData.airbag, await cabin()));
else if (import.meta.filename === process.argv[1]) {
	const wanted = process.argv.slice(2), ids = Object.keys(BAGS).filter((id) => !wanted.length || wanted.includes(id));
	const made = await Promise.all(ids.map((id) => new Promise((done, fail) => new Worker(import.meta.filename, { workerData: { airbag: id } }).once('message', done).once('error', fail))));
	made.forEach(tell);
	if (!wanted.length) {
		mkdirSync(join(FILE, '..'), { recursive: true });
		const bytes = pack(made);
		writeFileSync(FILE, bytes);
		console.log(`${FILE}: ${(bytes.length / 1000).toFixed(0)} kB`);
	}
}
