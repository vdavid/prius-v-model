import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { nodesOf, parts, takenOff } from '../../blender/motions.mjs';
import LAYOUT from './layout.json' with { type: 'json' };
import { ARMS, own, surface } from './blades.mjs';
import { scene } from '../../blender/scene.mjs';
import { angles, pins, span, STEPS } from './linkage.mjs';

const file = join(import.meta.dirname, 'spark-plug-area.glb');
const { nodes, bounds, size } = await open(file);
const read = (name) => JSON.parse(readFileSync(join(import.meta.dirname, '../../parts', name), 'utf8'));
const near = (value, wanted, off) => assert.ok(Math.abs(value - wanted) <= off, `${value} is not ${wanted} +- ${off}`);
const place = (name) => nodes.get(name).getWorldTranslation().map((value) => value * 1000);
const gap = (p, q) => Math.hypot(...p.map((value, k) => value - q[k]));
const LISTS = { 'engine.json': ['spark-plug-area', 'cylinder-head'], 'body.json': ['cowl'], 'wipers-and-washers.json': ['front-wipers'] };
/** In the same lists, but drawn in glass and washer-lines. What engine-core and engine-outside have is left out by their files. */
const engine = await Promise.all(['engine-core', 'engine-outside'].map((name) => open(join(import.meta.dirname, `../${name}/${name}.glb`))));
const inEngine = (names) => names.every((name) => engine.some((file) => file.nodes.has(name)));
const ELSEWHERE = ['cylinder-head-casting', 'head-gasket', 'cylinder-head-bolt', 'camshaft-housing', 'windshield', 'windshield-molding', 'rear-window-glue', 'rain-sensor', 'rain-sensor-cover', 'rain-sensor-tape', 'windshield-stop'];
const ours = Object.entries(LISTS).flatMap(([name, ids]) => read(name).assemblies.filter(({ id }) => ids.includes(id)).flatMap((one) => one.parts)).filter((part) => !inEngine(part.nodes ?? []));

test('the cylinders are 87.5 mm apart, and their plugs lean to the rear at the top, more than the engine', () => {
	for (const k of [1, 2, 3]) near(gap(place(`cylinder-${k}`), place(`cylinder-${k + 1}`)), 87.5, 0.05);
	const [low, high] = [place('spark-plug-1'), place('ignition-coil-1')];
	near((Math.atan2(low[2] - high[2], high[1] - low[1]) * 180) / Math.PI, LAYOUT.engine.lean + LAYOUT.engine.wells, 0.05);
	near(low[0], high[0], 0.05);
});

test('what moves has its origin on its axis, and none is slanted within its mount', () => {
	assert.deepEqual(badJoints(nodes), []);
	near(gap(place('wiper-spindle-left'), place('wiper-spindle-right')), span, 0.05);
});

test('every node in the parts list is in the file, and every joint has a node', () => {
	assert.deepEqual(ours.filter(({ id }) => !ELSEWHERE.includes(id)).flatMap((part) => part.nodes ?? []).filter((name) => !nodes.has(name)), []);
	for (const part of ours.filter(({ id }) => !ELSEWHERE.includes(id))) for (const motion of part.motion ?? []) assert.ok(nodesOf(motion).every((name) => nodes.has(name)), motion.id);
});

test('the wipers\' bars keep their lengths all the way around, and the list has the same angles', () => {
	const { rest } = pins(0);
	for (let by = 0; by <= 360; by += 7) {
		const { left, crank, rodPin, tieLeft, tieRight } = pins(by);
		near(gap(crank, rodPin), gap(rest.crank, rest.rodPin), 1e-6);
		near(gap(tieLeft, tieRight), gap(rest.tieLeft, rest.tieRight), 1e-6);
		near(gap(left, tieLeft), gap(left, rest.tieLeft), 1e-6);
	}
	const tables = read('couplings.json').filter(({ input, type }) => input === 'wiper-crank-turn' && type === 'table');
	assert.equal(tables.length, 4);
	for (const { output, points } of tables) {
		assert.deepEqual(points.value.map(([by]) => by), STEPS);
		for (const [by, angle] of points.value) near(angle, angles(by)[output], 0.006);
	}
});

test('coils and plugs come out after everything above them, in the order of the job', () => {
	const { gone } = takenOff(['spark-plug']);
	for (const id of ['wiper-arm-left', 'cowl-louver', 'wiper-link', 'cowl-reinforcement', 'cowl-tray', 'cowl-tray-bolt', 'engine-cover', 'ignition-coil', 'ignition-coil-bolt']) for (const node of parts().get(id).nodes) assert.ok(gone.includes(node), node);
	assert.ok(!gone.includes('head-cover'));
});

test('the metal tray hangs over the coils, so it has to go', () => {
	const [tray, coil] = [bounds('cowl-tray'), bounds('ignition-coil-2')];
	assert.ok(tray.min[1] > coil.max[1] && tray.max[2] > coil.min[2] && tray.min[2] < coil.max[2]);
});

test('sizes that someone published are kept', () => {
	near(size('engine-cover')[0], 566, 2);
	const plug = bounds('spark-plug-1');
	assert.ok(plug.max[1] - plug.min[1] > 0.075);
});

test('both blades have their published length, and their lips stay on the glass all the way', async () => {
	const height = await surface();
	const { parts: posed } = await scene(['spark-plug-area'], { wants: (name) => /^wiper-(rubber|blade)-(left|right)-/.test(name) });
	for (const [side, long] of [['left', 700], ['right', 400]]) {
		const ends = posed({}, (name) => name.startsWith(`wiper-blade-${side}-`)).flatMap(({ points }) => { const all = []; for (let i = 0; i < points.length; i += 3) all.push([points[i], points[i + 1], points[i + 2]]); return all; });
		near(Math.max(...ends.map(([x]) => x)) - Math.min(...ends.map(([x]) => x)), long, 18);
		for (const crank of [0, 45, 90, 135, 180, 270]) {
			// The lowest place of the rubber in each piece of 35 mm.
			const low = new Map();
			for (const { points } of posed({ 'wiper-crank-turn': crank }, (name) => name.startsWith(`wiper-rubber-${side}-`))) for (let i = 0; i < points.length; i += 3) {
				const [a, b, c] = own([points[i], points[i + 1], points[i + 2]]), glass = height(a, b), piece = Math.round(Math.hypot(a - ARMS[side].u, b) / 35);
				if (glass !== null) low.set(piece, Math.min(low.get(piece) ?? 99, c - glass));
			}
			const all = [...low.values()].filter((v) => v < 6);
			assert.ok(all.length >= long / 40, `${side} at ${crank}: only ${all.length} pieces of the lip are near the glass`);
			assert.ok(Math.min(...all) > -2 && Math.max(...all) < 2.5, `${side} at ${crank}: ${Math.min(...all).toFixed(1)} to ${Math.max(...all).toFixed(1)} mm over the glass`);
		}
	}
});
