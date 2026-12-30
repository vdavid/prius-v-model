import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';
import { follow } from '../../blender/couplings.mjs';
import { open } from '../../blender/gltf.mjs';

const it = await bay(join(import.meta.dirname, 'pedals.glb'));
const fluids = await open(join(import.meta.dirname, '../bay-electrics-and-fluids/bay-electrics-and-fluids.glb'));

test('nodes and joints agree with the parts list', () => it.agrees(listed('brakes-and-wheels', ['foot-controls'])));

test('the brake pedal’s pin goes through the eye of the booster’s rod, also when it’s pressed', () => {
	const pin = it.nodes.get('brake-pedal-pin').getWorldTranslation();
	const { min, max } = fluids.bounds('look-brake-booster-rod');
	const eye = [(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, min[2] + 0.01];
	assert.ok(Math.hypot(...pin.map((one, k) => one - eye[k])) < 0.003, `${pin} against ${eye}`);
	// The pin's own arc around the pedal's axis, against what the list says about the rod.
	const axis = it.nodes.get('brake-pedal').getWorldTranslation();
	const [y, z] = [pin[1] - axis[1], pin[2] - axis[2]];
	for (const angle of [8, 20]) {
		const t = (-angle * Math.PI) / 180;
		const moved = (y * Math.sin(t) + z * Math.cos(t) - z) * 1000;
		const { 'brake-booster-rod-slide': slide } = follow({ 'brake-pedal-turn': angle });
		assert.ok(Math.abs(moved - slide) < 0.3, `${angle}: ${moved} against ${slide}`);
	}
});
