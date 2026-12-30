import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { motions, nodesOf, parts, poseOf, takenOff } from '../../blender/motions.mjs';
import { addRight } from './right.mjs';

const file = join(import.meta.dirname, 'brakes-and-wheels.glb');
const { nodes, bounds, size } = await open(file);
const near = (value, wanted, off) => assert.ok(Math.abs(value - wanted) <= off, `${value} is not ${wanted} +- ${off}`);
const ours = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/brakes-and-wheels.json'), 'utf8')).assemblies.flatMap(({ parts: list = [] }) => list);
const middle = (name, k) => ((bounds(name).min[k] + bounds(name).max[k]) / 2) * 1000;

test('the published sizes are kept', () => {
	for (const [name, across, wide] of [['front-brake-disc', 296, 49.3], ['rear-brake-disc', 290, 53], ['tire-summer-front', 653, 208], ['rim-summer-front', 441.4, 181]]) {
		const [thick, , along] = size(name);
		near(along, across, 1);
		near(thick, wide, name.startsWith('r') ? 1 : 2.5);
	}
	near(size('look-front-brake-pad-outer')[1], 146.7, 0.5);
	near(size('look-front-brake-pad-outer')[0], 17.5, 0.3);
	near(size('look-rear-brake-pad-outer')[0], 15.2, 0.3);
	near(size('look-front-caliper-piston')[1], 63.3, 0.3);
});

test('the wheels stand on the ground, where the track and the wheelbase put them', () => {
	for (const corner of ['front', 'rear']) near(bounds(`tire-summer-${corner}`).min[1] * 1000, 0, 1);
	near(middle('rim-summer-front', 0), 770, 0.5);
	near(middle('rim-summer-rear', 0), 772.5, 0.5);
	near(middle('tire-summer-front', 2) - middle('tire-summer-rear', 2), 2780, 1);
});

test('what moves has its origin on its axis', () => {
	assert.deepEqual(badJoints(nodes), []);
	const [, up, along] = nodes.get('front-hub').getWorldTranslation().map((value) => value * 1000);
	near(up, middle('front-brake-disc', 1), 0.3);
	near(along, middle('front-brake-disc', 2), 0.3);
	for (const name of ['wheel-nut-front-1', 'front-caliper-bolt-1', 'rear-bracket-bolt-2', 'front-caliper-piston']) {
		const place = nodes.get(name).getWorldTranslation().map((value) => value * 1000);
		for (const k of [1, 2]) near(place[k], middle(name, k), 0.6);
	}
});

test('each thing hangs on what takes it along', () => {
	const above = (name) => {
		const out = [];
		for (let node = nodes.get(name); (node = node.getParentNode()); ) out.push(node.getName());
		return out;
	};
	for (const name of ['wheel-summer-front', 'front-brake-disc', 'wheel-nut-front-3', 'hub-bolt-front-1']) assert.ok(above(name).includes('front-hub'), name);
	for (const name of ['rear-caliper-piston', 'rear-bleeder', 'rear-hose-bolt', 'rear-slide-pin-1', 'rear-caliper-bolt-2']) assert.ok(above(name).includes('rear-caliper'), name);
	for (const name of ['rear-brake-pad-inner', 'rear-caliper-bracket', 'rear-hub-body']) assert.ok(!above(name).includes('rear-caliper') && !above(name).includes('rear-hub'), name);
	assert.ok(above('parking-brake-lever').includes('parking-brake-shoe-rear'));
});

test('every node in the parts list is in the file, and every joint has a node', () => {
	assert.deepEqual(ours.flatMap((part) => part.nodes ?? []).filter((name) => !nodes.has(name)), []);
	for (const part of ours) if (part.nodes) for (const motion of part.motion ?? []) if (motion.joint !== 'flex') assert.ok(nodesOf(motion).length, motion.id);
});

test('a right-hand nut comes off outward, and takes one pitch per turn', () => {
	const { turn, slide } = poseOf({ 'wheel-nut-screw/wheel-nut-front-1': 360 })['wheel-nut-front-1'];
	assert.equal(turn, 360);
	near(slide[0] * 1000, 1.5, 1e-9);
	for (const motion of motions().values()) if (motion.joint === 'screw' && motion.pitch_mm?.value) assert.ok(motion.pitch_mm.value > 0, `${motion.id}: no left-hand threads here`);
});

test('the disc comes off after wheel, caliper, pads, and bracket', () => {
	const { gone, out } = takenOff(['rear-brake-disc']);
	for (const id of ['wheel-summer', 'rear-caliper', 'rear-brake-pad', 'rear-caliper-bracket', 'rear-caliper-bolt', 'rear-bracket-bolt']) for (const node of parts().get(id).nodes) assert.ok(gone.includes(node), node);
	assert.ok(out['rear-brake-disc'][0] > 0);
});

test('the right side mirrors what the catalog has twice, and turns around what is the same part', () => {
	// Enough of three.js for right.mjs.
	const thing = (name, extras = {}, children = []) => ({
		name, userData: extras, children, position: { x: 1 }, scale: { x: 1, z: 1 },
		traverse(work) { work(this); this.children.forEach((child) => child.traverse(work)); },
		clone() { return thing(name, extras, children.map((child) => child.clone())); }
	});
	const left = thing('front-left', {}, [thing('mount-front-hub', { same: true }), thing('front-caliper')]);
	const added = [];
	left.parent = { add: (node) => added.push(node) };
	addRight({ getObjectByName: () => left }, ['front-left']);
	const [right] = added;
	assert.deepEqual([right.name, right.position.x, right.scale.x], ['front-right', -1, -1]);
	assert.deepEqual(right.children.map(({ name, scale }) => [name, scale.z]), [['mount-front-hub@right', -1], ['front-caliper@right', 1]]);
	for (const corner of ['front', 'rear']) assert.equal(nodes.get(`mount-${corner}-hub`).getExtras().same, true);
});

test('a corner stays light enough for a phone', () => {
	assert.ok(statSync(file).size < 1200 * 1024);
	for (const corner of ['front', 'rear']) {
		let [triangles, draws] = [0, 0];
		const walk = (node) => {
			if (node.getName() === `wheel-winter-${corner}`) return;
			for (const one of node.getMesh()?.listPrimitives() ?? []) [triangles, draws] = [triangles + one.getIndices().getCount() / 3, draws + 1];
			node.listChildren().forEach(walk);
		};
		walk(nodes.get(`${corner}-left`));
		assert.ok(triangles < 55_000 && draws < 150, `${corner}: ${triangles} triangles, ${draws} draws`);
	}
});
