import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const { nodes, bounds } = await open(join(import.meta.dirname, 'floor-cable.glb'));
const box = (name) => { const { min, max } = bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };
const listed = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/electrics.json'), 'utf8')).assemblies.find(({ id }) => id === 'wiring').parts.filter(({ id }) => /^(high|low)-voltage/.test(id));

test('every listed part has its node', () => { for (const { nodes: names } of listed) for (const name of names) assert.ok(nodes.has(name), name); });

test('the orange cable goes from the inverter into the battery’s front', () => {
	const [cable, end] = [box('high-voltage-cable-floor'), box('high-voltage-cable-end')];
	assert.ok(cable.max[2] > 1405, 'reaches the piece on the inverter');
	// The battery's file has its front 415 mm before its origin, and the origin at z 95: frame/points.json.
	const { at } = JSON.parse(readFileSync(join(import.meta.dirname, '../../frame/points.json'), 'utf8')).points.find(({ id }) => id === 'hybrid-battery-floor');
	assert.ok(end.min[2] < at[2] + 415 + 35, `ends at z ${end.min[2].toFixed(0)}`);
	assert.ok(Math.abs((end.min[0] + end.max[0]) / 2) < 60);
});

test('the black one ends at the 12 V battery, and passes under the floor where NHTSA’s photo shows the sister car’s', () => {
	const cable = box('low-voltage-cable');
	assert.ok(cable.min[2] < -1930 && cable.min[0] < -550);
	for (const k of [1, 2, 3]) { const { min, max } = box(`low-voltage-cable-strap-${k}`); assert.ok(Math.abs((min[0] + max[0]) / 2 + 315) < 25); }
});
