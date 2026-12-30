import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'oil.glb'));
const pan = await bay(join(import.meta.dirname, '../engine-core/engine-core.glb'));

test('nodes and joints agree with the parts list', () => it.agrees(listed('engine', ['oil-and-filter']).filter(({ id }) => id !== 'oil-pan')));

test('the filter hangs behind the pan and clears it, and the drain plug presses on it', () => {
	const [can, below] = [it.box('look-oil-filter'), pan.box('oil-pan')];
	assert.ok(can.max[2] < below.min[2], `${can.max[2]} is in front of ${below.min[2]}`);
	const drain = it.at('oil-drain-plug');
	assert.ok(drain[0] > below.min[0] && drain[0] < below.max[0] && drain[2] > below.min[2] && drain[2] < below.max[2]);
	assert.ok(Math.abs(drain[1] - below.min[1]) < 6);
});

test('the filter keeps its published size', () => {
	const { min, max } = it.box('look-oil-filter');
	assert.ok(Math.abs(max[2] - min[2] - 65.5) < 1);
});

test('the dipstick’s handle is where the scan has it', () => {
	const { min, max } = it.box('look-oil-dipstick');
	assert.ok(min[0] < -350 && max[1] > 730);
});
