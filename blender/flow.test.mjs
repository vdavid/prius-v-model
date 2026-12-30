/** Water on made-up shapes whose answers are known. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { falls, pools, rims, run, trace } from './flow.mjs';
import { Grid } from './voxels.mjs';

/** A plate, drawn as a closed box. */
function slab([x0, y0, z0], [x1, y1, z1]) {
	const points = [0, 1, 2, 3, 4, 5, 6, 7].flatMap((k) => [k & 1 ? x1 : x0, k & 2 ? y1 : y0, k & 4 ? z1 : z0]);
	return { points, index: [[0, 4, 6, 2], [1, 3, 7, 5], [0, 1, 5, 4], [2, 6, 7, 3], [0, 2, 3, 1], [4, 5, 7, 6]].flatMap(([a, b, c, d]) => [a, b, c, a, c, d]) };
}
/** A tray of 100 × 100 mm outside with walls of 4 mm, 40 high. `hole`: its floor ends 10 mm before one wall. */
const tray = (y = 50, hole = 0) => [slab([0, y, 0], [100 - hole, y + 4, 100]), slab([0, y, 0], [4, y + 40, 100]), slab([96, y, 0], [100, y + 40, 100]), slab([0, y, 0], [100, y + 40, 4]), slab([0, y, 96], [100, y + 40, 100])];
const grid = (shapes, h = 2) => { const g = new Grid([-30, 0, -30], [130, 150, 130], h); shapes.forEach(({ points, index }, k) => g.add(`s${k}`, points, index)); return g; };
const pour = (g, at) => { const rim = rims(g), flow = run(g, rim, [g.free(at)]); return { rim, flow, pools: pools(g, rim, flow) }; };

test('a tray fills to its rim, and then spills', () => {
	const g = grid(tray());
	const { flow, pools: [one, ...more] } = pour(g, [50, 140, 50]);
	assert.equal(more.length, 0);
	assert.ok(Math.abs(one.liters / (0.92 * 0.92 * 0.36) - 1) < 0.1, `${one.liters} l`);
	assert.ok(Math.abs(one.deep - 36) <= 2, `${one.deep} mm`);
	assert.ok(falls(g, flow, 10).length);
});
test('a hole in its lowest place empties it', () => {
	const g = grid(tray(50, 10));
	const { flow, pools: none } = pour(g, [50, 140, 50]);
	assert.equal(none.length, 0);
	const [out] = falls(g, flow, 10);
	assert.ok(out.at[0] > 86 && out.at[0] < 98, `${out.at}`);
});
test("water doesn't climb, and stays off what's beside its way", () => {
	const g = grid([slab([0, 50, 0], [100, 54, 100]), slab([0, 90, 0], [30, 94, 100])]);
	const { flow } = pour(g, [70, 140, 50]);
	assert.equal(flow.from[g.free([15, 100, 50])], -1);
	assert.ok(flow.from[g.free([15, 56, 50])] >= 0);
});
test('a slit in a wall is found, with its place and width', () => {
	// A floor that slopes nowhere, a wall on it, and a slit of 6 mm under the wall.
	const g = grid([slab([0, 50, 0], [100, 54, 100]), slab([50, 60, -40], [54, 160, 140])]);
	const rim = rims(g), flow = run(g, rim, [g.free([20, 140, 50])]);
	const end = g.free([80, 56, 50]);
	assert.ok(flow.from[end] >= 0);
	const { at, wide } = trace(g, flow, end);
	assert.ok(at[0] > 48 && at[0] < 56 && at[1] > 54 && at[1] < 60, `${at}`);
	assert.ok(wide >= 4 && wide <= 8, `${wide}`);
});
test('two hollows, one in the other, stand at the outer rim', () => {
	const g = grid([...tray(), slab([40, 54, 0], [44, 70, 100])]);
	assert.equal(pour(g, [20, 140, 50]).pools.length, 1);
});
