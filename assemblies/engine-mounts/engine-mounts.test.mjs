import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'engine-mounts.glb'));
const across = (name, k) => { const { min, max } = it.box(name); return max[k] - min[k]; };

test('nodes and joints agree with the parts list', () => it.agrees(listed('engine', ['engine-mounts'])));

test('the front mount keeps its makers’ sizes', () => {
	const [a, b] = [it.at('engine-mount-front-foot-bolt-1'), it.at('engine-mount-front-foot-bolt-2')];
	assert.ok(Math.abs(Math.hypot(a[0] - b[0], a[2] - b[2]) - 95) < 0.1);
	assert.ok(across('engine-mount-front', 0) < 82);
});

test('the right and the left mount sit higher than the crankshaft, and the other two lower', () => {
	const crank = 397;
	for (const name of ['right', 'left']) assert.ok(it.at(`engine-mount-${name}`)[1] > crank + 100, name);
	for (const name of ['front', 'rear']) assert.ok(it.at(`engine-mount-${name}`)[1] < crank, name);
});
