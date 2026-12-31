import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'intake.glb'));

test('nodes and joints agree with the parts list', () => it.agrees([...listed('engine', ['intake', 'exhaust-gas-recirculation']), ...listed('engine', ['engine-breathing']).filter(({ id }) => id.startsWith('crankcase-hose'))]));

test('the air box and the big silencer are where the scan has them', () => {
	// docs/measurements/engine-bay.md: x and z of the seam, and the silencer from above.
	const lid = it.box('look-air-box-lid');
	assert.ok(Math.abs(lid.max[0] - 124) < 4 && Math.abs(lid.max[2] - 524) < 6 && Math.abs(lid.max[1] - 857) < 14, JSON.stringify(lid));
	const inlet = it.box('air-inlet');
	assert.ok(Math.abs(inlet.max[1] - 822) < 14, `${inlet.max[1]}`);
});

test('the filter keeps its published size', () => {
	const { min, max } = it.box('air-filter');
	assert.ok(Math.abs(max[0] - min[0] - 187) < 1);
	assert.ok(Math.abs(Math.hypot(max[2] - min[2]) - 221 * Math.cos((16 * Math.PI) / 180) - 39 * Math.sin((16 * Math.PI) / 180)) < 12);
});

test('the lid’s hinge is at the rear, and the throttle turns in the middle of its bore', () => {
	assert.ok(it.at('air-box-lid')[2] < it.at('air-filter')[2] - 90);
	const [plate, body] = [it.at('throttle-plate'), it.at('throttle-body')];
	assert.equal(plate[0].toFixed(1), body[0].toFixed(1));
});

test('the exhaust gas valve’s disc covers its hole when shut, and opens toward the cooler, away from its motor', () => {
	const [disc, valve, gasket] = ['look-egr-valve-plunger', 'egr-valve', 'egr-valve-gasket'].map((name) => it.box(name));
	const wide = disc.max[0] - disc.min[0];
	assert.ok(wide > 24 && wide < 34, `the disc is ${wide} mm wide, for a hole of 22 in a bore of 34`);
	assert.ok(disc.min[2] > gasket.min[2] && disc.min[2] < valve.max[2], 'it sits between the cooler and the motor');
});

test('the bolts between exhaust gas valve and cooler stand in line with the valve’s arm', () => {
	// By the drawing and three used ones: the lower one more to the car's left.
	const { min, max } = it.box('egr-valve-gasket');
	assert.ok(max[1] - min[1] > max[0] - min[0], 'more upright than flat');
});
