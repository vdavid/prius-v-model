import { expect, test } from 'vitest';
import { washers } from '../../prepare/washers';
import type { Swipe } from './spray';
import { Sweeper } from './sweep';
import { SIDES, TANK, Wash, type Weather } from './wash';

const pack = await washers();
const row = () => {
	let seed = 7;
	return () => (seed = (seed * 16807) % 2147483647) / 2147483647;
};
const NONE: Weather = { front: { film: 0, wet: 0 }, rear: { film: 0, wet: 0 } };
const FILTHY: Weather = { front: { film: 1, wet: 0 }, rear: { film: 1, wet: 0 } };
/** With a made-up wiper that goes over the middle 80% of the glass, there and back. The real blades need the whole car. */
function car() {
	const wash = new Wash(pack, row());
	for (const side of SIDES) {
		const { glass } = wash.panes[side];
		const sweeper = new Sweeper(glass);
		const [wide, long] = glass.n.map((n) => n * glass.step);
		const line = (at: number): Swipe['now'] => {
			const x = glass.x + wide * (0.1 + 0.8 * (1 - Math.abs(2 * at - 1)));
			return [x, glass.z - 50, x, glass.z + long + 50];
		};
		for (let k = 1; k <= 90; k++)
			sweeper.add([{ before: line((k - 1) / 90), now: line(k / 90) }], k / 90);
		wash.panes[side].setSweep(sweeper.sweep);
	}
	return wash;
}
const run = (wash: Wash, seconds: number, weather = NONE) => {
	let sweeps = 0;
	for (let t = 0; t < seconds; t += 1 / 60) {
		const before = SIDES.map((side) => wash.wipers[side].at);
		wash.step(1 / 60, weather);
		SIDES.forEach((side, k) => (sweeps += +(before[k] > wash.wipers[side].at)));
	}
	return sweeps;
};

test('one tap on the washer clears each window where its wiper goes, and the corners stay dirty', () => {
	for (const side of SIDES) {
		const wash = car();
		run(wash, 1.2, FILTHY);
		expect(wash.panes[side].dirt).toBeGreaterThan(0.9);
		wash.press(side);
		run(wash, 0.05);
		wash.release();
		const sweeps = run(wash, 14);
		expect(sweeps, side).toBeGreaterThanOrEqual(3);
		expect(sweeps, side).toBeLessThanOrEqual(6);
		expect(wash.panes[side].dirt, side).toBeLessThan(0.08);
		const { film, glass, sweep } = wash.panes[side];
		const corners = [...film].filter((_, k) => glass.y[k] >= 0 && sweep!.first[k] > 1);
		expect(corners.length).toBeGreaterThan(300);
		expect(corners.reduce((a, b) => a + b) / corners.length, side).toBeGreaterThan(0.85);
		expect(wash.wipers[side].at).toBe(0);
	}
});

test('the water of all three nozzles lands', () => {
	for (const side of SIDES) {
		const wash = car();
		wash.press(side);
		run(wash, 5);
		const starts = new Set(wash.arcs(side).map(({ from }) => from.join()));
		expect(starts.size).toBe(side === 'front' ? 2 : 1);
		expect(wash.arcs(side).length).toBeGreaterThan(130);
	}
});

test('the tank empties by what the pumps take, and then nothing comes any more', () => {
	const wash = car();
	wash.press('front');
	run(wash, 5);
	wash.release();
	run(wash, 5);
	expect(wash.used).toBeGreaterThan(60);
	expect(wash.used).toBeLessThan(200);
	wash.used = TANK;
	wash.press('front');
	wash.step(1 / 60, NONE);
	expect(wash.sprays).toBeUndefined();
	wash.refill();
	expect(wash.share).toBe(1);
	expect(wash.panes.front.dirt).toBe(0);
});

test('in AUTO they wipe by themselves when it’s wet, and never for dry dirt', () => {
	const wash = car();
	expect(run(wash, 20, { ...NONE, front: { film: 0.01, wet: 0 } })).toBe(0);
	expect(run(wash, 20, { ...NONE, front: { film: 0, wet: 0.05 } })).toBeGreaterThan(3);
	// Choosing it has them wipe once, as in the real car.
	const other = car();
	for (let k = 0; k < 4; k++) other.setLever();
	expect(other.lever).toBe('auto');
	expect(run(other, 5)).toBe(1);
});

test('without water, a wiper smears dirt, and on clean glass it’s told to rest', () => {
	const wash = car();
	run(wash, 1, FILTHY);
	const before = wash.panes.front.dirt;
	wash.setLever('slow');
	run(wash, 3);
	expect(wash.panes.front.dirt).toBeGreaterThan(before * 0.55);
	expect(wash.word).toEqual({ side: 'front', what: 'smears' });
	wash.panes.front.clear();
	run(wash, 6);
	expect(wash.word).toEqual({ side: 'front', what: 'dry' });
	wash.setLever('off');
	run(wash, 8);
	expect(wash.word).toBeUndefined();
	expect(wash.wipers.front.at).toBe(0);
});

test('it’s cheap: a second with both wipers takes a few milliseconds', () => {
	const wash = car();
	wash.setLever('fast');
	wash.setRear('on');
	run(wash, 1);
	const begin = performance.now();
	run(wash, 10, { front: { film: 0.001, wet: 0.05 }, rear: { film: 0.001, wet: 0.02 } });
	const took = (performance.now() - begin) / 600;
	console.log('ms a picture while both wipe', took.toFixed(3));
	expect(took).toBeLessThan(1.5);
});
