import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { follow } from '../../blender/couplings.mjs';
import { buckles, ROWS, seats } from '../../blender/seats.test.mjs';

const it = await seats(join(import.meta.dirname, 'front-seats.glb'), ['front-seats', 'seat-belts']);

test('nodes and joints agree with the parts list', () => it.agrees());

test('both seats are the same one, mirrored', () => {
	for (const what of ['cushion', 'back']) {
		const [a, b] = ['left', 'right'].map((side) => it.bounds(`look-front-seat-${side}-${what}`));
		for (const k of [1, 2]) assert.ok(Math.abs(a.min[k] - b.min[k]) < 0.001 && Math.abs(a.max[k] - b.max[k]) < 0.001);
		assert.ok(Math.abs(a.max[0] + b.min[0]) < 0.001, what);
	}
});

test('it slides 260 mm and rises 60, as Toyota says', () => {
	const { slide, arm, arm_from: from, arm_turn: turn } = ROWS.front;
	assert.equal(slide[1] - slide[0], 260);
	const up = arm * (Math.sin(((from + turn) * Math.PI) / 180) - Math.sin((from * Math.PI) / 180));
	assert.ok(Math.abs(up - 60) < 0.5, `${up}`);
	const pose = follow({ 'front-seat-left-height': turn });
	const joints = pose instanceof Map ? Object.fromEntries(pose) : pose;
	assert.equal(joints['front-seat-left-cushion-level'], -turn);
});

test('each belt reaches its buckle', () => buckles(it, import.meta.dirname, [['front-belt-left', 'front-buckle-left'], ['front-belt-right', 'front-buckle-right']]));
