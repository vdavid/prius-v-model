/** The leak test, tried on shapes whose answers are known. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Grid, side, skin } from './voxels.mjs';

/** A box's skin, seen from outside, or from within. `without`: leaves out the side at the high x. */
function box([x0, y0, z0], [x1, y1, z1], { inward = false, without = false } = {}) {
	const points = [0, 1, 2, 3, 4, 5, 6, 7].flatMap((k) => [k & 1 ? x1 : x0, k & 2 ? y1 : y0, k & 4 ? z1 : z0]);
	const quads = [[0, 4, 6, 2], [1, 3, 7, 5], [0, 1, 5, 4], [2, 6, 7, 3], [0, 2, 3, 1], [4, 5, 7, 6]].filter((_, k) => !without || k !== 1);
	const index = quads.flatMap(([a, b, c, d]) => (inward ? [a, c, b, a, d, c] : [a, b, c, a, c, d]));
	return { points, index };
}
function join(...shapes) {
	const out = { points: [], index: [] };
	for (const { points, index } of shapes) {
		const base = out.points.length / 3;
		out.points.push(...points);
		out.index.push(...index.map((i) => i + base));
	}
	return out;
}
const hollow = (low, high, wall = 3) => join(box(low, high), box(low.map((v) => v + wall), high.map((v) => v - wall), { inward: true }));
/** A pipe along x with an open bore, as `revolve` makes it: outside, inside, and two rings. */
function pipe(x0, x1, [y, z], outer, inner, n = 32) {
	const points = [], index = [];
	const at = (x, r, k) => points.push(x, y + r * Math.cos((2 * Math.PI * k) / n), z + r * Math.sin((2 * Math.PI * k) / n));
	for (const [x, r] of [[x0, outer], [x1, outer], [x1, inner], [x0, inner]]) for (let k = 0; k < n; k++) at(x, r, k);
	for (let ring = 0; ring < 4; ring++) for (let k = 0; k < n; k++) {
		const [a, b, c, d] = [ring * n + k, ring * n + ((k + 1) % n), ((ring + 1) % 4) * n + ((k + 1) % n), ((ring + 1) % 4) * n + k];
		index.push(a, c, b, a, d, c);
	}
	return { points, index };
}
const grid = (shapes, h = 2, options) => {
	const g = new Grid([-30, -30, -30], [180, 130, 130], h);
	for (const [name, { points, index }] of Object.entries(shapes)) g.add(name, points, index, options);
	return g;
};
const seen = (g, room = 12) => { const far = g.clearance(room); return { far, open: g.air(far) }; };

test('a sealed box holds what its inside measures', () => {
	const g = grid({ box: hollow([0, 0, 0], [100, 100, 100]) });
	const { far, open } = seen(g);
	const seed = g.free([50, 50, 50]);
	assert.equal(g.escape(seed, far, open), null);
	const rooms = new Uint8Array(g.size);
	const liters = g.liters(g.flood([seed], rooms, 2), rooms, 2);
	assert.ok(Math.abs(liters / 0.094 ** 3 / 1000 - 1) < 0.03, `${liters} l`);
});

test('a solid box has no inside, and one drawn as a skin does', () => {
	const drawn = { box: box([0, 0, 0], [100, 100, 100]) };
	assert.equal(grid(drawn).free([50, 50, 50]), -1);
	assert.notEqual(grid(drawn, 2, { skin: true }).free([50, 50, 50]), -1);
});

test('a hole is found where it is, as wide as it is, and a stopper closes it', () => {
	// A wall with a round hole of 12 mm: the box has no side at x = 100, and a plate with a pipe through it stands there.
	const plate = pipe(97, 100, [50, 50], 80, 6);
	const g = grid({ box: join(box([0, 0, 0], [100, 100, 100], { without: true }), box([3, 3, 3], [100, 97, 97], { inward: true, without: true })), plate }, 2, { skin: true });
	const { far, open } = seen(g);
	const seed = g.free([30, 50, 50]);
	const hole = g.escape(seed, far, open);
	assert.ok(Math.hypot(hole.at[0] - 98.5, hole.at[1] - 50, hole.at[2] - 50) < 6, `at ${hole.at}`);
	assert.ok(Math.abs(hole.wide - 12) <= 3, `${hole.wide} wide`);
	assert.deepEqual(g.around(hole.at, 10), ['plate']);
	for (const i of g.ball(hole.at, hole.wide / 2 + 3)) if (!g.kind[i]) (g.kind[i] = 3), (far[i] = 0);
	assert.equal(g.escape(seed, far, open), null);
});

