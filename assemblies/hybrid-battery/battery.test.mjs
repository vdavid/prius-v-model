import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { motions } from '../../blender/motions.mjs';

const file = join(import.meta.dirname, 'battery.glb');
const { nodes, bounds, size } = await open(file);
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
	const wanted = 'case case-top case-front case-sides case-side-left case-side-right case-base frame busbars busbar-lid case-nose-left case-nose-right battery-guide-front battery-guide-rear plug-cover temperature-sensors wiring ecu relays service-plug service-plug-handle air-channels ducts';
	for (const name of wanted.split(' ')) assert.ok(nodes.has(name), name);
	const { blocks, blocksAssumed } = nodes.get('battery').getExtras();
	assert.equal(blocksAssumed, true, 'nobody published which block is where');
	assert.equal(new Set(Object.values(blocks).map(({ stack, place }) => stack + place)).size, 8);
});

test('it has the published sizes', () => {
	const [across, up, along] = size('case-sides');
	near(across, 220, 3);
	near(along, 830, 6);
	// Toyota's 370 has no end points: from the guides' pins below the floor to the nuts on the lid it fits.
	near((bounds('case-top').max[1] - bounds('battery-guide-front').min[1]) * 1000, 370, 5);
	assert.ok(up < 370);
	const cell = size('cell-1-1');
	near(cell[0], 111, 0.5);
	near(cell[2], 14, 0.2);
});

test("the plug's lever turns around its pins", () => {
	const lever = nodes.get('service-plug-handle');
	assert.equal(motions().get('service-plug-lever-turn').node, 'service-plug-handle');
	assert.deepEqual(badJoints(nodes), []);
	assert.equal(lever.getParentNode().getName(), 'service-plug', 'it comes along when the plug is pulled');
	// The pins are in the middle of both arms, which reach 23 mm below, with the interlock's plug, and 9 mm in front of them.
	const [x, y, z] = lever.getWorldTranslation();
	const { min, max } = bounds('service-plug-handle');
	near((max[0] - x) * 1000, 36, 0.6); // the side with the interlock's plug
	near((y - min[1]) * 1000, 23, 0.6);
	near((max[2] - z) * 1000, 9, 0.6);
});

test('the nodes that the parts list names are in the file', () => {
	const { assemblies } = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/hybrid-battery.json'), 'utf8'));
	const named = assemblies.flatMap(({ parts }) => parts.flatMap((part) => part.nodes ?? []));
	assert.deepEqual(named.filter((name) => !nodes.has(name) && !/^battery-(blower|intake-duct-[12])/.test(name)), []);
});
