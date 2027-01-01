/**
 * Finds dents and waves in painted panels: along a straight cut through a panel, a reflection should run one way. Where the surface's
 * direction turns back, the metal is wavy, and a zebra shows an island there. Counts by how many degrees it runs back, per cut.
 *
 *   node blender/waves.mjs [body.glb]                    # each region: how far reflections run back, in the middle and at worst
 *   node blender/waves.mjs body.glb door-front --rows    # cut by cut, with the places where it turns
 *   node blender/waves.mjs private/imports/sketchfab-prius-v/2012_toyota_prius_v.glb      # the car that our surface comes from
 *
 * A turn of less than `LEAST` degrees is the noise of triangles and of rounded normals.
 */
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { join } from 'node:path';

const LEAST = 0.35;
/** The front door's handle and the rear one's sit in pressed bowls: [along, up, how far]. */
const BOWLS = [[-0.03, 0.885, 0.17], [-1.15, 0.94, 0.17], [-0.02, 0.9, 0.17], [-1.14, 0.94, 0.17]];
/**
 * Where to cut. `cut`: the axis that stays the same (0 left, 1 up, 2 front), at the places `at`, in meters. `along`: the axis that it runs along,
 * from and to. `most`: how many degrees a reflection may run back, in the mean of its cuts; a fender has more, since the
 * wheel arch's flare is real. `out`: the axis on which the outermost surface counts. They keep clear of the real creases that run across a cut: shoulder line,
 * fold above the sill, wheel arches' lips, the hood's V, and the bumpers' folds.
 */
export const REGIONS = {
	'door-front': { most: 1, cut: 1, at: [0.42, 0.48, 0.54, 0.6, 0.66, 0.72, 0.78], along: [2, -0.13, 0.74], out: 0 },
	'door-rear': { most: 1.2, cut: 1, at: [0.5, 0.56, 0.62, 0.68, 0.74, 0.8], along: [2, -0.98, -0.2], out: 0 },
	'doors-upright': { most: 4, cut: 2, at: [-0.9, -0.75, -0.6, -0.45, -0.3, 0, 0.15, 0.3, 0.45, 0.6], along: [1, 0.44, 0.8], out: 0 },
	fender: { most: 8, cut: 1, at: [0.77, 0.8, 0.83], along: [2, 1.03, 1.5], out: 0 },
	quarter: { most: 1, cut: 1, at: [0.78, 0.9], along: [2, -1.84, -1.42], out: 0 },
	roof: { most: 2.5, cut: 0, at: [0.02, 0.12, 0.22, 0.32, 0.42], along: [2, -1.65, 0.2], out: 1 },
	'roof-across': { most: 0.5, cut: 2, at: [-1.4, -1.1, -0.8, -0.5, -0.2, 0.1], along: [0, 0.02, 0.43], out: 1 },
	hood: { most: 1.5, cut: 0, at: [0.05, 0.12, 0.2, 0.3, 0.4, 0.5], along: [2, 1.5, 2.0], out: 1 },
	'hood-across': { most: 1.5, cut: 2, at: [1.5, 1.6, 1.7, 1.8, 1.9], along: [0, 0.02, 0.5], out: 1 },
	'bumper-front-side': { most: 2.5, cut: 1, at: [0.5, 0.55, 0.6], along: [2, 1.8, 2.1], out: 0 },
	'bumper-rear-side': { most: 1.2, cut: 1, at: [0.45, 0.5, 0.55, 0.6], along: [2, -2.05, -1.8], out: 0 },
	'bumper-rear-back': { most: 0.6, cut: 1, at: [0.5, 0.55, 0.6], along: [0, 0.02, 0.55], out: 2, back: true },
	tailgate: { most: 1, cut: 1, at: [0.68, 0.7], along: [0, 0.02, 0.5], out: 2, back: true }
};

/** Every painted triangle of a file, in meters: corners, and the normals there. `of`: which materials, and `REGIONS` may be others for `waves`. */
export async function painted(file, of = /^(carpaint|paint-car)$/) {
	await MeshoptDecoder.ready;
	const document = await new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }).read(file);
	const places = [], ways = [];
	for (const node of document.getRoot().listNodes()) for (const one of node.getMesh()?.listPrimitives() ?? []) {
		if (!of.test(one.getMaterial()?.getName())) continue;
		const m = node.getWorldMatrix(), [p, n] = ['POSITION', 'NORMAL'].map((name) => one.getAttribute(name)), index = one.getIndices();
		// The borrowed car is in centimeters.
		const scale = file.includes('sketchfab-prius-v') ? 0.01 : 1;
		for (let k = 0; k < index.getCount(); k++) {
			const i = index.getScalar(k), a = p.getElement(i, []), b = n.getElement(i, []);
			places.push(...[0, 1, 2].map((r) => scale * (m[r] * a[0] + m[4 + r] * a[1] + m[8 + r] * a[2] + m[12 + r])));
			const w = [0, 1, 2].map((r) => m[r] * b[0] + m[4 + r] * b[1] + m[8 + r] * b[2]), size = Math.hypot(...w);
			ways.push(...w.map((v) => v / size));
		}
	}
	return { places: Float64Array.from(places), ways: Float64Array.from(ways) };
}

