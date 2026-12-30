import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { broken, follow } from '../../blender/couplings.mjs';
import { badJoints, open } from '../../blender/gltf.mjs';
import { nodesOf } from '../../blender/motions.mjs';
import L from './layout.json' with { type: 'json' };

const { nodes, bounds, size } = await open(join(import.meta.dirname, 'transaxle.glb'));
const list = JSON.parse(readFileSync(join(import.meta.dirname, '../../parts/drivetrain.json'), 'utf8')).assemblies.find(({ id }) => id === 'hybrid-gears').parts;
const near = (value, wanted, off) => assert.ok(Math.abs(value - wanted) <= off, `${value} is not ${wanted} +- ${off}`);
const place = (name) => nodes.get(name).getWorldTranslation().map((value) => value * 1000);
const gap = (p, q) => Math.hypot(...[1, 2].map((k) => place(p)[k] - place(q)[k]));
const teeth = L.teeth;

test('every node in the parts list is in the file, every node is in the list, and joints sit on their axes', () => {
	const listed = list.flatMap((part) => part.nodes);
	assert.deepEqual(listed.filter((name) => !nodes.has(name)), []);
	assert.deepEqual([...nodes.keys()].filter((name) => name && name !== 'transaxle' && !name.startsWith('look-') && !listed.includes(name)), []);
	for (const part of list) for (const motion of part.motion ?? []) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
	assert.deepEqual(badJoints(nodes), []);
});

test('the shafts are as far apart as Toyota\'s section shows', () => {
	near(gap('ring-gear', 'counter-gear'), 165, 0.05);
	near(gap('counter-gear', 'differential'), 136, 0.05);
	near(gap('power-split-carrier', 'power-split-planet-1'), L.orbit, 0.05);
	near(gap('reduction-carrier', 'motor-planet-1'), L.motorOrbit, 0.05);
});

test('the planets fit in evenly, as a planetary gear has to be made', () => {
	assert.equal((teeth.sun + teeth.ring) % 4, 0);
	assert.equal((teeth.motorSun + teeth.motorRing) % 5, 0);
	assert.equal(teeth.motorSun + 2 * teeth.motorPlanet, teeth.motorRing);
	assert.equal(teeth.side % 2, 0);
});

test('the list\'s ratios are those of the teeth that are drawn, and all of them give Toyota\'s 3.703', () => {
	const { 'ring-gear-turn': ring, 'motor-sun-turn': motor, 'counter-gear-turn': counter } = follow({ 'differential-turn': 1 }, { speeds: true });
	near(ring, 3.703, 0.001);
	near(motor / ring, -teeth.motorRing / teeth.motorSun, 1e-9);
	near(counter / ring, -teeth.counterDrive / teeth.counterDriven, 1e-9);
});

// A tire of 205/60R16 rolls about 1.98 m per turn.
const wheel = (kmh) => (kmh * 1000) / 60 / 1.98;

test('engine off at 50 km/h: the generator spins backward, and nothing is too fast', () => {
	const now = follow({ 'differential-turn': wheel(50), 'crankshaft-turn': 0 }, { speeds: true });
	near(now['power-split-sun-turn'], -4055, 15);
	near(now['motor-sun-turn'], -4112, 15);
	assert.equal(now['oil-pump-shaft-turn'], 0);
	near(now['side-gear-left-turn'], now['side-gear-right-turn'], 1e-9);
	assert.deepEqual(broken(now, { speeds: true }), []);
});

test('engine at 1,500 rpm while the car stands: only the generator turns, at 5,400', () => {
	const now = follow({ 'crankshaft-turn': 1500, 'differential-turn': 0 }, { speeds: true });
	near(now['power-split-sun-turn'], 5400, 1e-6);
	assert.equal(Math.abs(now['motor-sun-turn']), 0);
	assert.deepEqual(broken(now, { speeds: true }), []);
});

test('at the car\'s top speed of 165 km/h, the motor is just below its limit of 13,900 rpm', () => {
	const now = Math.abs(follow({ 'differential-turn': wheel(165), 'crankshaft-turn': 3000 }, { speeds: true })['motor-sun-turn']);
	assert.ok(now > 13000 && now < 13900, `${now}`);
});

test('in a bend, the outer wheel gets what the inner one loses', () => {
	const now = follow({ 'side-gear-left-turn': 380, 'side-gear-right-turn': 420 }, { speeds: true });
	near(now['differential-turn'], 400, 1e-9);
	near(now['differential-pinion-upper-turn'], -28, 1e-9);
	assert.deepEqual(broken(now, { speeds: true }), []);
});

test('published sizes are kept', () => {
	const diameter = (name) => size(name)[1];
	near(diameter('motor-rotor'), 160.4, 0.2);
	near(diameter('generator-rotor'), 151.3, 0.2);
	const { min } = bounds('transaxle-housing');
	near((bounds('transaxle-rear-cover').max[0] - min[0]) * 1000, 372, 8);
});
