import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'climate-bay.glb'));
const size = (name) => { const { min, max } = it.box(name); return max.map((v, k) => v - min[k]); };

test('nodes and joints agree with the parts list', () => it.agrees(listed('climate', ['climate-lines'])));

test('the compressor has its published length and height', () => {
	const [long, high] = size('compressor');
	assert.ok(Math.abs(long - 222.4) < 8, `${long.toFixed(0)} long`);
	// The low voltage socket and the eyes below stick out of what Denso measures.
	assert.ok(high > 128 && high < 160, `${high.toFixed(0)} high`);
});

test('the condenser is in front of the radiators, with its receiver on the car’s left', () => {
	const { min, max } = it.box('condenser');
	assert.ok(max[0] - min[0] > 700 && max[0] > -min[0], 'the receiver is on the left');
	assert.ok(it.box('condenser-dryer').min[0] > 370);
});

test('both service ports stand upright beside the coolant tank', () => {
	for (const name of ['service-cap-low', 'service-cap-high']) assert.ok(it.at(name)[0] < -470, name);
});
