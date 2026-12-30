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
	// 71 high, by its maker: along its own axis, which leans. In the box, that's the height times the lean and the width times the rest.
	const lean = Math.atan2(0.42, 0.9);
	for (const [k, share, rest] of [[0, Math.cos(lean), Math.sin(lean)], [1, Math.sin(lean), Math.cos(lean)]]) {
		const wide = max[k] - min[k];
		assert.ok(Math.abs(wide - (71 * share + 65.5 * rest)) < 8, `${wide.toFixed(1)} along ${'xy'[k]}`);
	}
});

test('the dipstick ends in the pan’s oil, and its handle is above the head’s joint, where a hand gets to it', () => {
	const [stick, below] = [it.box('look-oil-dipstick'), pan.box('oil-pan')];
	// Its end is the lowest place. Deeper than the pan's rim, and not through its bottom.
	assert.ok(stick.min[1] < below.max[1] && stick.min[1] > below.min[1], `${stick.min[1]} isn't between ${below.min[1]} and ${below.max[1]}`);
	assert.ok(stick.max[1] > 700, `${stick.max[1]}`);
});
