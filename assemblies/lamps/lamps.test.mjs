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
