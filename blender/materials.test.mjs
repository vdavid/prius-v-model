/** `node --test blender/`: the materials' data is whole, and every file on disk was made from it. */
import assert from 'node:assert/strict';
import { statSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { DATA, models, painted, split } from './materials.mjs';

const folder = join(import.meta.dirname, '../materials');
const entries = Object.entries(DATA.materials);
const full = split(join(folder, 'full.glb')).json;
const light = split(join(folder, 'light.glb')).json;

test('each material says what it is for, how it looks, and how sure that is', () => {
	for (const [name, one] of entries) {
		assert.ok(one.for && one.source, name);
		assert.ok(one.color.length === 3 && [...one.color, one.metalness, one.roughness].every((value) => value >= 0 && value <= 1), name);
		for (const grade of [one.sure.color, one.sure.surface]) assert.ok(['published', 'photos', 'guessed'].includes(grade), `${name}: ${grade}`);
		assert.ok(!one.texture || DATA.textures[one.texture], `${name}: ${one.texture}`);
	}
});

test('no two materials look the same', () => {
	const looks = entries.map(([, { for: use, sure, source, ...look }]) => JSON.stringify(look));
	assert.equal(new Set(looks).size, looks.length);
});

test('the libraries have them all, and stay small', () => {
	for (const { materials } of [full, light]) assert.deepEqual(materials.map(({ name }) => name), entries.map(([name]) => name));
	assert.deepEqual(light.extensionsUsed ?? [], []);
	assert.ok(statSync(join(folder, 'full.glb')).size < 200 * 1024);
	assert.ok(statSync(join(folder, 'light.glb')).size < 15 * 1024);
	assert.deepEqual(light.materials.map(({ pbrMetallicRoughness: { baseColorFactor = [] } }) => baseColorFactor.slice(0, 3)), entries.map(([, one]) => (one.light?.color ?? one.color)), 'run `node blender/materials.mjs`');
});

test("every assembly's materials are in the list and up to date", () => {
	for (const file of models()) {
		const { json } = split(file);
		for (const { name } of json.materials) if (!name.startsWith('label:')) assert.ok(DATA.materials[name], `${file}: ${name}`);
		assert.deepEqual(json.materials, painted(json), `${file}: run \`node blender/materials.mjs\``);
	}
});
