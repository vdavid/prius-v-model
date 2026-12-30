import assert from 'node:assert/strict';
import { test } from 'node:test';
import { broken, couplings, crankSlider, follow, lookUp } from './couplings.mjs';
import { onPath, place } from './motions.mjs';

const near = (value, wanted, off = 1e-6) => assert.ok(Math.abs(value - wanted) <= off, `${value} is not ${wanted} +- ${off}`);
const fact = (value) => ({ value });
const gears = [
	{ id: 'split', type: 'planetary', sun: 'sun', ring: 'ring', carrier: 'carrier', planet: 'planet', sun_teeth: fact(30), ring_teeth: fact(78), planet_teeth: fact(23) },
	{ id: 'axle', type: 'linear', input: 'ring', output: 'case', ratio: fact(0.25) },
	{ id: 'halves', type: 'differential', left: 'left', right: 'right', carrier: 'case', planet: 'small', side_teeth: fact(14), planet_teeth: fact(10) }
];

test('two known shafts of a planetary gear set the third, whichever they are', () => {
	near(follow({ sun: 100, ring: 10 }, { all: gears }).carrier, (30 * 100 + 78 * 10) / 108);
	near(follow({ sun: 100, carrier: 35 }, { all: gears }).ring, (108 * 35 - 3000) / 78);
	near(follow({ carrier: 1500, ring: 0 }, { all: gears }).sun, 5400);
});

test('speeds go backward from the wheels, and in a bend the wheels differ', () => {
	const bend = follow({ left: 90, right: 110, carrier: 0 }, { all: gears, speeds: true });
	near(bend.case, 100);
	near(bend.ring, 400);
	near(bend.sun, -1040);
	near(bend.small, -14);
	assert.deepEqual(broken(bend, { all: gears, speeds: true }), []);
});

test('what nobody says: straight ahead, a car that stands, an engine that is off', () => {
	const pushed = follow({ ring: 40 }, { all: gears });
	assert.deepEqual([pushed.carrier, pushed.left, pushed.right], [0, 10, 10]);
	assert.equal(follow({ carrier: 108 }, { all: gears }).ring, 0);
	for (const one of ['left', 'right']) near(follow({ [one]: 10 }, { all: gears }).ring, 40);
});

test("in the car's own list, either front wheel drives everything up to both motors, and in a bend each has its own speed", () => {
	const speeds = true;
	for (const wheel of ['front-hub-turn', 'front-hub-turn@right']) {
		const now = follow({ [wheel]: 420 }, { speeds });
		for (const id of ['front-hub-turn', 'front-hub-turn@right', 'side-gear-right-turn', 'drive-shaft-right-spin', 'differential-turn']) near(now[id], 420);
		// Toyota's 3.703 from the ring gear, and 2.636 more to the motor, backward.
		near(now['ring-gear-turn'], 420 * 3.703, 2);
		near(now['motor-sun-turn'], -420 * 3.703 * 2.636, 5);
	}
	const bend = follow({ 'front-hub-turn': 400, 'front-hub-turn@right': 440 }, { speeds });
	near(bend['differential-turn'], 420);
	near(bend['drive-shaft-right-spin'], 440);
	assert.deepEqual(broken(bend, { speeds, all: couplings() }), []);
});

test('a piston beside the crank keeps its rod as long as it is', () => {
	const one = { crank_radius: fact(44), rod_length: fact(146), crank_offset: fact(8), phase: fact(180) };
	for (let by = 0; by < 360; by += 15) {
		const a = ((by + 180) * Math.PI) / 180;
		const rest = Math.sqrt(146 ** 2 - 64) - 44;
		const { slide, rod } = crankSlider(one, by);
		const lean = Math.asin(-(44 * Math.sin(Math.PI) - 8) / 146) + (rod * Math.PI) / 180;
		// From the piston's pin, the rod's big end is where the crank's pin is.
		near(rest + slide - 146 * Math.cos(lean), 44 * Math.cos(a), 1e-6);
		near(8 - 146 * Math.sin(lean), 44 * Math.sin(a), 1e-6);
	}
});

test('a table can start over, shift, add a joint, and borrow its points', () => {
	const cam = { id: 'cam', type: 'table', input: 'shaft', output: 'valve', plus: 'shift', every: fact(360), phase: fact(90), points: fact([[0, 0], [100, 0], [120, 8], [140, 0], [360, 0]]) };
	near(lookUp(cam, 30), 8);
	near(lookUp(cam, 30 - 720), 8);
	near(follow({ shaft: 20, shift: 5 }, { all: [cam] }).valve, 6);
	near(follow({ shaft: 20 }, { all: [cam] }).valve, 4);
});

test('a chain link stays on its line and points at the next one', () => {
	const square = fact([[0, 0, 0], [0, 40, 0], [0, 40, 40], [0, 0, 40]]);
	const chain = { id: 'chain', joint: 'path', axis: fact([1, 0, 0]), path: square, pitch_mm: fact(8) };
	assert.deepEqual(onPath(square, 50), [0, 40, 10]);
	assert.deepEqual(onPath(square, -10), [0, 0, 10]);
	const { turn, slide } = place(chain, 40, 1);
	near(turn, 90);
	slide.forEach((value, k) => near(value, [0, 0.032, 0.008][k]));
});

test('a grid has two inputs, and the right side sees a shared one mirrored', () => {
	const steer = { id: 'steer', type: 'grid', inputs: ['rack', 'arm'], output: 'wheel', mirror: { rack: -1 }, points: fact({ a: [-10, 0, 10], b: [0, 5], out: [[30, 32], [0, 1], [-40, -42]] }) };
	const now = follow({ rack: 5, arm: 5 }, { all: [steer] });
	near(now.wheel, -20.5);
	near(now['wheel@right'], 16.5);
	near(follow({ rack: 5 }, { all: [steer] }).wheel, -20);
	// Each wheel goes over its own bump.
	const bump = follow({ rack: 0, arm: 5, 'arm@right': 0 }, { all: [steer] });
	assert.deepEqual([bump.wheel, bump['wheel@right']], [1, 0]);
});

test('the middle of a twisting beam turns by the mean of its ends', () => {
	const beam = { id: 'beam', type: 'mean', inputs: ['arm', 'arm@right'], output: 'middle' };
	near(follow({ arm: 6, 'arm@right': -2 }, { all: [beam] }).middle, 2);
	near(follow({ arm: 6 }, { all: [beam] }).middle, 6);
});

test('one door moves only what hangs on that door', () => {
	const values = follow({ 'front-door-turn/front-door-left': 58 });
	assert.ok(values['front-door-check-strap-turn/front-door-check-strap-left'] > 10);
	assert.ok(values['front-door-lock-fork-turn/front-door-lock-fork-left'] > 50);
	assert.equal(values['front-door-check-strap-turn'], undefined);
	assert.ok(!Object.keys(values).some((id) => id.includes('right')));
});
