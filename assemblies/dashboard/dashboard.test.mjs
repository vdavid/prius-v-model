import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { seats } from '../../blender/seats.test.mjs';

const it = await seats(join(import.meta.dirname, 'dashboard.glb'), ['dashboard']);

test('nodes and joints agree with the parts list', () => it.agrees());

test('with the lower glove box out, nothing of the dashboard is in the way of the cabin filter', () => {
	// The filter comes out to the rear through its lid at (-330, 775, 872): agreed with the climate's assembly.
	const inWay = [];
	for (const [name, node] of it.nodes) {
		if (!node.getMesh() || /^(look-)?glove-(door-lower|filter-lid|stopper)/.test(name)) continue;
		const m = node.getWorldMatrix();
		for (const one of node.getMesh().listPrimitives()) {
			const at = one.getAttribute('POSITION');
			for (let k = 0; k < at.getCount(); k++) {
				const [x, y, z] = at.getElement(k, []);
				const [left, up, front] = [0, 1, 2].map((a) => 1000 * (m[a] * x + m[4 + a] * y + m[8 + a] * z + m[12 + a]));
				if (left > -450 && left < -210 && up > 750 && up < 800 && front < 872) { inWay.push(name); break; }
			}
		}
	}
	assert.deepEqual(inWay, []);
});

test('the glove boxes open toward the seats', () => {
	const reach = (joint, node, angle) => { it.pose({ [joint]: angle }); const { min, max } = it.box(node); it.pose({}); return { rear: min[2], low: min[1], high: max[1] }; };
	const [shut, open] = [0, 42].map((angle) => reach('glove-door-lower-open', 'look-glove-door-lower', angle));
	assert.ok(open.rear < shut.rear - 60, `the lower one comes ${shut.rear - open.rear} mm to the rear`);
	const [down, up] = [0, 50].map((angle) => reach('glove-lid-upper-open', 'look-glove-lid-upper', angle));
	assert.ok(up.high > down.high + 45, `the upper one rises ${up.high - down.high} mm`);
});