test('two rooms with a pipe are one, and with a solid pipe the pipe is what blocks', () => {
	// Each room's wall has a hole of its own only when the pipe is hollow, so the walls are left out here: skins with one side open meet a plate.
	const rooms = (tube) => ({ left: join(box([0, 20, 20], [40, 80, 80], { without: true })), plateLeft: pipe(39, 41, [50, 50], 60, 9.5), tube, plateRight: pipe(99, 101, [50, 50], 60, 9.5), right: mirrored(box([0, 20, 20], [40, 80, 80], { without: true }), 140) });
	const run = (tube) => {
		const g = new Grid([-30, -30, -30], [180, 130, 130], 2);
		for (const [name, { points, index }] of Object.entries(rooms(tube))) g.add(name, points, index, { skin: !/tube|plate/.test(name) });
		const { far, open } = seen(g);
		const [a, b] = [g.free([20, 50, 50]), g.free([120, 50, 50])];
		assert.equal(g.escape(a, far, open), null);
		const marks = new Uint8Array(g.size);
		g.flood([a], marks, 2);
		if (marks[b] !== 2) g.flood([b], marks, 3);
		return { g, a, b, marks };
	};
	const { marks, b } = run(pipe(38, 102, [50, 50], 11, 7));
	assert.equal(marks[b], 2);
	const shut = run(box([38, 39, 39], [102, 61, 61]));
	assert.equal(shut.marks[shut.b], 3);
	const [only] = shut.g.between(shut.a, shut.b, shut.marks);
	assert.equal(only.part, 'tube');
	assert.ok(Math.abs(only.mm - 64) <= 6, `${only.mm} mm`);
});

test('a level stands where it should, tilted too, and a bowl keeps what cannot run out', () => {
	const g = grid({ box: hollow([0, 0, 0], [100, 100, 100]) });
	const rooms = new Uint8Array(g.size);
	const cubes = g.flood([g.free([50, 50, 50])], rooms, 2);
	const { surface, wet } = g.level(cubes, 0.25, [0, -1, 0]);
	assert.ok(Math.abs(surface - (3 + 94 / 4)) < 3, `${surface}`);
	assert.ok(Math.abs(wet.length / cubes.length - 0.25) < 0.03);
	// Drained through a gate halfway up, the lower half stays. Filled from there, air stays in the upper half.
	const gate = g.free([4, 50, 50]);
	assert.ok(Math.abs(g.trapped(cubes, gate, [0, -1, 0]).length / cubes.length - 0.5) < 0.05);
	assert.ok(Math.abs(g.trapped(cubes, gate, [0, -1, 0], true).length / cubes.length - 0.5) < 0.05);
	// Tilted by 45 degrees, a quarter fills a wedge in the corner.
	const tilted = g.level(cubes, 0.125, [-Math.SQRT1_2, -Math.SQRT1_2, 0]);
	assert.ok(tilted.wet.every((i) => { const [x, y] = g.middle(i); return x + y < 60; }));
	assert.ok(skin(g, wet).index.length > 100);
});

function mirrored({ points, index }, x) {
	return { points: points.map((v, k) => (k % 3 ? v : x - v)), index: index.flatMap((_, k) => (k % 3 ? [] : [index[k], index[k + 2], index[k + 1]])) };
}

test('a place right on an edge is never outside of both triangles there', () => {
	for (let k = 1; k < 20000; k++) {
		const [au, av, bu, bv, t] = [1, 2, 3, 4, 5].map((n) => (Math.sin(k * n * 12.9898) * 43758.5453) % 100);
		const [p, q] = [au + (bu - au) * (t / 100), av + (bv - av) * (t / 100)];
		assert.ok(side(au, av, bu, bv, p, q) === -side(bu, bv, au, av, p, q));
	}
});
