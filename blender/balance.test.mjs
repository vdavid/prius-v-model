/** Balance, tried on levers and springs whose answers are known. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { lid, stiffness } from './balance.mjs';

const near = (is, should, by) => assert.ok(Math.abs(is - should) < by, `${is}, not ${should}`);

test('a spring twice as thick is sixteen times as stiff, about', () => {
	near(stiffness({ d: 10, outer: 110, turns: 5 }), 19.6, 0.1);
	near(stiffness({ d: 20, outer: 120, turns: 5 }) / stiffness({ d: 10, outer: 110, turns: 5 }), 16, 0.01);
});
test('a lid that hangs straight down needs nothing, and most when it lies level', () => {
	// 10 kg, 1 m below its hinge.
	const one = { hinge: [1000, 0], middle: [0, 0], kg: 10 };
	near(lid(one, 0).needs, 0, 1e-6);
	near(lid(one, 90).needs, 98.1, 0.1);
	assert.ok(lid(one, 90).at[1] < -999, 'it opens to the rear');
});
test('a strut below a level lid holds it by its force times its lever', () => {
	// The lid points to the rear, level. The strut stands upright under it, 0.5 m from the hinge.
	const one = { hinge: [1000, 0], middle: [1000, -1000], kg: 10, on: [1000, -500], body: [500, -500], struts: 1, force: 200, long: 500, stroke: 200 };
	near(lid(one, 0).gives, 100, 1e-6);
	near(lid(one, 0).needs, 98.1, 0.1);
	near(lid({ ...one, long: 600 }, 0).gives, 115, 1e-6);
});
test('a hood works the same, the other way around', () => {
	const one = { hinge: [1000, 0], middle: [1000, 500], kg: 10, on: [1000, 500], body: [500, 500], struts: 1, force: 200, long: 500, stroke: 200, up: -1 };
	near(lid(one, 0).needs, 49.05, 0.1);
	near(lid(one, 0).gives, 100, 1e-6);
	assert.ok(lid(one, 40).at[0] > 1000);
});
