/** The drive without its picture: road, land, hits, power, and a car that a script drives. */
import { describe, expect, test } from 'vitest';
import { Driving, FLAT } from './driving';
import { Game } from './game';
import { touch, type Box } from './hits';
import { forest, plot } from './land';
import type { Word } from './patrol';
import { Pilot } from './pilot';
import { Hybrid } from './power';
import { REAL } from './real';
import { hardness, Road } from './road';
import { TUNE } from './tune';

const STEP = 1 / 120;
const G = 9.81;

describe('the road', () => {
	test('goes on without a jump, never crosses itself, and is never too steep', () => {
		for (const seed of [1, 2, 3]) {
			const road = new Road(seed);
			let last = road.at(0);
			for (let s = 2; s < 30000; s += 2) {
				const now = road.at(s);
				expect(Math.hypot(now.x - last.x, now.z - last.z)).toBeCloseTo(2, 1);
				expect(now.z).toBeGreaterThan(last.z);
				expect(Math.abs(now.heading)).toBeLessThan(1.1);
				expect(Math.abs(now.y - last.y) / 2).toBeLessThan(0.14);
				last = now;
			}
		}
	});
	test('its bends get tighter, as far as they should', () => {
		const road = new Road(4);
		road.reach(40000);
		const [soft, tight] = TUNE.others.bend;
		const early = road.bends.filter(({ to }) => to < 1500).map(({ radius }) => radius);
		expect(Math.min(...early)).toBeGreaterThan(tight + (soft - tight) * 0.8);
		expect(Math.min(...road.bends.map(({ radius }) => radius))).toBeGreaterThanOrEqual(
			tight - 0.01
		);
		expect(Math.min(...road.bends.map(({ radius }) => radius))).toBeLessThan(tight * 1.3);
		expect(hardness(0)).toBe(0);
	});
	test('a place finds its spot on the road', () => {
		const road = new Road(5);
		for (let s = 20; s < 12000; s += 37)
			for (const d of [-20, -4, 0, 1.85, 9, 30]) {
				const { x, z } = road.place(s, d);
				const found = road.find(x, z);
				expect(found.s).toBeCloseTo(s, 0);
				expect(found.d).toBeCloseTo(d, 1);
			}
	});
	test('no tree and no house stands on it', () => {
		const road = new Road(6);
		let trees = 0;
		for (let s = 0; s < 6000; s += 80) {
			const { x, z } = road.at(s);
			const { trees: here, yards } = plot(road, Math.floor(x / 80), Math.floor(z / 80));
			trees += here.length;
			for (const one of here)
				expect(Math.abs(road.find(one.x, one.z).d)).toBeGreaterThan(one.stout ? 8 : 6);
			for (const one of yards) expect(Math.abs(road.find(one.x, one.z).d)).toBeGreaterThan(18);
		}
		expect(trees).toBeGreaterThan(1000);
		expect(forest(10, 20)).toBe(forest(10, 20));
	});
});

describe('hits', () => {
	const box = (x: number, z: number, heading = 0, long = 2.3, wide = 0.9): Box => ({
		x,
		z,
		heading,
		long,
		wide
	});
	test('boxes touch only when they do', () => {
		expect(touch(box(0, 0), box(1.7, 0))).toBe(true);
		expect(touch(box(0, 0), box(1.9, 0))).toBe(false);
		expect(touch(box(0, 0), box(0, 4.5))).toBe(true);
		expect(touch(box(0, 0), box(0, 4.7))).toBe(false);
		// Across: the other's length counts sideways.
		expect(touch(box(0, 0), box(3.1, 0, Math.PI / 2))).toBe(true);
		expect(touch(box(0, 0), box(3.3, 0, Math.PI / 2))).toBe(false);
		// Two corners that miss each other, though their circles don't.
		expect(touch(box(0, 0), box(2.6, 2.6, -Math.PI / 4))).toBe(false);
	});
});

