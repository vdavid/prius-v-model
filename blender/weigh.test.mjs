/** The scale, tried on shapes whose weight is known. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { balance, believed, compared, hollow } from './weigh-report.mjs';
import { backed, bodies, weigh } from './weigh.mjs';

const DATA = { materials: { steel: { density: 7.85, wall: 1, most: 8 }, paper: { density: 1, wall: 0.1 } }, published: [], car: { fluids: [] } };
/** A box's skin. `inward`: seen from within. `without`: leaves out these of its six sides. */
function box([x0, y0, z0], [x1, y1, z1], { inward = false, without = [] } = {}, material = 'steel') {
	const points = [0, 1, 2, 3, 4, 5, 6, 7].flatMap((k) => [k & 1 ? x1 : x0, k & 2 ? y1 : y0, k & 4 ? z1 : z0]);
	const quads = [[0, 4, 6, 2], [1, 3, 7, 5], [0, 1, 5, 4], [2, 6, 7, 3], [0, 2, 3, 1], [4, 5, 7, 6]].filter((_, k) => !without.includes(k));
	return { points, faces: quads.flatMap(([a, b, c, d]) => (inward ? [a, c, b, a, d, c] : [a, b, c, a, c, d])), materials: [{ name: material, from: 0 }] };
}
function join(...shapes) {
	const out = { points: [], faces: [], materials: [] };
	for (const { points, faces, materials } of shapes) {
		const base = out.points.length / 3;
		out.materials.push(...materials.map(({ name, from }) => ({ name, from: from + out.faces.length })));
		out.points.push(...points);
		out.faces.push(...faces.map((i) => i + base));
	}
	return out;
}
const near = (is, should, by = 1e-6) => assert.ok(Math.abs(is - should) < by, `${is}, not ${should}`);

