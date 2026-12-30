/** Every sample says which details it has, and the board has a sample of all that factory/kinds.json asks for. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { split } from '../../blender/materials.mjs';

test('each sample carries its details', () => {
	const { json } = split(join(import.meta.dirname, 'details.glb'));
	const shown = json.nodes.filter((node) => node.mesh !== undefined);
	assert.ok(shown.length >= 13);
	const all = new Set(shown.flatMap((node) => { assert.ok(node.extras?.details, node.name); return node.extras.details.split(' '); }));
	const { kinds } = JSON.parse(readFileSync(join(import.meta.dirname, '../../factory/kinds.json'), 'utf8'));
	// Drawn by other tools: bolts of the shared library, gears.py, seats.py, and skin.py.
	const elsewhere = ['shape', 'teeth', 'stitches', 'hem', 'weave'];
	for (const [kind, { needs }] of Object.entries(kinds)) for (const group of needs) for (const one of group.split('|')) assert.ok(all.has(one) || elsewhere.includes(one), `${kind}: no sample of ${one}`);
});
