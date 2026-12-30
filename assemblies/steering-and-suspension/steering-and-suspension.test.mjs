import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { follow } from '../../blender/couplings.mjs';
import { badJoints, open } from '../../blender/gltf.mjs';
import { motions, nodesOf, parts, poseOf } from '../../blender/motions.mjs';
import { ARM, P, REACH, ROD, LINK, add, ballAt, corner, couplings, long, onKnuckle, sub, turn } from './linkage.mjs';

const { nodes } = await open(join(import.meta.dirname, 'steering-and-suspension.glb'));
const near = (value, wanted, off, what = '') => assert.ok(Math.abs(value - wanted) <= off, `${what} ${value} is not ${wanted} +- ${off}`);
const joins = JSON.parse(readFileSync(join(import.meta.dirname, 'joins.json'), 'utf8'));
const at = (name) => nodes.get(name).getWorldTranslation().map((value) => value * 1000);
const ours = [...parts().values()].filter(({ parent }) => ['front-suspension', 'steering-gear', 'steering-column', 'rear-suspension', 'subframes-and-under-cover', 'drive-shafts'].includes(parent));

/** Where a place at rest (mm) that hangs on `name` goes, by the poses that apps use: up the tree, joint by joint. */
function carried(name, place, pose) {
	const multiply = (a, b) => Array.from({ length: 16 }, (_, i) => [0, 1, 2, 3].reduce((sum, k) => sum + a[k * 4 + (i % 4)] * b[(i >> 2) * 4 + k], 0));
	const local = (node) => {
		const { turn: by = 0, about = [1, 0, 0], slide = [0, 0, 0] } = pose[node.getName()] ?? {};
		const columns = [[1, 0, 0], [0, 1, 0], [0, 0, 1]].map((axis) => turn(axis, about, by));
		return multiply(node.getMatrix(), [...columns.flatMap((column) => [...column, 0]), ...slide, 1]);
	};
	const chain = [];
	for (let node = nodes.get(name); node; node = node.getParentNode()) chain.unshift(node);
	const now = chain.map(local).reduce(multiply);
	// The place in the node's own axes, at rest.
	const m = nodes.get(name).getWorldMatrix();
	const d = place.map((value, k) => value / 1000 - m[12 + k]);
	const own = [0, 1, 2].map((k) => d[0] * m[k * 4] + d[1] * m[k * 4 + 1] + d[2] * m[k * 4 + 2]);
	return [0, 1, 2].map((k) => (own[0] * now[k] + own[1] * now[4 + k] + own[2] * now[8 + k] + now[12 + k]) * 1000);
}
const poseAt = (joints) => {
	const all = motions();
	return poseOf(Object.fromEntries(Object.entries(follow(joints)).filter(([id]) => !id.endsWith('@right') && nodesOf(all.get(id) ?? {}).some((node) => nodes.has(node)))), all);
};

test('what the pivots give agrees with published numbers that nobody put in', () => {
	// The rack's travel comes from the published turns and ratio, so both wheels' mean says nothing. How it's split between them does,
	// and so do the turning circle and the ratio near the middle. Caster isn't here: it went into the pivots.
	const [inside, outside] = [corner(-REACH.rack, 0).steer, -corner(REACH.rack, 0).steer];
	near(inside, 41, 3, 'inside, from the turning circle');
	near(outside, 30, 3, 'outside, from the turning circle');
	// Toyota: 5.5 m. As if all wheels rolled around one point, by the outer front tire.
	near(2.78 / Math.sin((outside * Math.PI) / 180), 5.5, 0.4, 'turning radius');
	// Toyota: 16.5. Ours is 18, which is known and in CLAUDE.md.
	const step = REACH.rack / 50;
	const wheelPerRack = (3.31 * 360) / (2 * REACH.rack);
	near((2 * step * wheelPerRack) / (corner(-step, 0).steer - corner(step, 0).steer), 16.5, 2, 'ratio near the middle');
	// The link's length by its maker.
	near(LINK, 360, 1, 'link');
	// The wheel hardly steers when it goes up and down: what a tie rod's place is chosen for in any car.
	for (const swing of REACH.swing) near(corner(0, swing).steer, corner(0, 0).steer, 0.6, 'bump steer');
});