test('a solid block weighs its volume, and its middle is in the middle', () => {
	const one = weigh(box([1000, 0, 0], [1100, 100, 100]), {}, DATA);
	near(one.kg, 7.85);
	one.at.forEach((v, k) => near(v, [1050, 50, 50][k], 1e-3));
	near(one.wall, 100 / 3);
});
test('a hollow block weighs its walls', () => near(weigh(join(box([0, 0, 0], [100, 100, 100]), box([2, 2, 2], [98, 98, 98], { inward: true })), {}, DATA).kg, ((1e6 - 96 ** 3) * 7.85) / 1e6));
test('an open sheet weighs its area times the wall of its material', () => {
	const one = weigh(box([0, 0, 0], [100, 100, 100], { without: [1, 2, 3, 4, 5] }), {}, DATA);
	near(one.kg, 0.0785);
	near(one.sheet, 0.0785);
});
test('a tube without ends is a sheet, a rod without one end is a rod', () => {
	assert.equal(bodies(box([0, 0, 0], [100, 10, 10], { without: [0, 1] }))[0].closed, false);
	const rod = bodies(box([0, 0, 0], [100, 10, 10], { without: [1] }))[0];
	assert.equal(rod.closed, true);
	near(rod.volume, 10000, 1e-3);
});
test("a label on a block doesn't change what the block is made of", () => near(weigh(join(box([0, 0, 0], [100, 100, 100], { without: [1] }), box([0, 0, 0], [100, 100, 100], { without: [0, 2, 3, 4, 5] }, 'paper')), {}, DATA).kg, 7.85));
test('a block that should be a shell is found, and a shell is left alone', () => {
	const block = weigh(box([0, 0, 0], [100, 100, 100]), {}, DATA);
	near(hollow(block, DATA), (60000 * 7.85) / 1e6);
	const shell = weigh(join(box([0, 0, 0], [100, 100, 100]), box([2, 2, 2], [98, 98, 98], { inward: true })), {}, DATA);
	near(hollow(shell, DATA), shell.kg, 0.3);
});
test('published weights are per piece, and set the best guess', () => {
	const piece = (name, x) => ({ name, assembly: 'a', bolt: false, ...weigh(box([x, 0, 0], [x + 20, 20, 20]), {}, DATA) });
	const all = [piece('disc', 0), piece('disc@right', 100), piece('other', 50)];
	const data = { ...DATA, published: [{ part: ['disc'], kg: [0.1, 0.12] }] };
	const [one] = compared(all, data, new Map([['disc', { nodes: ['disc'], quantity: { value: 2 } }]]));
	near(one.is, 0.0628);
	near(one.off, 0.0628 - 0.1);
	assert.equal(one.found.length, 2);
	near(balance(believed(all, { ...data, published: [{ pieces: ['disc'], count: 2, kg: 0.5 }] })).at[0], 60, 1e-3);
});
test('a sheet with two skins and open edges weighs its drawn thickness, once', () => {
	const sheet = join(box([0, 0, 0], [300, 300, 2], { without: [0, 1, 2, 3] }));
	const [front, back] = bodies(sheet);
	assert.equal(front.closed || back.closed, false);
	// One body only when an edge joins them.
	const folded = box([0, 0, 0], [300, 300, 2], { without: [1, 2, 3] });
	const { share, wall } = backed(folded, bodies(folded)[0]);
	assert.ok(share > 0.95);
	near(wall, 2, 1e-6);
	near(weigh(folded, {}, DATA).kg, 0.3 * 0.3 * 2 * 7.85, 0.05);
	assert.equal(backed(box([0, 0, 0], [300, 300, 200], { without: [1, 2, 3] }), bodies(box([0, 0, 0], [300, 300, 200], { without: [1, 2, 3] }))[0]).share, 0);
});
test('a block turns as hard as its formula says, wherever it stands, and a hollow one is harder to turn for its weight', () => {
	const { kg, spread } = weigh(box([1000, 0, 0], [1100, 200, 300]), {}, DATA);
	[100, 200, 300].forEach((side, k) => near(spread[k], (kg * side ** 2) / 12, 1e-3 * spread[k]));
	spread.slice(3).forEach((v) => near(v, 0, 1));
	const full = weigh(box([0, 0, 0], [100, 100, 100]), {}, DATA), shell = weigh(join(box([0, 0, 0], [100, 100, 100]), box([2, 2, 2], [98, 98, 98], { inward: true })), {}, DATA);
	near(shell.spread[0], ((1e6 * 100 ** 2 - 96 ** 5) / 12) * 7.85e-6, 1);
	assert.ok(shell.spread[0] / shell.kg > 1.5 * (full.spread[0] / full.kg));
});
test('two halves turn as hard as the whole, and a thin sheet like a plate', () => {
	const whole = weigh(box([0, 0, 0], [200, 100, 100]), {}, DATA), halves = weigh(join(box([0, 0, 0], [99, 100, 100]), box([99.05, 0, 0], [200, 100, 100])), {}, DATA);
	whole.spread.forEach((v, k) => near(halves.spread[k], v, whole.spread[0] * 1e-2));
	const plate = weigh(box([0, 0, 0], [100, 100, 100], { without: [1, 2, 3, 4, 5] }), {}, DATA);
	near(plate.spread[1], (plate.kg * 100 ** 2) / 12, 1e-6 * 1e3);
	near(plate.spread[0], 0);
});
test("a pane whose two faces aren't joined weighs its thickness once, and a panel far behind another keeps its own wall", () => {
	const faces = (gap) => join(box([0, 0, 0], [300, 300, gap], { without: [0, 1, 2, 3, 4] }), box([0, 0, 0], [300, 300, gap], { without: [0, 1, 2, 3, 5] }));
	near(weigh(faces(1.4), {}, DATA).kg, 0.3 * 0.3 * 1.4 * 7.85, 1e-3);
	near(weigh(faces(5), {}, DATA).kg, 2 * 0.3 * 0.3 * 7.85, 1e-3);
});
test('a rule about one material leaves the others alone', () => {
	const both = join(box([0, 0, 0], [100, 100, 100]), box([200, 0, 0], [300, 100, 100], {}, 'paper'));
	near(weigh(both, { by: { steel: { density: 5 } } }, DATA).kg, 5 + 1);
	near(weigh(both, { by: { paper: { density: 2 } } }, DATA).kg, 7.85 + 2);
});
