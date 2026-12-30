import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const file = join(import.meta.dirname, 'hardware.glb');
const { nodes, bounds } = await open(file);
const shapes = JSON.parse(readFileSync(join(import.meta.dirname, '../../factory/shapes.json'), 'utf8'));
const size = (shape, name) => shape.sizes[name]?.value;

test('each shape has one node, by its id, and nothing else is in the file', () => {
	assert.deepEqual([...nodes.keys()].filter((name) => name !== 'hardware').sort(), shapes.map(({ id }) => id).sort());
});

// Holds for a CAD file as well as for a generator, so that one can take the other's place.
test('each stands on its seat, on its axis, and is as long and wide as its sizes say', () => {
	const wrong = [];
	for (const shape of shapes) {
		const { min, max } = bounds(shape.id);
		const [low, high] = [min[1] * 1000, max[1] * 1000];
		const wide = Math.max(max[0] - min[0], max[2] - min[2]) * 1000;
		const say = (what, got, wanted, off = 0.35) => Math.abs(got - wanted) > off && wrong.push(`${shape.id}: ${what} ${got.toFixed(2)}, wanted ${wanted}`);
		const goesDown = { bolt: 'length', screw: 'length', stud: 'length', pin: 'length', 'cotter-pin': 'length', 'push-clip': 'stem_length', 'tree-clip': 'stem_length', 'panel-clip': 'stem_length', 'screw-grommet': 'stem_length' }[shape.kind];
		if (goesDown) {
			// A washer on the bolt takes part of its length.
			const lifted = /bolt|screw$/.test(shape.kind) && (size(shape, 'washer') || shape.traits?.includes('spring-washer')) ? 3.5 : 0;
			say('reach', -low, size(shape, goesDown) - lifted / 2, 0.35 + lifted / 2);
		} else say('seat', low, 0);
		const across = Math.max(size(shape, 'flange') ?? 0, size(shape, 'washer') ?? 0, size(shape, 'head') ?? 0, size(shape, 'bottom') ?? 0, size(shape, 'outer') ?? 0, (size(shape, 'wrench') ?? 0) * 1.1547);
		if (across) say('width', wide, across, 0.6);
		if (!shape.kind.endsWith('clamp')) say('axis', ((min[0] + max[0]) / 2) * 1000, 0, 0.3);
		if (!(high > low)) wrong.push(`${shape.id} is flat`);
	}
	assert.deepEqual(wrong, []);
});
