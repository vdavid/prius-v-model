import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';
import { follow } from '../../blender/couplings.mjs';

const it = await bay(join(import.meta.dirname, 'climate-cabin.glb'));
const PARTS = listed('climate', ['cabin-air']).filter(({ id }) => !/duct|nozzle|register|room-|outside-/.test(id));
const size = (name) => { const { min, max } = it.box(name); return max.map((v, k) => v - min[k]); };

test('nodes and joints agree with the parts list', () => it.agrees(PARTS));

test('the cabin filter has its published size, and lies in the case, behind its lid', () => {
	const [wide, high, long] = size('cabin-filter');
	for (const [is, wants] of [[wide, 215], [high, 29], [long, 194]]) assert.ok(Math.abs(is - wants) < 1, `${is.toFixed(1)} for ${wants}`);
	assert.ok(it.box('cabin-filter-lid').min[2] < it.box('cabin-filter').min[2], 'the lid is on the cabin’s side');
});

test('the servo motors move all flaps: warm, feet, windshield, and recirculated air', () => {
	const at = follow({ 'temperature-servo-gear-turn': 22.5, 'mode-servo-gear-turn': 78, 'intake-servo-lever-turn': 126.8 });
	assert.ok(Math.abs(at['temperature-flap-turn'] - 90) < 0.1);
	assert.ok(Math.abs(at['face-flap-turn'] - 90) < 0.5 && at['foot-flap-turn'] > 79, 'feet: the vents are closed');
	assert.ok(Math.abs(at['intake-flap-turn'] - 100) < 1);
	assert.ok(follow({ 'mode-servo-gear-turn': 156 })['windshield-flap-turn'] > 79);
});
