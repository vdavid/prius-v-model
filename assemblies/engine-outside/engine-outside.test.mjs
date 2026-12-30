import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';

const it = await bay(join(import.meta.dirname, 'engine-outside.glb'));
const core = await bay(join(import.meta.dirname, '../engine-core/engine-core.glb'));

test('nodes and joints agree with the parts list', () => {
	const mine = [...listed('engine', ['fuel-injection']), ...listed('engine', ['engine-breathing']).filter(({ id }) => !id.startsWith('crankcase-hose'))];
	it.agrees(mine);
});

test('each injector stands over its own cylinder, and its tip is in the head', () => {
	const head = core.box('cylinder-head');
	for (const k of [1, 2, 3, 4]) {
		const [piston, { min }] = [core.at(`piston-${k}`), it.box(`fuel-injector-${k}`)];
		assert.ok(Math.abs(it.at(`fuel-injector-${k}`)[0] - piston[0]) < 0.5, `injector ${k}`);
		assert.ok(min[1] < head.max[1] - 60 && min[2] < head.max[2] - 20, `injector ${k} ends at ${min}`);
	}
});

test('the rail is where a photo of this car’s bay shows it', () => {
	// Its free end in that photo is at x -298, where the line of sight meets the rail's height. The other one is hidden by its pipe.
	const { min } = it.box('fuel-rail');
	assert.ok(Math.abs(min[0] + 298) < 14, `${min[0]}`);
});
