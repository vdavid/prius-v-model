import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { buckles, ROWS, seats } from '../../blender/seats.test.mjs';

const it = await seats(join(import.meta.dirname, 'middle-row.glb'), ['rear-seats', 'seat-belts']);
const near = (value, wanted, within, what) => assert.ok(Math.abs(value - wanted) <= within, `${what}: ${value.toFixed(1)}, not ${wanted}`);
const { tilt, fold, slide, slide_middle: between, top } = ROWS.middle;

test('nodes and joints agree with the parts list', () => it.agrees());

test('it slides 180 mm outside and 165 in the middle, as Toyota says', () => assert.deepEqual([slide[1] - slide[0], between[1] - between[0]], [180, 165]));

test('all three backs fold to one flat floor', () => {
	it.pose({ 'middle-seat-left-tilt': tilt, 'middle-seat-left-fold': fold, 'middle-seat-right-tilt': tilt, 'middle-seat-right-fold': fold, 'middle-seat-center-fold': tilt + fold });
	for (const seat of ['left', 'right', 'center']) near(it.box(`middle-seat-${seat}-back-board`).max[1], top + 5, 4, seat);
	it.pose({});
});

test('the load space behind them is 985 mm long with the seats all the way back, as Toyota says', () => {
	// The back's rear at the height of the floor. It's straight there.
	const back = (up) => ROWS.middle.hinge[1] - up;
	const [sin, cos] = [Math.sin((ROWS.middle.lean * Math.PI) / 180), Math.cos((ROWS.middle.lean * Math.PI) / 180)];
	const behind = top - (ROWS.middle.hinge[0] + ROWS.middle.fold_at * cos);
	const at = back(behind / cos + ((ROWS.floor.top - ROWS.middle.hinge[0]) * sin) / cos);
	near(at + slide[0] - ROWS.floor.tail, 985, 15, 'length');
});

test('each belt reaches its buckle', () => buckles(it, import.meta.dirname, [['middle-belt-left', 'middle-buckle-left'], ['middle-belt-right', 'middle-buckle-right'], ['middle-belt-center', 'middle-buckle-center']]));
