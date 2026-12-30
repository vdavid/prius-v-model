import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'cooling.glb'));
const TANK = ['inverter-coolant-tank', 'inverter-coolant-cap', 'inverter-tank-bolt', 'inverter-tank-foot-bolt', 'inverter-hose-connector'];
const PARTS = [...listed('engine', ['engine-coolant-system']).filter(({ id }) => !/^(throttle-water-|radiator-(drain-ring|foam)$|coolant-tank-grommet)/.test(id)), ...listed('drivetrain', ['inverter-cooling']).filter(({ id }) => !TANK.includes(id))];

test('nodes and joints agree with the parts list', () => it.agrees(PARTS));

test('both radiators have their published cores, and the tanks beside them', () => {
	const big = it.box('radiator'), small = it.box('inverter-radiator');
	assert.ok(big.max[0] - big.min[0] > 680 && big.max[0] - big.min[0] < 740);
	assert.ok(big.max[1] - big.min[1] > 370 && big.max[1] - big.min[1] < 440 && small.max[1] - small.min[1] < 160);
	assert.ok(small.min[2] > big.max[2], `the small one is in front: its rear is at ${small.min[2].toFixed(0)}, and the big one's front at ${big.max[2].toFixed(0)}`);
});

test('the caps and tanks are where the scan and the photos have them', () => {
	it.near('coolant-tank-cap', [-583, 822, 156], 1);
	const { min, max } = it.box('coolant-in-tank');
	assert.ok(min[0] > -662 && max[0] < -540);
});

test('the fans turn in the openings of their frame, along the car', () => {
	const [one, two, frame] = [it.at('radiator-fan-1'), it.at('radiator-fan-2'), it.box('radiator-fan-shroud')];
	assert.ok(one[0] > 0 && two[0] < 0 && one[1] > two[1], 'the higher one is on the car’s left');
	for (const at of [one, two]) assert.ok(at[1] - 152 > frame.min[1] && at[1] + 152 < frame.max[1] + 1);
});
