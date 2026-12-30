import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { solids } from '../../blender/cross.mjs';
import { scene } from '../../blender/scene.mjs';
import { surface } from '../spark-plug-area/blades.mjs';
import { own, SWEEP } from './glass.mjs';

const { nodes } = await open(join(import.meta.dirname, 'rear-wiper.glb'));

test('all nodes of the parts list are there, and joints stand on their axes', () => {
	const { assemblies } = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/wipers-and-washers.json'), 'utf8'));
	for (const { nodes: named } of assemblies.find(({ id }) => id === 'rear-wiper').parts) for (const name of named) assert.ok(nodes.has(name), name);
	assert.deepEqual(badJoints(nodes), []);
});

test('the lip stays on the rear window all the way', async () => {
	const height = await surface('rear-window', own);
	const { parts } = await scene(['rear-wiper'], { wants: (name) => name.startsWith('rear-wiper-rubber-') });
	for (let turn = 0; turn <= SWEEP; turn += 28) {
		const low = new Map();
		for (const { points } of parts({ 'rear-wiper-turn': turn })) for (let i = 0; i < points.length; i += 3) {
			const [a, b, c] = own([points[i], points[i + 1], points[i + 2]]), glass = height(a, b), piece = Math.round(Math.hypot(a, b) / 35);
			if (glass !== null) low.set(piece, Math.min(low.get(piece) ?? 99, c - glass));
		}
		const all = [...low.values()];
		assert.ok(all.length >= 8 && Math.min(...all) > -1.5 && Math.max(...all) < 1.5, `at ${turn}: ${Math.min(...all).toFixed(1)} to ${Math.max(...all).toFixed(1)} mm over the glass, in ${all.length} pieces`);
	}
});

test('it goes along when the tailgate opens', async () => {
	const far = async (joints) => {
		const pieces = await solids(['body', 'rear-wiper'], joints);
		const middle = (name) => { const { points } = pieces.find((one) => one.name === name); return [0, 1, 2].map((k) => points.reduce((sum, v, i) => (i % 3 === k ? sum + v : sum), 0) / (points.length / 3)); };
		const [gate, motor] = [middle('look-tailgate'), middle('rear-wiper-motor')];
		return [Math.hypot(...gate.map((v, k) => v - motor[k])), motor[1]];
	};
	const [shut, open_] = [await far({}), await far({ 'tailgate-turn': 65 })];
	assert.ok(Math.abs(shut[0] - open_[0]) < 0.5, `${shut[0]} and ${open_[0]} mm from the tailgate's middle`);
	assert.ok(open_[1] > shut[1] + 300);
});
