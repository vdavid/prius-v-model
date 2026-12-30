import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { nodesOf } from '../../blender/motions.mjs';

const here = import.meta.dirname;
const { nodes, bounds, size } = await open(join(here, 'exhaust.glb'));
const { parts } = JSON.parse(readFileSync(join(here, '../../parts/engine.json'), 'utf8')).assemblies.find(({ id }) => id === 'exhaust');
const fuel = await open(join(here, '../fuel/fuel.glb'));

test('nodes and joints agree with the parts list', () => {
	assert.deepEqual(badJoints(nodes), []);
	for (const part of parts) {
		for (const name of part.nodes ?? []) assert.ok(nodes.has(name), name);
		for (const motion of part.motion ?? []) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
	}
});

test('the tail pipe is as long as the dealer’s longest side', () => assert.ok(Math.abs(size('tail-pipe')[2] - 1232) < 60, `${size('tail-pipe')[2]}`));

test('nothing hangs lower than the published ground clearance, 145 mm, and the 13 mm that unloaded tires add', () => {
	for (const name of ['front-pipe', 'tail-pipe', 'front-pipe-shield']) assert.ok(bounds(name).min[1] > 0.157, `${name} ${bounds(name).min[1]}`);
});

test('the pipe runs under the tank’s heat shield', () => {
	const shield = fuel.bounds('fuel-tank-shield');
	assert.ok(bounds('front-pipe').min[2] < shield.max[2]);
	assert.ok(shield.max[1] > 0.225 && shield.min[1] > 0.17);
});
