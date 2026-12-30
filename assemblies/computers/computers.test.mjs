import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const { nodes, bounds } = await open(join(import.meta.dirname, 'computers.glb'));
const box = (name) => { const { min, max } = bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };

test('every node is a listed part', () => {
	const listed = new Set(JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/electrics.json'), 'utf8')).assemblies.flatMap(({ parts = [] }) => parts.flatMap(({ nodes: names = [] }) => names)));
	for (const [name] of nodes) if (name && name !== 'computers') assert.ok(listed.has(name), name);
});

test('the four computers stand in their cage', () => {
	const cage = box('computer-holder');
	for (const name of ['hybrid-computer', 'driving-support-computer', 'gateway-computer', 'transmission-computer']) {
		const { min, max } = box(name);
		for (const k of [0, 2]) assert.ok(min[k] > cage.min[k] - 12 && max[k] < cage.max[k] + 12, `${name} on axis ${k}`);
	}
});

test('the fuses face the cabin, under their lid', () => {
	assert.ok(box('junction-fuse').min[2] < box('body-computer').min[2] - 30);
	assert.ok(box('junction-block-cover').min[2] < box('junction-fuse').min[2]);
});