describe('the hybrid drive', () => {
	const run = (kmh: number, want: number, slow = 0, seconds = 8, charge = 0.6) => {
		const drive = new Hybrid();
		drive.charge = charge;
		for (let t = 0; t < seconds; t += STEP) drive.step(STEP, kmh, want, slow);
		return drive;
	};
	test('what goes in comes out', () => {
		for (const [kmh, want] of [
			[30, 6],
			[50, 15],
			[60, 45],
			[100, 20],
			[120, 88]
		]) {
			const { engine, battery, wheels } = run(kmh, want).flow;
			expect((engine + battery) * REAL.gears).toBeCloseTo(wheels);
			expect(engine).toBeLessThanOrEqual(REAL.engine);
			expect(engine + battery).toBeLessThanOrEqual(REAL.system + 0.01);
		}
	});
	test('slow and gentle is electric, and burns nothing', () => {
		const drive = run(40, 8);
		expect(drive.flow.mode).toBe('electric');
		expect(drive.flow.turns).toBe(false);
		expect(drive.fuel).toBe(0);
		expect(drive.charge).toBeLessThan(0.6);
	});
	test('the engine joins for more, and always above about 70 km/h', () => {
		expect(run(50, 40).flow.engine).toBeGreaterThan(20);
		expect(run(80, 9).flow.engine).toBeGreaterThan(5);
		expect(run(60, 88).flow.mode).toBe('both');
	});
	test('rolling at speed, it turns without fuel', () => {
		const drive = new Hybrid();
		for (let t = 0; t < 5; t += STEP) drive.step(STEP, 90, 0, 0);
		expect(drive.flow.turns).toBe(true);
		expect(drive.fuel).toBe(0);
	});
	test('braking charges the battery, and the discs take the rest', () => {
		const soft = run(60, 0, 15, 4);
		expect(soft.charge).toBeGreaterThan(0.6);
		expect(soft.flow.discs).toBeCloseTo(0);
		const { battery, discs } = run(100, 0, 120, 1).flow;
		expect(battery).toBeCloseTo(-25);
		expect(-battery / REAL.gears + discs).toBeCloseTo(120);
		expect(run(60, 0, 15, 4, 0.8).flow.battery).toBeGreaterThan(-0.5);
	});
	test('a low battery starts the engine, and gets charged', () => {
		const drive = run(30, 5, 0, 20, 0.4);
		expect(drive.flow.mode).toBe('charging');
		expect(drive.charge).toBeGreaterThan(0.4);
	});
});

describe('the car', () => {
	const drive = (car: Driving, seconds: number, gas = 0, brake = 0, steer = 0) => {
		for (let t = 0; t < seconds; t += STEP) car.step(STEP, { gas, brake, steer }, FLAT);
		return car;
	};
	test('gets to 100 km/h in about 11 s, and to 165 but no faster', () => {
		const car = new Driving();
		let t = 0;
		for (; car.kmh < 100 && t < 30; t += STEP) car.step(STEP, { gas: 1, brake: 0, steer: 0 }, FLAT);
		expect(t).toBeGreaterThan(9.5);
		expect(t).toBeLessThan(13);
		expect(drive(car, 90, 1).kmh).toBeGreaterThan(158);
		expect(car.kmh).toBeLessThanOrEqual(165.5);
	});
	test('turns around within its real circle, about 11 m from curb to curb', () => {
		const car = new Driving();
		car.speed = 1.5;
		let [low, high] = [0, 0];
		for (let t = 0; t < 40; t += STEP) {
			car.step(STEP, { gas: car.speed < 1.5 ? 0.1 : 0, brake: 0, steer: 1 }, FLAT);
			if (t < 5) continue;
			if (t < 5 + STEP) [low, high] = [car.x, car.x];
			[low, high] = [Math.min(low, car.x), Math.max(high, car.x)];
		}
		const outer = Math.hypot((high - low) / 2 + REAL.track / 2, REAL.wheelbase);
		expect(outer).toBeGreaterThan(5);
		expect(outer).toBeLessThan(5.9);
	});
	test('tires hold only so much, and it stops as fast as they allow', () => {
		const car = new Driving();
		car.speed = 100 / 3.6;
		for (let t = 0; t < 2; t += STEP) {
			car.step(STEP, { gas: 0.3, brake: 0, steer: 1 }, { ...FLAT, curve: 0.05 });
			expect(Math.abs(car.side)).toBeLessThan(TUNE.grip * G * 1.02);
		}
		const other = new Driving();
		other.speed = 80 / 3.6;
		drive(other, 6, 0, 1);
		expect(other.speed).toBe(0);
		expect(other.z).toBeGreaterThan(30);
		expect(other.z).toBeLessThan(42);
	});
	test('leans out of a bend, dips when braking, and backs up slowly', () => {
		const car = new Driving();
		car.speed = 15;
		drive(car, 1, 0.2, 0, 1);
		expect(car.side).toBeGreaterThan(2);
		expect(car.lean).toBeGreaterThan(0.01);
		drive(car, 0.6, 0, 1);
		expect(car.dip).toBeLessThan(-0.01);
		// Held down, the pedal only holds the car. Pressed once more, it's for backward.
		expect(drive(car, 8, 0, 1).speed).toBe(0);
		drive(car, 0.1);
		drive(car, 8, 0, 1);
		expect(car.backward).toBe(true);
		expect(car.speed).toBeLessThan(-1);
		expect(car.kmh).toBeLessThan(15);
	});
	test('steady at 90, it takes what such a car takes', () => {
		const car = new Driving();
		car.speed = 25;
		drive(car, 30, 0.12);
		const [fuel, z] = [car.hybrid.fuel, car.z];
		for (let t = 0; t < 120; t += STEP)
			car.step(STEP, { gas: car.kmh < 90 ? 0.2 : 0.02, brake: 0, steer: 0 }, FLAT);
		const uses = ((car.hybrid.fuel - fuel) / (car.z - z)) * 1e5;
		expect(uses).toBeGreaterThan(3.4);
		expect(uses).toBeLessThan(5.4);
	});
});

