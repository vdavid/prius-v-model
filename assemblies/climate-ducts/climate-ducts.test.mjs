import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'climate-ducts.glb'));
/** The shared tests count in the engine bay's millimeters. These are the car's. */
const L = JSON.parse(readFileSync(join(import.meta.dirname, '../spark-plug-area/layout.json'), 'utf8'));
const box = (name) => { const { min, max } = it.box(name); const car = ([x, y, z]) => [x, y + L.lift, z - L.axle - (L.back ?? 0)]; return { min: car(min), max: car(max) }; };
const PARTS = listed('climate', ['cabin-air']).filter(({ id }) => /^(air-duct|rear-register|room-|outside-)/.test(id));

test('nodes and joints agree with the parts list', () => it.agrees(PARTS));

test('the ducts end behind the dashboard’s vents', () => {
	const { min, max } = box('air-duct-center-vents');
	assert.ok(min[2] < 740 && min[2] > 715, `the center ones end at ${min[2].toFixed(0)}`);
	assert.ok(max[0] > 95 && min[0] < -170);
	assert.ok(box('air-duct-side-left').min[2] < 748 && box('air-duct-side-right').min[2] < 748);
});

test('the rear registers lie under the front seats, above the floor', () => {
	for (const side of ['left', 'right']) assert.ok(box(`rear-register-${side}`).min[1] > 320);
});
