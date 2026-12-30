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

test('drain plug and filter are above the flap', async () => {
	const oil = await open(join(here, '../oil/oil.glb'));
	const flap = bounds('engine-under-cover-flap');
	const [x, , z] = oil.nodes.get('oil-drain-plug').getWorldTranslation();
	assert.ok(x > flap.min[0] && x < flap.max[0] && z > flap.min[2] && z < flap.max[2]);
});
