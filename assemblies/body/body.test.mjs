/** The body against what's published, and against the lines from the photos. `node --test assemblies/body` */
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { nodesOf, parts } from '../../blender/motions.mjs';
import { painted, waves } from '../../blender/waves.mjs';

const root = join(import.meta.dirname, '../..');
const files = Object.fromEntries(await Promise.all(readdirSync(join(root, 'assemblies')).filter((name) => !['details', 'hardware'].includes(name)).map((name) => [name, join(root, `assemblies/${name}/${name}.glb`)]).filter(([, path]) => existsSync(path)).map(async ([name, path]) => [name, await open(path)])));
const { body } = files;
const near = (value, wanted, off, what) => assert.ok(Math.abs(value - wanted) <= off, `${what}: ${value.toFixed(0)} is not ${wanted} +- ${off}`);
const reach = (names) => names.map((name) => body.bounds(name)).reduce((all, { min, max }) => ({ min: all.min.map((v, k) => Math.min(v, min[k])), max: all.max.map((v, k) => Math.max(v, max[k])) }));

test('length, width, and height are the published ones', () => {
	const { min, max } = reach(['front-bumper', 'front-lower-panel', 'rear-bumper', 'rear-lower-panel', 'front-fender-left', 'front-fender-right', 'look-front-door-left', 'look-front-door-right', 'look-rear-door-left', 'look-rear-door-right', 'side-panel-left', 'side-panel-right', 'roof']);
	near((max[2] - min[2]) * 1000, 4645, 25, 'length');
	near((max[0] - min[0]) * 1000, 1775, 25, 'width');
	// Heights here are 13 mm more than in a spec sheet: the tires are round. See frame/CLAUDE.md.
	near(max[1] * 1000, 1588, 12, 'height');
});

test('what moves has its origin on its axis, and hangs on the node that joins.json names', () => {
	for (const { nodes } of Object.values(files)) assert.deepEqual(badJoints(nodes), []);
	for (const [other, joins] of Object.entries(JSON.parse(readFileSync(join(import.meta.dirname, 'joins.json'), 'utf8')))) for (const [node, onto] of Object.entries(joins)) {
		const [a, b] = [files[other].nodes.get(node), body.nodes.get(onto)].map((one) => one.getWorldTranslation());
		assert.ok(Math.hypot(...a.map((v, k) => v - b[k])) < 1e-4, `${node} and ${onto} are apart`);
	}
});

test('every node of the parts list is in a file, on both sides, and mirrored', () => {
	const all = new Map(Object.values(files).flatMap(({ nodes }) => [...nodes]));
	const lists = ['body', 'doors', 'lights'].flatMap((name) => JSON.parse(readFileSync(join(root, `parts/${name}.json`), 'utf8')).assemblies.filter(({ id }) => id !== 'cowl').flatMap((one) => one.parts ?? []));
	assert.deepEqual(lists.flatMap((part) => part.nodes ?? []).filter((name) => !all.has(name)), []);
	for (const part of parts().values()) for (const motion of part.motion ?? []) if (nodesOf(motion).some((name) => all.has(name))) assert.ok(nodesOf(motion).every((name) => all.has(name)), motion.id);
	for (const name of ['front-door', 'rear-door']) {
		const [left, right] = ['left', 'right'].map((hand) => body.nodes.get(`${name}-${hand}`).getWorldTranslation());
		near((left[0] + right[0]) * 1000, 0, 0.1, name);
	}
});

test('painted panels have no waves: along a cut, a reflection runs one way', async () => {
	for (const [name, { mean, most, cuts }] of Object.entries(waves(await painted(join(import.meta.dirname, 'body.glb'))))) {
		assert.ok(cuts > 0, `${name} isn't there`);
		assert.ok(mean <= most, `${name} is wavy: reflections run back by ${mean.toFixed(1)} degrees, and ${most} are fine. See blender/waves.mjs`);
	}
});

const source = join(root, 'private/imports/sketchfab-prius-v/2012_toyota_prius_v.glb');
test('the car that the surface comes from passes the same test', { skip: !existsSync(source) }, async () => {
	for (const [name, { mean, most }] of Object.entries(waves(await painted(source), ['door-front', 'door-rear', 'doors-upright', 'hood', 'roof', 'quarter']))) assert.ok(mean <= most, `${name}: ${mean.toFixed(1)}`);
});
