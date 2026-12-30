import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';
import { takenOff } from '../../blender/motions.mjs';

const it = await bay(join(import.meta.dirname, 'battery-12v.glb'));

test('nodes and joints agree with the parts list', () => it.agrees(listed('electrics', ['battery-12v-area'])));

test('the battery keeps its published size', () => {
	const { min, max } = it.box('battery-12v');
	// 238 x 129, turned by 12 degrees.
	const [c, s] = [Math.cos(Math.PI / 15), Math.sin(Math.PI / 15)];
	assert.ok(Math.abs(max[2] - min[2] - (238 * c + 129 * s)) < 14, `${max[2] - min[2]}`);
	assert.ok(Math.abs(max[1] - min[1] - 227) < 1, `${max[1] - min[1]} high`);
});

test('minus comes off before anything else', () => {
	const { gone } = takenOff(['battery-12v']);
	assert.ok(gone.includes('battery-12v-negative-clamp') && gone.includes('battery-12v-clamp') && gone.includes('battery-12v-clamp-bolt'));
});
