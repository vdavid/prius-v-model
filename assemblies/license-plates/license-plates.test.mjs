/** `node --test assemblies/license-plates`: the letters are those of the photos, in this car's own order, and lie inside the rim. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';

const read = (...path) => JSON.parse(readFileSync(join(import.meta.dirname, ...path), 'utf8'));
const letters = read('letters.json');
const box = (lines) => [0, 1].flatMap((k) => [Math.min(...lines.flat().map((p) => p[k])), Math.max(...lines.flat().map((p) => p[k]))]);

test('the plate says what labels/car.json says', () => {
	// An object lists keys that are whole numbers first, so sort by place.
	const row = Object.keys(letters).sort((a, b) => box(letters[a].top)[0] - box(letters[b].top)[0]).join('');
	assert.equal(row, read('../../labels/car.json').plate.replace(' ', ''));
});

test('letters stand on one line, are equally high, and keep off each other and the rim', () => {
	const at = Object.values(letters).map(({ foot, top }) => ({ foot: box(foot), top: box(top) })).sort((a, b) => a.top[0] - b.top[0]);
	for (const { top } of at) assert.ok(Math.abs(top[2] - 17.5) < 0.2 && Math.abs(top[3] - 93.1) < 0.2, String(top));
	at.forEach(({ foot }, k) => assert.ok(foot[0] > (at[k - 1]?.foot[1] ?? 50) + 5 && foot[1] < 515, String(foot)));
});

test('each letter has as many holes as in the alphabet', () => {
	for (const [name, { top, foot }] of Object.entries(letters)) assert.deepEqual([top.length, foot.length], 'ORAD'.includes(name) ? [2, 2] : [1, 1], name);
});
