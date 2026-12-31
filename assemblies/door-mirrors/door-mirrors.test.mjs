/** The door mirrors: that all is there, on its axes, held by something, and as wide as others measured the car. `node --test assemblies/door-mirrors` */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { solids } from '../../blender/cross.mjs';
import { badJoints, open } from '../../blender/gltf.mjs';

const root = join(import.meta.dirname, '../..');
const { nodes } = await open(join(import.meta.dirname, 'door-mirrors.glb'));
const read = (name) => JSON.parse(readFileSync(join(root, name), 'utf8'));
const ends = ({ points }, k) => { let low = Infinity, high = -Infinity; for (let i = k; i < points.length; i += 3) { low = Math.min(low, points[i]); high = Math.max(high, points[i]); } return [low, high]; };

test('all nodes of the parts list are there, and joints stand on their axes', () => {
	for (const { nodes: named = [] } of read('parts/doors.json').assemblies.find(({ id }) => id === 'door-mirrors').parts) for (const name of named) assert.ok(nodes.has(name), name);
	assert.deepEqual(badJoints(nodes), []);
});

test('across both mirrors the car is as wide as ADAC measured it, 2,050 to 2,055 mm', async () => {
	const pieces = await solids(['body', 'door-mirrors']);
	const wide = (name) => ends(pieces.find((one) => one.name === name), 0);
	const across = wide('mirror-cover-left')[1] - wide('mirror-cover-right')[0];
	assert.ok(Math.abs(across - 2052) < 12, `${across.toFixed(0)} mm`);
});

test('the turn signal lies in the lower outer part of the head, and goes along when it folds', async () => {
	const at = async (joints) => Object.fromEntries((await solids(['body', 'door-mirrors'], joints)).filter(({ name }) => /^mirror-(cover|turn-signal|foot)-left$/.test(name)).map((one) => [one.name, [0, 1, 2].map((k) => ends(one, k))]));
	const { 'mirror-cover-left': cover, 'mirror-turn-signal-left': lamp, 'mirror-foot-left': foot } = await at({});
	const share = (v, [low, high]) => (v - low) / (high - low);
	// In David's photo of the right mirror it starts at 0.41 of the head's width from the inner side, and in that of the left one at 0.38. Seen from 40 degrees off, so roughly.
	assert.ok(share(lamp[0][0], cover[0]) > 0.4 && share(lamp[0][0], cover[0]) < 0.6, `starts at ${share(lamp[0][0], cover[0])}`);
	assert.ok(share(lamp[0][1], cover[0]) > 0.95 && share(lamp[1][1], cover[1]) < 0.5);
	const folded = await at({ 'door-mirror-fold': 62 });
	assert.ok(folded['mirror-turn-signal-left'][0][1] < lamp[0][1] - 60, 'it doesn’t fold');
	assert.deepEqual(folded['mirror-foot-left'], foot);
});
