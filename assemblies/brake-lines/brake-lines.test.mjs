import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { bay, listed } from '../../blender/bay.test.mjs';
import { follow } from '../../blender/couplings.mjs';
import { open } from '../../blender/gltf.mjs';

const it = await bay(join(import.meta.dirname, 'brake-lines.glb'));
const LINES = JSON.parse(readFileSync(join(import.meta.dirname, 'lines.json'), 'utf8'));
const length = (points) => points.slice(1).reduce((sum, p, i) => sum + Math.hypot(...p.map((one, k) => one - points[i][k])), 0);
const cables = (id) => /^parking-(brake-cable-rear|brake-rear-wire|cable)/.test(id);

test('nodes and joints agree with the parts list', () => {
	it.agrees([...listed('brakes-and-wheels', ['brake-lines', 'abs']), ...listed('brakes-and-wheels', ['parking-brake']).filter(({ id }) => cables(id))]);
});

test('the rear cables’ tubes are as long as published, though their way comes from photos', () => {
	for (const [side, { tube }] of Object.entries(LINES.published).filter(([name]) => name !== 'source')) {
		const ours = length(LINES[side === 'left' ? 'cableLeft' : 'cableRight']) + length(LINES.cableArm);
		assert.ok(Math.abs(ours - tube) < 12, `${side}: ${ours.toFixed(0)} against ${tube}`);
	}
});

test('with their wires they reach the equalizer and the shoes’ levers', async () => {
	const pedals = await open(join(import.meta.dirname, '../pedals/pedals.glb'));
	const brakes = await open(join(import.meta.dirname, '../brakes-and-wheels/brakes-and-wheels.glb'));
	const equalizer = pedals.nodes.get('parking-brake-equalizer').getWorldTranslation()[2] * 1000;
	const hook = it.nodes.get('parking-brake-rear-wire').getWorldTranslation();
	const { whole, tube } = LINES.published.left;
	const wires = equalizer - LINES.cableLeft[0][2] + LINES.cableArm.at(-1)[2] - hook[2] * 1000;
	assert.ok(Math.abs(wires - (whole - tube)) < 15, `${wires.toFixed(0)} mm of wire against ${whole - tube}`);
	const { min, max } = brakes.bounds('look-parking-brake-lever');
	assert.ok(hook.every((one, k) => one > min[k] - 0.002 && one < max[k] + 0.002), 'the wire’s end is off the lever');
});

test('stepping on the parking brake spreads the shoes on both sides', () => {
	const all = follow({ 'parking-pedal-turn': 30 });
	for (const side of ['', '@right']) {
		const at = (id) => all[`${id}${side}`] ?? all[id];
		assert.ok(at('parking-lever-turn') < -6 && at('parking-lever-turn') > -7, `${at('parking-lever-turn')}`);
		assert.ok(at('parking-shoe-front-turn') > 0.3 && at('parking-shoe-rear-turn') < -0.3);
	}
});
