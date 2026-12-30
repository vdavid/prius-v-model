import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { motions, nodesOf, parts, poseOf, takenOff } from '../../blender/motions.mjs';
import { follow } from '../../blender/couplings.mjs';
import { TOUCH, couplings } from './press.mjs';
import { addRight } from './right.mjs';

const file = join(import.meta.dirname, 'brakes-and-wheels.glb');
const { nodes, bounds, size } = await open(file);
const near = (value, wanted, off) => assert.ok(Math.abs(value - wanted) <= off, `${value} is not ${wanted} +- ${off}`);
const ours = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/brakes-and-wheels.json'), 'utf8')).assemblies.filter(({ id }) => ['wheels-and-hubs', 'front-brakes', 'rear-brakes', 'parking-brake'].includes(id)).flatMap(({ parts: list = [] }) => list).filter(({ id }) => !/^parking-(brake-cable|brake-rear-wire|cable)/.test(id)); // the cables are in assemblies/brake-lines
const middle = (name, k) => ((bounds(name).min[k] + bounds(name).max[k]) / 2) * 1000;

test('the published sizes are kept', () => {
	for (const [name, across, wide] of [['front-brake-disc', 296, 49.3], ['rear-brake-disc', 290, 53.3], ['tire-summer-front', 653, 208], ['rim-summer-front', 441.4, 181]]) {
		const [thick, , along] = size(name);
		near(along, across, 1);
		near(thick, wide, name.endsWith('disc') ? 0.1 : name.startsWith('r') ? 1 : 2.5);
	}
	// 146.7 mm long, and turned by the 11.3 degrees that the caliper sits above its axle.
	near(size('look-front-brake-pad-outer')[1], 145.4, 0.5);
	for (const [corner, whole] of [['front', 17.5], ['rear', 15.2]]) near(size(`look-${corner}-brake-pad-outer`)[0] + size(`look-${corner}-brake-pad-outer-lining`)[0], whole, 0.3);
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
	for (const name of ['wheel-nut-front-1', 'rear-bracket-bolt-2', 'front-caliper-piston']) {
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

test('a worn lining is thinner by as much as its pad has moved, so it stays off the disc', () => {
	const pose = poseOf({ 'front-brake-pad-outer-slide': -6, 'front-brake-pad-outer-lining-wear': 6 });
	const [low, foot] = [bounds('look-front-brake-pad-outer-lining').min[0], nodes.get('front-brake-pad-outer-lining').getWorldTranslation()[0]];
	const face = foot + pose['front-brake-pad-outer'].slide[0] + (low - foot) * pose['front-brake-pad-outer-lining'].scale[0];
	near(face * 1000, low * 1000, 0.05);
});

test('step on the pedal, and both linings of each wheel touch the disc and go no farther, worn or not', () => {
	const listed = new Map(JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/couplings.json'), 'utf8')).map((one) => [one.id, one]));
	for (const one of couplings()) assert.deepEqual(listed.get(one.id), one, `${one.id}: run press.mjs --write`);
	// The brake pedal's own way is long enough for it, with more than half left for the pressure.
	assert.ok(TOUCH < follow({ 'brake-pedal-turn': 20 })['brake-booster-rod-slide'] / 2);
	for (const corner of ['front', 'rear']) {
		const disc = bounds(`${corner}-brake-disc`);
		// The rim outside the pads' reach is as thick as the disc's friction faces.
		const gap = (values) => {
			const pose = poseOf(Object.fromEntries(Object.entries(follow(values)).filter(([id]) => id.startsWith(`${corner}-brake-pad`))));
			return ['outer', 'inner'].map((side) => {
				const pad = `${corner}-brake-pad-${side}`;
				const { min, max } = bounds(`look-${pad}-lining`);
				const foot = nodes.get(`${pad}-lining`).getWorldTranslation()[0];
				const free = side === 'outer' ? min[0] : max[0];
				const at = (name) => pose[name]?.slide[0] ?? 0;
				const face = foot + at(pad) + at(`${pad}-press`) + (free - foot) * (pose[`${pad}-lining`]?.scale[0] ?? 1);
				const middle = (nodes.get(`${corner}-brake-pad-outer`).getWorldTranslation()[0] + nodes.get(`${corner}-brake-pad-inner`).getWorldTranslation()[0]) / 2;
				return Math.abs(face - middle) * 1000 - (corner === 'front' ? 14 : 6);
			});
		};
		assert.ok(disc.max[0] - disc.min[0] > 0);
		for (const worn of [0, 8]) {
			for (const one of gap({ [`${corner}-piston-slide`]: worn })) near(one, 0.2, 0.06);
			for (const one of gap({ [`${corner}-piston-slide`]: worn, 'brake-pedal-turn': 20 })) near(one, 0, 0.06);
		}
	}
});

test('what comes from the shared library is there', async () => {
	const library = await open(join(import.meta.dirname, '../hardware/hardware.glb'));
	const asked = [...nodes.values()].map((node) => node.getExtras().shape).filter(Boolean);
	assert.equal(asked.length, 10);
	for (const id of asked) assert.ok(library.nodes.has(id), id);
});