describe('the game', () => {
	const play = (seed: number, seconds: number, pilot = new Pilot()) => {
		const game = new Game(seed);
		for (let t = 0; t < seconds && game.phase !== 'over'; t += STEP)
			game.step(STEP, pilot.drive(game));
		return game;
	};
	test('waits until someone drives', () => {
		const game = new Game(1);
		for (let k = 0; k < 500; k++) game.step(STEP, { gas: 0, brake: 0, steer: 0 });
		expect(game.phase).toBe('ready');
		expect(game.distance).toBe(0);
	});
	test('a careful driver gets far, so every way through is fair', () => {
		const ends = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map((seed) => {
			const game = play(seed, 420);
			return {
				seed,
				km: +(game.distance / 1000).toFixed(1),
				end: game.end,
				uses: game.uses?.toFixed(1)
			};
		});
		expect(ends.filter(({ end }) => end)).toEqual([]);
		for (const { km } of ends) expect(km).toBeGreaterThan(5);
	});
	/** Drives until the police say that, and gives the game. */
	const until = (what: Word['what'], pilot: (game: Game) => Pilot, seeds = 12) => {
		for (let seed = 1; seed <= seeds; seed++) {
			const game = new Game(seed);
			for (let t = 0; t < 300 && !game.end; t += STEP) {
				game.step(STEP, pilot(game).drive(game));
				if (game.patrol.word?.what === what) return game;
			}
		}
		throw new Error(`The police never said ${what}`);
	};
	test('the police stop who drives much too fast, have a word, and let go', () => {
		const [calm, fast] = [new Pilot(), new Pilot(112)];
		const game = until('stop', ({ things, s }) =>
			things.some((one) => one.kind === 'police' && !one.wish && one.s > s - 5 && one.s < s + 130)
				? fast
				: calm
		);
		const { kmh, limit } = game.patrol.word!;
		expect(kmh).toBeGreaterThan(limit + 14);
		for (let t = 0; t < 40 && game.patrol.word?.what !== 'talk'; t += STEP)
			game.step(STEP, { gas: 0, brake: game.car.speed > 0.05 ? 0.5 : 0, steer: 0 });
		expect(game.patrol.word?.what).toBe('talk');
		expect(game.end).toBeUndefined();
		for (let t = 0; t < 40; t += STEP) game.step(STEP, calm.drive(game));
		expect(game.patrol.word).toBeUndefined();
		expect(game.end).toBeUndefined();
		expect(game.distance).toBeGreaterThan(0);
	});
	test('those in a hurry pass who keeps right, without touching anybody', () => {
		const pilot = new Pilot();
		const game = until('pass', () => pilot);
		const one = game.things.find(({ blue }) => blue)!;
		expect(one.s).toBeLessThan(game.s);
		for (let t = 0; t < 120 && one.s < game.s + 40; t += STEP) game.step(STEP, pilot.drive(game));
		expect(one.s).toBeGreaterThan(game.s + 39);
		expect(game.end).toBeUndefined();
	});
	test('driving straight on ends in the woods, with a soft stop', () => {
		const game = new Game(2);
		for (let t = 0; t < 200 && game.phase !== 'over'; t += STEP)
			game.step(STEP, { gas: 0.7, brake: 0, steer: 0.4 });
		expect(game.phase).toBe('over');
		expect(game.end).toBeDefined();
		expect(game.car.speed).toBeLessThan(1);
	});
	test('snow slows the car', () => {
		const [on, off] = [FLAT, { ...FLAT, snow: 1 }].map((ground) => {
			const car = new Driving();
			car.speed = 20;
			for (let t = 0; t < 1.5; t += STEP) car.step(STEP, { gas: 0, brake: 0, steer: 0 }, ground);
			return car.speed;
		});
		expect(off).toBeLessThan(on - 2.5);
	});
});
