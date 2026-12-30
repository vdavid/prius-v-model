/** `node --test blender/labels.test.mjs`: each label says where it comes from, is drawn, and every model has its newest picture. */
import assert from 'node:assert/strict';
import { existsSync, globSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { drawing, ids, read, restick } from './labels.mjs';

const root = join(import.meta.dirname, '..');
const picture = (id) => join(root, 'labels/made', `${id}.webp`);

test('each label says what it is, how well it could be read, and from what', () => {
	for (const label of ids().map(read)) {
		assert.ok(label.what && label.source && label.size, label.id);
		assert.ok(['real', 'partly', 'unread'].includes(label.read), label.id);
		if (label.read !== 'real') assert.ok(label.note, `${label.id}: what is missing?`);
		if (label.read === 'real') assert.ok(!/<unread /.test(label.svg) || label.serial || label.note, label.id);
		assert.doesNotMatch(drawing(label), /undefined|\{\{/, label.id);
	}
});

test('each is drawn, and small enough for a phone', () => {
	for (const id of ids()) assert.ok(existsSync(picture(id)) && statSync(picture(id)).size < 200 * 1024, `${id}: run \`node blender/labels.mjs\``);
});

test("every model has its labels' newest pictures", () => {
	const pictures = new Map(ids().map((id) => [`label:${id}`, readFileSync(picture(id))]));
	for (const file of globSync(join(root, 'assemblies/*/*.glb'))) {
		const bytes = readFileSync(file);
		const { images = [] } = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
		for (const { name } of images) if (name?.startsWith('label:')) assert.ok(pictures.has(name) && bytes.includes(pictures.get(name)), `${file}: ${name}. Run \`node blender/labels.mjs ${name.slice(6)}\``);
		// Putting the same pictures in again changes nothing in the shapes.
		const again = restick(bytes, pictures);
		if (again) assert.equal(JSON.parse(again.subarray(20, 20 + again.readUInt32LE(12))).meshes.length, JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12))).meshes.length);
	}
});
