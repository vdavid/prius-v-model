import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { broken, couplings, crankSlider, follow } from '../../blender/couplings.mjs';
import { badJoints, open } from '../../blender/gltf.mjs';
import { motions, nodesOf, poseOf } from '../../blender/motions.mjs';
import L from './layout.json' with { type: 'json' };

const { nodes, bounds } = await open(join(import.meta.dirname, 'engine-core.glb'));
const lists = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/engine.json'), 'utf8')).assemblies;
const parts = lists.flatMap((one) => (one.parts ?? []).filter(({ nodes: names = [] }) => names.some((name) => nodes.has(name))));
const near = (value, wanted, off) => assert.ok(Math.abs(value - wanted) <= off, `${value} is not ${wanted} +- ${off}`);
/** A node's place on the engine, in mm: along the cylinders' row, up the cylinders, to the front. */
const place = (name) => {
	let at = [0, 0, 0];
	for (let node = nodes.get(name); node.getName() !== 'mount-engine'; node = node.getParentNode()) at = at.map((value, k) => value + node.getTranslation()[k] * 1000);
	return at;
};
const at = (crank, more = {}) => follow({ 'crankshaft-turn': crank, ...more });
const every = Array.from({ length: 144 }, (_, k) => k * 5);

test('the parts list and the file name the same nodes, and joints sit on their axes', () => {
	const listed = new Set(parts.flatMap((part) => part.nodes));
	assert.deepEqual([...listed].filter((name) => !nodes.has(name)), []);
	assert.deepEqual([...nodes.keys()].filter((name) => name && name !== 'engine-core' && !/^(look|mount)-/.test(name) && !listed.has(name)), []);
	assert.deepEqual(badJoints(nodes), []);
});

test('crank, rods, and pistons are drawn where their lengths put them', () => {
	const crank = place('crankshaft');
	for (const [k, throwAt] of [0, 180, 180, 0].entries()) {
		const pin = place(`piston-${k + 1}`);
		const [y, z] = [crank[1] + L.radius * Math.cos((throwAt * Math.PI) / 180), crank[2] + L.radius * Math.sin((throwAt * Math.PI) / 180)];
		near(Math.hypot(pin[1] - y, pin[2] - z), L.rod, 0.01);
		near(pin[2] - crank[2], 8, 0.01);
		near(pin[0], L.spacing * k, 0.01);
	}
});

test('pistons keep the stroke of 88.3 mm, and a bit more because the crank lies aside', () => {
	const one = couplings().find(({ id }) => id === 'piston-1');
	const slides = Array.from({ length: 3600 }, (_, k) => crankSlider(one, k / 10).slide);
	near(Math.max(...slides) - Math.min(...slides), 88.3, 0.3);
	const { 'piston-1-slide': first, 'piston-4-slide': last, 'piston-2-slide': second } = at(90);
	near(first, last, 1e-9);
	assert.ok(second > 0 && first < 0);
});

test('everything coupled to the crank keeps to its coupling all around', () => {
	for (const by of every) assert.deepEqual(broken(at(by, { 'camshaft-intake-shift': by % 21 })), []);
});

test('it fires 1, 3, 4, 2: when a cylinder starts its working stroke, both its valves are shut', () => {
	for (const [k, by] of [[1, 0], [3, 180], [4, 360], [2, 540]]) for (const side of ['intake', 'exhaust']) {
		for (const ahead of [0, 20.5]) near(at(by, { 'camshaft-intake-shift': ahead })[`valve-${side}-${k}-slide`], 0, 0.001);
		// And its exhaust opens near the end of it.
		assert.ok(at(by + 170)[`valve-exhaust-${k}-slide`] > 0.3);
	}
});

test('the intake closes late, which is what makes it an Atkinson engine', () => {
	const shut = (ahead) => every.findLast((by) => by < 700 && at(by, { 'camshaft-intake-shift': ahead })['valve-intake-1-slide'] > 0.05) - 540;
	near(shut(0), 100, 6);
	near(shut(20.5), 60, 6);
});

test('chains: one link per tooth, whole loops, and each link stays on its line', () => {
	const run = at(360);
	near(run['timing-chain-run'], 18 * 8, 0.01);
	near(run['camshaft-timing-gear-turn'], 180, 1e-9);
	const all = motions();
	for (const id of ['timing-chain-run', 'oil-pump-chain-run']) {
		const joint = all.get(id);
		const names = nodesOf(joint);
		const moved = poseOf({ [id]: joint.pitch_mm.value }, all);
		// Moved by one link, each stands where the next one was.
		for (const [k, name] of names.entries()) {
			const next = place(names[(k + 1) % names.length]);
			place(name).forEach((value, i) => near(value + moved[name].slide[i] * 1000, next[i], 0.02));
		}
	}
});

test('train.py and the parts list agree, and Toyota\'s compression of 13.0 follows from the drawn chamber', () => {
	const said = execFileSync('python3', [join(import.meta.dirname, 'train.py')], { encoding: 'utf8' });
	const read = (pattern) => Number(said.match(pattern)[1]);
	near(read(/compression ([\d.]+)/), 13.0, 0.1);
	const all = motions();
	for (const side of ['intake', 'exhaust']) near(all.get(`valve-${side}-1-slide`).limits.max, read(new RegExp(`${side} lift ([\\d.]+)`)), 0.01);
	for (const [, room] of said.matchAll(/least room .*\[([\d.]+),/g)) assert.ok(Number(room) > 1);
});

test('the block ends where the transaxle begins', () => {
	const { max } = bounds('cylinder-block');
	near((max[0] - nodes.get('mount-engine').getWorldTranslation()[0]) * 1000, 328.7, 1.5);
});
