import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'inverter.glb'));
const PARTS = listed('drivetrain', ['inverter', 'inverter-cooling'], ['inverter-coolant-tank', 'inverter-coolant-cap', 'inverter-tank-bolt', 'inverter-tank-foot-bolt', 'inverter-hose-connector']);

test('nodes and joints agree with the parts list', () => it.agrees(PARTS));

test('its bolts are where a scan of a real bay has them', () => {
	// docs/measurements/engine-bay.md: under the heads there, which are 6 to 9 mm high.
	for (const [name, at] of [['inverter-lid-bolt-1', [193, 799, 361]], ['inverter-lid-bolt-3', [381, 799, 365]], ['inverter-lid-bolt-4', [492, 800, 364]], ['inverter-lid-bolt-8', [206, 775, 436]], ['inverter-lid-bolt-9', [238, 757, 495]]]) it.near(name, at, 11);
});

test('it is as big as the scanned one', () => {
	const { min, max } = it.box('inverter-housing', 'inverter-cooler', 'inverter-pan');
	const size = max.map((value, k) => value - min[k]);
	assert.ok(Math.abs(size[0] - 416) < 4, `${size[0]} wide`);
	assert.ok(Math.abs(size[1] - 249) < 12, `${size[1]} high`);
});

// Its label's middle, 904 above the ground in the car, less its own 20 mm and the bay's 25.
test('the tank’s cap is where two photos of this car have it', () => it.near('inverter-coolant-cap', [348, 859, 171], 5));
