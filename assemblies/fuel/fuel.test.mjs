import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { nodesOf } from '../../blender/motions.mjs';

const here = import.meta.dirname;
const { nodes, size, bounds } = await open(join(here, 'fuel.glb'));
const { parts } = JSON.parse(readFileSync(join(here, '../../parts/fuel.json'), 'utf8')).assemblies.find(({ id }) => id === 'fuel-tank-and-lines');

test('nodes and joints agree with the parts list', () => {
	assert.deepEqual(badJoints(nodes), []);
	for (const part of parts) {
		for (const name of part.nodes ?? []) assert.ok(nodes.has(name), name);
		for (const motion of part.motion ?? []) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
	}
});

test('the tank is as wide and long as in the photos from below', () => {
	const parts_ = parts.find(({ id }) => id === 'fuel-tank').sizes;
	const { min, max } = bounds('fuel-tank-shield');
	assert.ok(min[0] < -0.2 && max[0] > 0);
	const [wide] = size('fuel-tank');
	assert.ok(Math.abs(wide - parts_.width.value) < 15, `${wide}`);
});

test('the pump fits through its opening', () => {
	const hole = parts.find(({ id }) => id === 'fuel-tank-ring').sizes.opening.value;
	for (const name of ['fuel-pump-cup', 'fuel-canister', 'fuel-filter']) {
		const [x, , z] = size(name);
		assert.ok(Math.max(x, z) < hole, `${name}: ${x} x ${z}`);
	}
});

test('the float stays in the tank', () => {
	const [arm, tank] = [bounds('look-fuel-level-arm'), bounds('fuel-tank')];
	assert.ok(arm.max[0] < tank.max[0] && arm.min[1] > tank.min[1] && arm.max[1] < tank.max[1]);
});
