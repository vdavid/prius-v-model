import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'bay-electrics-and-fluids.glb'));
/** The list of switches and computers is about the whole car. These files have what isn't in the engine bay. */
const others = await Promise.all(['computers', 'sensors', 'console', 'wiring', 'small-lamps'].map((name) => bay(join(import.meta.dirname, `../${name}/${name}.glb`))));
const elsewhere = ({ nodes }) => nodes?.every((name) => others.some((file) => file.nodes.has(name)));
const PARTS = [...listed('electrics', ['switches-and-computers', 'horn']), ...listed('wipers-and-washers', ['washers']).filter(({ id }) => !/^washer-(hose|joint|elbow|valve|nozzle|clip|rubber)/.test(id)), ...listed('brakes-and-wheels', ['brake-hydraulics'])].filter((part) => !elsewhere(part));

test('nodes and joints agree with the parts list', () => it.agrees(PARTS));

test('what shows in two photos is where they have it', () => {
	it.near('brake-fluid-cap', [384, 905, 70], 1);
	it.near('washer-cap', [-456, 783, 480], 1);
	const lid = it.box('fuse-box-lid');
	// The lid's corners by both photos: x 538 to 712, z 87 to 316.
	assert.ok(lid.min[0] > 524 && lid.max[0] < 712 && lid.min[2] > 76 && lid.max[2] < 346, JSON.stringify(lid));
});

test('the fluids are inside their tanks', () => {
	for (const [fluid, tank] of [['brake-fluid', 'brake-fluid-tank'], ['washer-fluid', 'washer-tank']]) {
		const [a, b] = [it.box(fluid), it.box(tank)];
		for (const k of [0, 1, 2]) assert.ok(a.min[k] > b.min[k] && a.max[k] < b.max[k], `${fluid} sticks out`);
	}
});
