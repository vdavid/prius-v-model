import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { nodesOf } from '../../blender/motions.mjs';

const here = import.meta.dirname;
const { nodes, bounds } = await open(join(here, 'under-covers.glb'));
const { parts } = JSON.parse(readFileSync(join(here, '../../parts/body.json'), 'utf8')).assemblies.find(({ id }) => id === 'under-covers');

test('nodes and joints agree with the parts list', () => {
	assert.deepEqual(badJoints(nodes), []);
	for (const part of parts) {
		for (const name of part.nodes ?? []) assert.ok(nodes.has(name), name);
		for (const motion of part.motion ?? []) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
	}
});

test('no cover hangs below the published ground clearance, and all are under the engine', () => {
	for (const name of ['engine-under-cover', 'engine-under-cover-flap', 'subframe-under-cover', 'floor-cover-front-left', 'floor-cover-rear-right']) assert.ok(bounds(name).min[1] > 0.157, name);
	assert.ok(bounds('engine-under-cover').max[1] < 0.224);
});

test('drain plug and filter are above the part of the engine cover that folds down', async () => {
	const oil = await open(join(here, '../oil/oil.glb'));
	// The slit around it, as in the photo of the loose cover: build.py, `slit`.
	const door = { min: [-0.43, 1.31], max: [-0.045, 1.645] };
	for (const name of ['oil-drain-plug', 'oil-filter']) {
		const node = oil.nodes.get(name);
		if (!node) continue;
		const [x, , z] = node.getWorldTranslation();
		assert.ok(x > door.min[0] && x < door.max[0] && z > door.min[1] && z < door.max[1], `${name} ${x} ${z}`);
	}
});

test("the engine cover's vent hides its two openings, and the plate's front clips are in the subframe's holes", () => {
	const vent = bounds('engine-under-cover-flap');
	assert.ok(vent.min[0] < 0.2 && vent.max[0] > 0.395 && vent.min[2] < 1.7 && vent.max[2] > 1.85);
	for (const [k, x] of [[1, -0.198], [2, -0.009], [3, 0.197]]) assert.ok(Math.abs(nodes.get(`subframe-under-cover-clip-${k}`).getWorldTranslation()[0] - x) < 0.01, `clip ${k}`);
});
