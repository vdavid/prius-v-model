import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const { nodes, bounds } = await open(join(import.meta.dirname, 'wiring.glb'));
const box = (name) => { const { min, max } = bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };

test('every node is a listed part', () => {
	const listed = new Set(JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/electrics.json'), 'utf8')).assemblies.flatMap(({ parts = [] }) => parts.flatMap(({ nodes: names = [] }) => names)));
	for (const [name] of nodes) if (name && name !== 'wiring' && !/^wiring-(on-|right-side)/.test(name)) assert.ok(listed.has(name), name);
});

const routes = JSON.parse(readFileSync(join(import.meta.dirname, 'routes.json'), 'utf8'));

test('no run takes a way more than three times as long as its places are apart', () => {
	for (const [name, { key, long }] of Object.entries(routes)) {
		const [, places] = JSON.parse(key);
		const direct = places.slice(1).reduce((sum, p, k) => sum + Math.hypot(...p.map((v, i) => v - places[k][i])), 0);
		assert.ok(long < 3 * direct + 120, `${name}: ${long} mm for ${direct.toFixed(0)}`);
	}
});

test('the tailgate’s harness comes in on the right, and both sills have one', () => {
	assert.ok(box('tailgate-wire').min[0] < -550);
	assert.ok(box('floor-wire').min[1] < 310 && box('floor-wire').min[2] < -1900);
	assert.ok(box('floor-wire-right').max[0] < 0 && box('floor-wire-right').min[2] < -1900);
});
