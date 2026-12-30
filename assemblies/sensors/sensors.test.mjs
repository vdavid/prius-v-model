import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const { nodes, bounds } = await open(join(import.meta.dirname, 'sensors.glb'));
const box = (name) => { const { min, max } = bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };

test('every node is a listed part', () => {
	const listed = new Set(JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/electrics.json'), 'utf8')).assemblies.flatMap(({ parts = [] }) => parts.flatMap(({ nodes: names = [] }) => names)));
	for (const [name] of nodes) if (name && name !== 'sensors' && !/^sensors-(on-|right-side)/.test(name)) assert.ok(listed.has(name), name);
});

test('the radar looks out behind the emblem, and the reversing camera over the plate', () => {
	const [radar, camera] = [box('radar'), box('rear-camera')];
	assert.ok(radar.max[2] < 2212 && Math.abs(radar.min[0] + radar.max[0]) < 60);
	assert.ok(camera.min[2] < -2160 && camera.min[1] > 920);
});

test('crash sensors stand on both sides alike', () => {
	for (const name of ['front', 'pillar', 'rear']) {
		const [left, right] = [box(`crash-sensor-${name}-left`), box(`crash-sensor-${name}-right`)];
		assert.ok(Math.abs(left.max[0] + right.min[0]) < 1 && Math.abs(left.min[1] - right.min[1]) < 1, name);
	}
});
