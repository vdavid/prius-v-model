import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const { bounds } = await open(join(import.meta.dirname, 'lamps.glb'));
const box = (name) => { const { min, max } = bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };
const middle = ({ min, max }) => min.map((v, k) => (v + max[k]) / 2);

/** A bulb, the field that it lights, and the lamp's back that it stands in. */
for (const [bulb, field, side] of [['tail-bulb-turn-left', 'tail-lamp-clear-cover-left', 'left'], ['tail-bulb-turn-right', 'tail-lamp-clear-cover-right', 'right'], ['tail-bulb-fog', 'rear-fog-lamp', 'left'], ['tail-bulb-reverse', 'reversing-lamp', 'right']])
	test(`${bulb} stands inside of the lamp, right before its own field`, () => {
		const [b, f, back] = [box(bulb), box(field), box(`tail-lamp-housing-${side}`)];
		const [x, y] = middle(b);
		assert.ok(x > f.min[0] && x < f.max[0] && y > f.min[1] && y < f.max[1], `${x}, ${y} isn't behind ${field}`);
		assert.ok(b.min[2] > f.min[2] && b.max[2] < back.max[2]);
	});

test('fog lamp on the left, reversing lamp on the right', () => {
	assert.ok(box('tail-bulb-fog').min[0] > 0 && box('rear-fog-lamp').min[0] > 0);
	assert.ok(box('tail-bulb-reverse').max[0] < 0 && box('reversing-lamp').max[0] < 0);
});

for (const side of ['left', 'right'])
	test(`the ${side} turn signal's bulb looks into its mirror, and its socket is outside of the housing`, () => {
		const [b, mirror, housing, cord] = ['turn-signal-bulb', 'front-turn-signal', 'headlamp-housing', 'headlamp-cord'].map((name) => box(`${name}-${side}`));
		const [x, y] = middle(b);
		assert.ok(x > mirror.min[0] && x < mirror.max[0] && y > mirror.min[1] && y < mirror.max[1]);
		assert.ok(b.max[2] < mirror.max[2] && b.max[2] < housing.max[2] && cord.min[2] < b.min[2]);
	});

test('the leveling rod’s ball is in the carrier’s lower arm', () => {
	const [rod, arm] = [box('look-headlamp-level-rod-left'), box('headlamp-carrier-left')];
	assert.ok(rod.max[2] > arm.min[2] && rod.max[0] > arm.min[0] && rod.min[1] > arm.min[1] - 2);
});
