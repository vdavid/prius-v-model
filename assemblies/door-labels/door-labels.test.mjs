import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const { bounds } = await open(join(import.meta.dirname, 'door-labels.glb'));
const box = (name) => { const { min, max } = bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };
const [plate, tire] = ['maker-plate', 'tire-pressure-label'].map(box);

test('the plate is above the tire label, a finger apart, as in the photo', () => {
	const gap = plate.min[1] - tire.max[1];
	assert.ok(gap > 8 && gap < 26, `${gap} mm`);
});

test("both are on the car's left, one above the other, and face the front", () => {
	for (const one of [plate, tire]) assert.ok(one.min[0] > 700 && one.max[0] - one.min[0] > 2 * (one.max[2] - one.min[2]) * 0.5);
	assert.ok(Math.abs(plate.max[0] - tire.max[0]) < 20);
});
