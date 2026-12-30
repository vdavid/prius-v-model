import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { follow } from '../../blender/couplings.mjs';
import { buckles, ROWS, seats } from '../../blender/seats.test.mjs';
import { solve } from './linkage.mjs';

const it = await seats(join(import.meta.dirname, 'rear-row.glb'), ['rear-seats', 'seat-belts']);
const near = (value, wanted, within, what) => assert.ok(Math.abs(value - wanted) <= within, `${what}: ${value.toFixed(1)}, not ${wanted}`);
const { hinge, lean, fold, recline, knee, ear, top } = ROWS.third;
const both = (by) => ({ 'third-seat-left-fold': by, 'third-seat-right-fold': by });

test('nodes and joints agree with the parts list', () => it.agrees());

test('the load space behind it is 375 mm long, as Toyota says', () => {
	const [sin, cos] = [Math.sin((lean * Math.PI) / 180), Math.cos((lean * Math.PI) / 180)];
	const rear = hinge[1] - (top - hinge[0]) / cos - ((ROWS.floor.top - hinge[0]) * sin) / cos;
	near(rear - ROWS.floor.tail, 375, 5, 'length');
});

test('folded, the backs lie level with the load floor, and all the rest is below', () => {
	it.pose(both(fold));
	for (const side of ['left', 'right']) {
		// The strap stands out by some mm.
		near(it.box(`look-third-seat-${side}-back`).max[1], top + 6, 6, side);
		assert.ok(it.box(`look-third-seat-${side}-cushion`).max[1] < 620, side);
	}
	it.pose({});
});

test("the cushion's knee stays on its arm, whichever way it's reached", () => {
	for (let by = -recline; by <= fold; by += 7) {
		const joints = follow(both(by));
		const wanted = solve(by);
		// Along the back and the cushion, as an app plays it.
		const turned = ([y, z], angle) => [y * Math.cos((angle * Math.PI) / 180) - z * Math.sin((angle * Math.PI) / 180), y * Math.sin((angle * Math.PI) / 180) + z * Math.cos((angle * Math.PI) / 180)];
		const at = turned([ear[0] - hinge[0], ear[1] - hinge[1]], by);
		const out = turned([knee[0] - ear[0], knee[1] - ear[1]], by + joints['third-seat-left-cushion-sink']);
		near(hinge[0] + at[0] + out[0], wanted.knee[0], 0.5, `height at ${by}`);
		near(hinge[1] + at[1] + out[1], wanted.knee[1], 0.5, `front at ${by}`);
		near(joints['third-seat-right-arm-turn'], wanted.arm, 0.5, `arm at ${by}`);
	}
});

test('each belt reaches its buckle', () => buckles(it, import.meta.dirname, [['third-belt-left', 'third-buckle-left'], ['third-belt-right', 'third-buckle-right']]));
