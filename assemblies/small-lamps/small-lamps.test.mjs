import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const { nodes } = await open(join(import.meta.dirname, 'small-lamps.glb'));

test('every node is a listed part', () => {
	const listed = new Set(['electrics', 'lights'].flatMap((name) => JSON.parse(readFileSync(join(import.meta.dirname, `../../parts/${name}.json`), 'utf8')).assemblies).flatMap(({ parts = [] }) => parts.flatMap(({ nodes: names = [] }) => names)));
	for (const [name] of nodes) if (name && !['small-lamps', 'small-lamps-on-tailgate'].includes(name)) assert.ok(listed.has(name), name);
});
