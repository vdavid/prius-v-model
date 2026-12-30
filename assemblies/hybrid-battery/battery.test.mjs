import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { motions } from '../../blender/motions.mjs';

const file = join(import.meta.dirname, 'battery.glb');
const { nodes, bounds, size, cost } = await open(file);
const near = (value, wanted, off) => assert.ok(Math.abs(value - wanted) <= off, `${value} is not ${wanted} +- ${off}`);

test('eight blocks hold seven cells each, all of one shape', () => {
	const shapes = new Set();
	for (let block = 1; block <= 8; block++) {
		const cells = nodes.get(`block-${block}`).listChildren().filter((child) => child.getName().startsWith('cell-'));
		assert.deepEqual(cells.map((cell) => cell.getName()).sort(), [1, 2, 3, 4, 5, 6, 7].map((k) => `cell-${block}-${k}`));
		for (const cell of cells) shapes.add(cell.getMesh());
	}
	assert.equal(shapes.size, 1);
	assert.equal([...shapes][0].listPrimitives().length, 1, 'one material, so a cell takes one color');
});

test('the parts that the app shows and hides are there', () => {
	const wanted = 'case case-top case-front case-sides case-side-left case-side-right case-base frame busbars busbar-lid wiring ecu relays service-plug service-plug-handle air-channels ducts';
	for (const name of wanted.split(' ')) assert.ok(nodes.has(name), name);
	const { blocks, blocksAssumed } = nodes.get('battery').getExtras();
	assert.equal(blocksAssumed, true, 'nobody published which block is where');
	assert.equal(new Set(Object.values(blocks).map(({ stack, place }) => stack + place)).size, 8);
});

test('it has the published sizes', () => {
	const [across, up, along] = size('case-sides');
	near(across, 220, 3);
	near(along, 830, 6);
	const base = bounds('case-base').min[1] * 1000;
	near(bounds('case-top').max[1] * 1000 - base, 370, 5);
	assert.ok(up < 370);
	const cell = size('cell-1-1');
	near(cell[0], 111, 0.5);
	near(cell[2], 14, 0.2);
});

test('it stays light enough for a phone', () => {
	assert.ok(statSync(file).size < 400 * 1024);
	assert.ok(cost.triangles < 60_000, `${cost.triangles} triangles`);
	assert.ok(cost.draws < 150, `${cost.draws} draws`);
});

test("the plug's lever turns around its pins", () => {
	const lever = nodes.get('service-plug-handle');
	assert.equal(motions().get('service-plug-lever-turn').node, 'service-plug-handle');
	assert.deepEqual(badJoints(nodes), []);
	assert.equal(lever.getParentNode().getName(), 'service-plug', 'it comes along when the plug is pulled');
	// The pins stick out on both sides, 6.5 mm around the origin, and nothing of the lever is further forward or lower.
	const [x, y, z] = lever.getWorldTranslation();
	const { min, max } = bounds('service-plug-handle');
	near(((min[0] + max[0]) / 2 - x) * 1000, 0, 0.2);
	near((y - min[1]) * 1000, 6.5, 0.6);
	near((max[2] - z) * 1000, 7, 0.6);
});

test('the nodes that the parts list names are in the file', () => {
	const { assemblies } = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/hybrid-battery.json'), 'utf8'));
	const named = assemblies.flatMap(({ parts }) => parts.flatMap((part) => part.nodes ?? []));
	assert.deepEqual(named.filter((name) => !nodes.has(name)), []);
});
