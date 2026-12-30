/** Beams, covers, and clips of the outside: that all are there, on both sides, and where they belong. `node --test assemblies/outside-fittings` */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { open } from '../../blender/gltf.mjs';

const root = join(import.meta.dirname, '../..');
const [mine, body] = await Promise.all(['outside-fittings', 'body'].map((name) => open(join(root, `assemblies/${name}/${name}.glb`))));
const box = (file, name) => { const { min, max } = file.bounds(name); return { min: min.map((v) => v * 1000), max: max.map((v) => v * 1000) }; };

test('every part has its nodes, and the right side mirrors the left', () => {
	const plan = readFileSync(join(import.meta.dirname, 'fittings_plan.py'), 'utf8');
	const ids = [...plan.matchAll(/^ {4}\('([a-z-]+)'/gm)].map(([, id]) => id);
	assert.ok(ids.length > 100);
	const parts = ['body', 'doors'].flatMap((name) => JSON.parse(readFileSync(join(root, `parts/${name}.json`), 'utf8')).assemblies.flatMap((one) => one.parts ?? []));
	for (const id of ids) {
		const { nodes } = parts.find((part) => part.id === id) ?? assert.fail(`${id} isn't in the parts list: run write.py`);
		assert.deepEqual(nodes.filter((name) => !mine.nodes.has(name)), [], id);
		if (!nodes[0].endsWith('-left')) continue;
		const [left, right] = nodes.map((name) => box(mine, name));
		assert.ok(Math.abs(left.min[0] + right.max[0]) < 1.5 && Math.abs(left.min[1] - right.min[1]) < 1.5, `${id} differs from side to side`);
	}
});

test('from soft to hard: skin, foam, beam', () => {
	const [skin, foam, beam] = [box(body, 'front-lower-panel'), box(mine, 'front-bumper-absorber'), box(mine, 'front-bumper-beam')];
	assert.ok(skin.max[2] > foam.max[2] && foam.max[2] > beam.max[2] + 40, 'there has to be foam in front of the beam');
	assert.ok(box(body, 'rear-bumper').min[2] < box(mine, 'rear-bumper-beam').min[2]);
});
