/** Masses for physics, on shapes whose inertia is known. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { seen, together } from './masses.mjs';

const near = (is, should, by = 1e-6) => assert.ok(Math.abs(is - should) < by, `${is}, not ${should}`);
// A rod of 12 kg, 1 m long, along x, with its middle at x = 1500 mm.
const rod = { kg: 12, at: [1500, 0, 0], spread: [1e6, 0, 0, 0, 0, 0] };
const at = (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1];

test('center and inertia are in the axes of the node, in meters', () => {
	const flat = seen(rod, at(1000, 0, 0));
	assert.deepEqual(flat.center, [0.5, 0, 0]);
	assert.deepEqual(flat.inertia.slice(0, 3), [0, 1, 1]);
	// The node's own x points up the car's y, so the rod lies along its −y.
	const turned = seen(rod, [0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, 1000, 0, 0, 1]);
	assert.deepEqual(turned.center.map((v) => v || 0), [0, -0.5, 0]);
	assert.deepEqual(turned.inertia.slice(0, 3), [1, 0, 1]);
});
test("a node's size doesn't change its lengths, and a mirrored node sees the mirrored part as the left one", () => {
	near(seen(rod, [2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 1000, 0, 0, 1]).center[0], 0.5);
	const right = seen({ ...rod, at: [-1500, 0, 0] }, [-1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -1000, 0, 0, 1]);
	assert.deepEqual(right, seen(rod, at(1000, 0, 0)));
});
test('two halves of a rod turn like the whole', () => {
	const half = (x) => ({ kg: 6, at: [x, 0, 0], spread: [(6 * 500 ** 2) / 12, 0, 0, 0, 0, 0] });
	const whole = together([half(1250), half(1750)]);
	near(whole.kg, 12);
	near(whole.at[0], 1500);
	near(whole.spread[0], 1e6, 1e-3);
});
