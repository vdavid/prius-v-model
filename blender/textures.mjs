/** The fine grain of materials/materials.json, computed: small pictures that repeat without a seam. Ours, so no license. */
const SIZE = 256;

const hash = (x, y, seed) => {
	let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(seed, 2147483647);
	h = Math.imul(h ^ (h >>> 13), 1274126177);
	return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
const wrap = (value, by) => ((value % by) + by) % by;
const ease = (t) => t * t * t * (t * (t * 6 - 15) + 10);

/** Smooth noise around 0 that repeats after 1 in both ways, with `cells` bumps across. */
function noise(u, v, cells, seed) {
	const [x, y] = [u * cells, v * cells];
	const [i, j] = [Math.floor(x), Math.floor(y)];
	const slope = (a, b) => {
		const turn = hash(wrap(a, cells), wrap(b, cells), seed) * 2 * Math.PI;
		return Math.cos(turn) * (x - a) + Math.sin(turn) * (y - b);
	};
	const [s, t] = [ease(x - i), ease(y - j)];
	const mix = (a, b, k) => a + (b - a) * k;
	return mix(mix(slope(i, j), slope(i + 1, j), s), mix(slope(i, j + 1), slope(i + 1, j + 1), s), t);
}
const layers = (u, v, list, seed) => list.reduce((sum, [cells, much], k) => sum + much * noise(u, v, cells, seed + k), 0);

/** How much closer the nearest of scattered points is than the second one: 0 on the line between two cells. */
function cell(u, v, cells, seed) {
	const [x, y] = [u * cells, v * cells];
	let [first, second] = [9, 9];
	for (let j = Math.floor(y) - 1; j <= Math.floor(y) + 1; j++) {
		for (let i = Math.floor(x) - 1; i <= Math.floor(x) + 1; i++) {
			const [a, b] = [wrap(i, cells), wrap(j, cells)];
			const far = Math.hypot(i + 0.15 + 0.7 * hash(a, b, seed) - x, j + 0.15 + 0.7 * hash(a, b, seed + 1) - y);
			[first, second] = far < first ? [far, first] : [first, Math.min(second, far)];
		}
	}
	return second - first;
}

/**
 * A napped cloth from above: thousands of short, soft hairs that lie every which way, the later ones on top. Heights from 0 to 1, `size` x `size`,
 * without a seam. The site draws its ceiling with the same ones (web/src/car/nap.ts).
 */
export function hairs(size = SIZE, seed = 61) {
	const high = new Float32Array(size * size);
	const count = Math.round((size * size) / 17);
	for (let n = 0; n < count; n++) {
		const [x0, y0, long, wide] = [hash(n, 1, seed) * size, hash(n, 2, seed) * size, size * (0.03 + 0.055 * hash(n, 3, seed)), size * (0.0032 + 0.0022 * hash(n, 4, seed))];
		let way = hash(n, 5, seed) * 2 * Math.PI, [x, y] = [x0, y0];
		const bends = (hash(n, 6, seed) - 0.5) * 0.22, lies = 0.35 + (0.4 * n) / count, reach = Math.ceil(wide * 2);
		for (let s = 0; s < long; s += 0.7) {
			// A hair rises from the cloth, and its tip comes down again.
			const top = lies + 0.25 * Math.sin((Math.PI * s) / long);
			for (let j = -reach; j <= reach; j++) for (let i = -reach; i <= reach; i++) {
				const [a, b] = [Math.floor(x) + i, Math.floor(y) + j];
				const here = top * Math.exp(-(((a - x) ** 2 + (b - y) ** 2) / wide ** 2));
				const k = wrap(b, size) * size + wrap(a, size);
				if (here > high[k]) high[k] = here;
			}
			way += bends;
			x += 0.7 * Math.cos(way);
			y += 0.7 * Math.sin(way);
		}
	}
	return high;
}
let nap;

/** Heights, in widths of the picture. */
const HEIGHTS = {
	cast: (u, v) => 0.05 * layers(u, v, [[9, 1], [18, 0.7], [37, 0.45]], 11),
	grain: (u, v) => 0.012 * ease(Math.min(1, cell(u, v, 15, 5) / 0.45)) + 0.004 * noise(u, v, 40, 9),
	// Soft pebbles of uneven size, with shallow creases between them, as on embossed seat covers.
	leather: (u, v) => 0.009 * ease(Math.min(1, cell(u + 0.02 * noise(u, v, 6, 71), v + 0.02 * noise(u, v, 6, 72), 21, 7) / 0.6)) + 0.012 * noise(u, v, 7, 75) + 0.0015 * noise(u, v, 60, 76),
	// Needled fibers: short tufts that lie every which way.
	pile: (u, v) => 0.05 * layers(u, v, [[10, 0.7], [23, 0.9], [47, 0.9]], 81) + 0.012 * ease(Math.min(1, cell(u, v, 26, 85) / 0.5)),
	nap: (u, v) => 0.0042 * (nap ??= hairs())[wrap(Math.round(v * SIZE), SIZE) * SIZE + wrap(Math.round(u * SIZE), SIZE)],
	// Twill: ribs that run at a slant across a belt.
	webbing: (u, v) => 0.012 * Math.sin(2 * Math.PI * (8 * u + 8 * v)) * (0.7 + 0.3 * Math.sin(2 * Math.PI * 16 * u)) + 0.004 * noise(u, v, 30, 91),
	// Along v: the ribs of a sleeve, flat on top and steep beside it, and tape whose turns each end in a step.
	loom: (u, v) => 0.036 * ease(Math.min(1, Math.max(0, 1.25 * Math.abs(wrap(v * 4, 1) - 0.5) * 2 - 0.05))),
	tape: (u, v) => 0.016 * ease(Math.min(1, wrap(v * 2, 1) / 0.05)) * (1 - 0.35 * wrap(v * 2, 1)) + 0.006 * layers(u, v, [[5, 1], [13, 0.5]], 51),
	weave: (u, v) => 0.006 * Math.sin(2 * Math.PI * 12 * u) * Math.sin(2 * Math.PI * 12 * v),
	turned: (u, v) => 0.0022 * layers(0.5 / 64, v, [[64, 1], [32, 0.8], [16, 0.6]], 21)
};
/** How rough, as a share of the roughest. */
const ROUGH = { mottle: (u, v) => 0.94 + 0.1 * layers(u, v, [[4, 1], [9, 0.6], [21, 0.4], [60, 0.3]], 31) };

const byte = (value) => Math.max(0, Math.min(255, Math.round(value * 255)));

/** `{ width, height, pixels (RGBA), mean }` of one texture. `mean` is the average roughness. */
export function texture(name) {
	const pixels = new Uint8ClampedArray(SIZE * SIZE * 4).fill(255);
	let sum = 0;
	for (let y = 0; y < SIZE; y++) {
		for (let x = 0; x < SIZE; x++) {
			const [u, v, d] = [x / SIZE, y / SIZE, 1 / SIZE];
			let rgb;
			if (ROUGH[name]) {
				const rough = byte(ROUGH[name](u, v));
				sum += rough / 255;
				rgb = [255, rough, 255];
			} else {
				const at = HEIGHTS[name];
				// Green means up in the picture, and v grows downward.
				const slope = [(at(u - d, v) - at(u + d, v)) / (2 * d), (at(u, v + d) - at(u, v - d)) / (2 * d)];
				const long = Math.hypot(...slope, 1);
				rgb = [...slope.map((s) => byte(0.5 + s / long / 2)), byte(0.5 + 0.5 / long)];
			}
			pixels.set(rgb, (y * SIZE + x) * 4);
		}
	}
	return { width: SIZE, height: SIZE, pixels, mean: ROUGH[name] ? sum / SIZE / SIZE : 1 };
}
