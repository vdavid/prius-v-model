import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ahead, slack } from './small-tests.mjs';
import { Grid } from './voxels.mjs';

const slab = ([x0, y0, z0], [x1, y1, z1]) => ({ points: [0, 1, 2, 3, 4, 5, 6, 7].flatMap((k) => [k & 1 ? x1 : x0, k & 2 ? y1 : y0, k & 4 ? z1 : z0]), index: [[0, 4, 6, 2], [1, 3, 7, 5], [0, 1, 5, 4], [2, 6, 7, 3], [0, 2, 3, 1], [4, 5, 7, 6]].flatMap(([a, b, c, d]) => [a, b, c, a, c, d]) });
test('a plate in front of half a radiator covers half', () => {
	const grid = new Grid([-10, -10, -10], [110, 110, 110], 2);
	for (const [name, a, b] of [['radiator', [0, 0, 0], [100, 100, 10]], ['plate', [0, 0, 50], [50, 100, 54]], ['net', [50, 0, 70], [100, 100, 74]]]) { const { points, index } = slab(a, b); grid.add(name, points, index); }
	const { rows, free, by } = ahead(grid, 'radiator', ['net']);
	assert.ok(Math.abs(free / rows - 0.5) < 0.03);
	assert.deepEqual([...by.keys()], ['plate']);
});
test("a chain's slack is what its links are longer than its way", () => assert.equal(slack([[0, 0, 0], [100, 0, 0], [100, 100, 0], [0, 100, 0]], 10, 41).off, 10));