/** The outermost surface along one cut: [place along, normal], every `step`, each the mean of what's within `wide`. */
export function profile({ places, ways }, { cut, along: [axis, from, to], out, back }, at, step = 0.01, wide = 0.012) {
	const count = Math.round((to - from) / step) + 1, best = Array.from({ length: count }, () => null), sign = back ? -1 : 1;
	for (let t = 0; t < places.length; t += 9) {
		const d = [0, 3, 6].map((c) => places[t + c + cut] - at);
		if (d[0] > 0 === d[1] > 0 && d[1] > 0 === d[2] > 0) continue;
		const ends = [];
		for (const [a, b] of [[0, 1], [1, 2], [2, 0]]) if (d[a] > 0 !== d[b] > 0) {
			const s = d[a] / (d[a] - d[b]), mix = (from_, k) => from_[t + a * 3 + k] * (1 - s) + from_[t + b * 3 + k] * s;
			ends.push([mix(places, axis), mix(places, out) * sign, [0, 1, 2].map((k) => mix(ways, k))]);
		}
		if (ends[0][0] > ends[1][0]) ends.reverse();
		const [[x0, h0, n0], [x1, h1, n1]] = ends;
		if (n0[out] * sign < 0.15 && n1[out] * sign < 0.15) continue;
		for (let k = Math.max(0, Math.ceil((x0 - from) / step)); k < count && from + k * step <= x1; k++) {
			const s = (from + k * step - x0) / Math.max(x1 - x0, 1e-9), h = h0 + (h1 - h0) * s;
			if (!best[k] || h > best[k].h) best[k] = { h, n: n0.map((v, r) => v + (n1[r] - v) * s) };
		}
	}
	const found = best.map((one, k) => one && { x: from + k * step, ...one });
	// A hem's edge, a gap, or something in front of the panel: what stands off from its neighbors doesn't count.
	return found.filter((one, k) => one && [found[k - 2], found[k + 2]].every((other) => other && Math.abs(other.h - one.h) < 0.03)).map((one, _, all) => {
		const near = all.filter(({ x }) => Math.abs(x - one.x) <= wide), sum = [0, 1, 2].map((r) => near.reduce((total, { n }) => total + n[r], 0)), size = Math.hypot(...sum);
		return { x: one.x, n: sum.map((v) => v / size) };
	});
}

/** How many degrees a row of angles runs back in all, and where it turns. */
function back(row) {
	const turns = [row[0]];
	let way = 0, far = row[0];
	for (const one of row) {
		if (way >= 0 && one.a > far.a) far = one, way = far.a - turns.at(-1).a > LEAST ? 1 : way;
		else if (way <= 0 && one.a < far.a) far = one, way = turns.at(-1).a - far.a > LEAST ? -1 : way;
		else if (way && Math.abs(one.a - far.a) > LEAST) turns.push(far), way = -way, far = one;
	}
	turns.push(far);
	const steps = turns.slice(1).map((one, k) => one.a - turns[k].a), net = Math.abs(steps.reduce((a, b) => a + b, 0));
	return { back: (steps.reduce((a, b) => a + Math.abs(b), 0) - net) / 2, turns: turns.slice(1, -1).map(({ x }) => x) };
}

/** Per region: the degrees that reflections run back in each cut. */
export function waves(surface, only = Object.keys(REGIONS), regions = REGIONS) {
	return Object.fromEntries(only.map((name) => {
		const region = regions[name];
		const rows = region.at.map((at) => {
			let row = profile(surface, region, at);
			if (region.out === 0) row = row.filter(({ x }) => !BOWLS.some(([z, y, far]) => { const [a, b] = region.cut === 1 ? [x, at] : [at, x]; return Math.abs(a - z) < far && Math.abs(b - y) < 0.1; }));
			if (row.length < 5) return { at, back: NaN, turns: [] };
			// Two directions: along the cut, and across it, as seen from outside.
			const both = [region.along[0], region.cut].map((axis) => back(row.map(({ x, n }) => ({ x, a: (Math.asin(Math.max(-1, Math.min(1, n[axis]))) * 180) / Math.PI }))));
			return { at, back: both[0].back + both[1].back, turns: both.flatMap(({ turns }) => turns) };
		});
		const sorted = rows.map((one) => one.back).filter((one) => !Number.isNaN(one)).sort((a, b) => a - b);
		return [name, { rows, most: region.most, mean: sorted.reduce((a, b) => a + b, 0) / sorted.length, worst: sorted.at(-1), cuts: sorted.length }];
	}));
}

if (import.meta.main) {
	const [file = join(import.meta.dirname, '../assemblies/body/body.glb'), ...rest] = process.argv.slice(2), only = rest.filter((one) => !one.startsWith('--'));
	for (const [name, { rows, most, mean, worst, cuts }] of Object.entries(waves(await painted(file), only.length ? only : undefined))) {
		console.log(`${name.padEnd(20)} ${mean.toFixed(1).padStart(5)} degrees back, at worst ${worst?.toFixed(1)}, in ${cuts} cuts${mean > most ? `: wavy, since at most ${most} are fine` : ''}`);
		if (rest.includes('--rows')) for (const { at, back: far, turns } of rows) console.log(`   ${at}: ${far.toFixed(1)}${turns.length ? `, turns at ${turns.map((x) => x.toFixed(2)).join(' ')}` : ''}`);
	}
}