test('the parts list has what the pivots give', () => {
	const listed = new Map(JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/couplings.json'), 'utf8')).map((one) => [one.id, one]));
	for (const one of couplings()) assert.deepEqual(listed.get(one.id), one, `${one.id}: run linkage.mjs --write`);
});

test('turn the steering wheel, and all joints stay together', () => {
	for (const wheel of [-595.8, -300, 0, 210, 595.8]) for (const swing of [REACH.swing[0], 0, 5, REACH.swing[1]]) {
		const values = { 'steering-wheel-turn': wheel, 'front-lower-arm-swing': swing };
		const pose = poseAt(values);
		const where = `at ${wheel}, ${swing.toFixed(1)}:`;
		const [ball, arm] = [carried('front-knuckle', P.ball, pose), carried('front-lower-arm', P.ball, pose)];
		near(long(sub(ball, arm)), 0, 0.5, `${where} ball joint`);
		near(long(sub(arm, ballAt(swing))), 0, 0.3, `${where} arm`);
		near(long(sub(carried('front-knuckle', P.rodEnd, pose), carried('front-tie-rod', P.rodEnd, pose))), 0, 0.5, `${where} tie rod`);
		near(long(sub(carried('front-tie-rod', P.rodEnd, pose), carried('front-tie-rod', P.rackEnd, pose))), ROD, 0.01, `${where} rod's length`);
		near(long(sub(carried('front-strut', P.linkTop, pose), carried('front-stabilizer-link', P.linkTop, pose))), 0, 0.7, `${where} stabilizer link`);
		for (const side of ['left', 'right']) near(long(sub(carried('front-knuckle', P.shaftOuter, pose), carried(`drive-shaft-${side}`, P.shaftOuter, pose))), 0, 0.5, `${where} ${side} drive shaft`);
	}
	for (const swing of [REACH.beam[0], 3, REACH.beam[1]]) {
		const pose = poseAt({ 'rear-axle-arm-swing': swing });
		near(long(sub(carried('rear-axle-arm', P.damperLow, pose), carried('rear-damper', P.damperLow, pose))), 0, 0.3, `beam at ${swing}: damper`);
	}
});

test('a turn to the left steers both wheels to the left, the inner one more', () => {
	const values = follow({ 'steering-wheel-turn': 595.8 });
	near(values['steering-rack-slide'], -73.8, 0.2);
	near(values['steering-rack-end-slide'], -73.8, 0.2);
	near(values['steering-rack-end-slide@right'], 73.8, 0.2);
	assert.ok(values['front-strut-turn'] > 0 && values['front-strut-turn@right'] < 0 && values['front-strut-turn'] > -values['front-strut-turn@right']);
	const [, , front] = sub(onKnuckle(corner(-REACH.rack, 0).strut, [0, 0, 1], true), [0, 0, 0]);
	assert.ok(front > 0.7);
});

test('one wheel can go up while the other hangs', () => {
	const values = follow({ 'front-lower-arm-swing': 11, 'front-lower-arm-swing@right': -9, 'rear-axle-arm-swing': 10, 'rear-axle-arm-swing@right': -4 });
	assert.ok(values['front-strut-slide'] > 60 && values['front-strut-slide@right'] < -50);
	near(values['rear-axle-middle-turn'], 3, 1e-9);
});

test('what moves has its origin on its pivot', () => {
	assert.deepEqual(badJoints(nodes).filter((name) => !name.startsWith('mount-')), []);
	for (const [name, place] of [['front-lower-arm', P.armFront], ['front-strut-turn', P.strutTop], ['steering-rack-end', P.rackEnd], ['front-stabilizer-bar', P.barAxis], ['front-stabilizer-link', P.linkLow], ['drive-shaft-left-plunge', P.shaftInner.left], ['drive-shaft-left-outer', P.shaftOuter], ['rear-axle-arm', P.beamBush], ['rear-damper-swing', P.damperHigh], ['steering-wheel', P.steeringWheel]]) near(long(sub(at(name), place)), 0, 0.1, name);
	near(long(sub(add(P.armRear, ARM, long(sub(P.armFront, P.armRear))), P.armFront)), 0, 1e-6);
});

test('springs, boots, and the beam hang on both their ends', () => {
	for (const part of ours) for (const motion of part.motion ?? []) if (motion.joint === 'flex') {
		const skin = nodes.get(motion.node).getSkin();
		assert.equal(skin?.listJoints().length, 2, motion.node);
	}
});

test('every node in the parts list is in the file, and what hangs on it finds its place', () => {
	assert.ok(ours.length > 70);
	assert.deepEqual(ours.flatMap((part) => part.nodes ?? []).filter((name) => !nodes.has(name)), []);
	for (const onto of Object.values(joins).flatMap(Object.values)) assert.ok(nodes.has(onto), onto);
});
