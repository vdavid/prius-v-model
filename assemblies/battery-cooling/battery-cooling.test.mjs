import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';

const { nodes, bounds } = await open(join(import.meta.dirname, 'battery-cooling.glb'));
const mm = (name) => { const { min, max } = bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };
const near = (value, wanted, off, what = '') => assert.ok(Math.abs(value - wanted) <= off, `${what} ${value.toFixed(1)} is not ${wanted} +- ${off}`);

test('all nodes of the parts list are there, and the wheel turns', () => {
	const { assemblies } = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/hybrid-battery.json'), 'utf8'));
	for (const { id, nodes: named = [] } of assemblies[0].parts) if (/^battery-(blower|intake-duct-[12])/.test(id)) for (const name of named) assert.ok(nodes.has(name), name);
	assert.deepEqual(badJoints(nodes), []);
	const { min, max } = mm('look-battery-blower-wheel');
	const [x, , z] = nodes.get('battery-blower-wheel').getWorldTranslation().map((v) => v * 1000);
	near((min[0] + max[0]) / 2, x, 0.3);
	near((min[2] + max[2]) / 2, z, 0.3);
});

test('the wheel has room in its housing', () => {
	const wheel = mm('look-battery-blower-wheel'), fan = mm('battery-blower');
	for (const k of [0, 1, 2]) assert.ok(wheel.min[k] > fan.min[k] + 3 && wheel.max[k] < fan.max[k] - 3);
});

test("the long duct ends over the foot of the battery's own duct", async () => {
	const battery = await open(join(import.meta.dirname, '../hybrid-battery/battery.glb'));
	const { at } = JSON.parse(readFileSync(join(import.meta.dirname, '../../frame/points.json'), 'utf8')).points.find(({ id }) => id === 'hybrid-battery-floor');
	const foot = battery.bounds('duct-right').max[2] * 1000 + at[2];
	const end = mm('battery-intake-duct-2').min[2];
	near(foot - end, 10, 4, 'they overlap by');
});

test('only the grille stands up out of the carpet, which lies at y 343 to 348', () => {
	for (const name of ['battery-blower', 'battery-blower-bracket', 'battery-intake-duct-2']) assert.ok(mm(name).max[1] < 343.5, `${name} reaches ${mm(name).max[1].toFixed(1)}`);
	assert.ok(mm('battery-intake-duct-1').max[1] > 380);
});
