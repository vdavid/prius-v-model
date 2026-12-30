/** Flat tires: what they do to the car, what makes them, the spare, and the lamp. */
import { describe, expect, test } from 'vitest';
import { Driving, type Input } from './driving';
import { Game } from './game';
import { REAL } from './real';

const STEP = 1 / 120;
const LEFT = [0, 2];
/** Rolls on at about that speed with its wheel let go. */
const roll = (car: Driving, seconds: number, kmh: number) => {
	for (let t = 0; t < seconds; t += STEP)
		car.step(STEP, { gas: Math.min(Math.max((kmh - car.kmh) * 0.15, 0), 1), brake: 0, steer: 0 });
	return car;
};
const at = (kmh: number) => {
	const car = new Driving();
	car.place(0, 0, 0, 0, kmh / 3.6);
	return car;
};

describe('a flat tire', () => {
	test('pulls the car to its side, and a front one more than a rear one', () => {
		const off = [0, 1, 2, 3].map((k) => {
			const car = at(60);
			car.puncture(k);
			roll(car, 5, 60);
			const { x, z, heading } = car;
			roll(car, 3, 60);
			return (car.x - x) * Math.cos(heading) - (car.z - z) * Math.sin(heading);
		});
		console.log('flat, let go for 3 s at 60', off.map((one) => one.toFixed(2)).join(' '));
		off.forEach((one, k) => expect(Math.sign(one)).toBe(LEFT.includes(k) ? 1 : -1));
		expect(Math.abs(off[0])).toBeGreaterThan(Math.abs(off[2]));
	});
	test('sits lower on that corner, and the spare a little', () => {
		const car = roll(at(0), 1, 0);
		const { y } = car.pose;
		car.puncture(1);
		roll(car, 9, 0);
		expect(car.pose.y).toBeLessThan(y - 0.01);
		// Its left side is higher than its right one.
		expect(car.pose.turn[2]).toBeGreaterThan(0.005);
		car.fit(1);
		roll(car, 3, 0);
		expect(car.pose.y).toBeGreaterThan(y - 0.005);
		expect(car.pose.y).toBeLessThan(y);
	});
	test('takes more petrol, and stops the car later', () => {
		const [whole, flat] = [false, true].map((punctured) => {
			const car = at(60);
			if (punctured) car.puncture(2);
			roll(car, 6, 60);
			const [fuel, rolled] = [car.hybrid.fuel, car.corners[3].rolled];
			roll(car, 60, 60);
			const uses = car.hybrid.fuel - fuel;
			expect(car.corners[3].rolled - rolled).toBeGreaterThan(900);
			const { x, z } = car;
			for (let t = 0; t < 8; t += STEP) car.step(STEP, { gas: 0, brake: 1, steer: 0 });
			return { uses, way: Math.hypot(car.x - x, car.z - z) };
		});
		expect(flat.uses).toBeGreaterThan(whole.uses * 1.3);
		expect(flat.way).toBeGreaterThan(whole.way);
	});
});

describe('punctures in the game', () => {
	const REST: Input = { gas: 0, brake: 0, steer: 0 };
	const STOP: Input = { gas: 0, brake: 0.5, steer: 0 };
	/** On its way at 60 on the start's straight, with nothing near. */
	const begin = () => {
		const game = new Game(5);
		const { x, y, z, heading } = game.road.place(30, -2);
		game.phase = 'driving';
		game.car.place(x, y, z, heading, 60 / 3.6);
		game.s = 30;
		return game;
	};
	const play = (game: Game, seconds: number, input: Input, each?: () => void) => {
		for (let t = 0; t < seconds && game.phase !== 'over'; t += STEP) {
			game.step(STEP, input);
			each?.();
		}
		return game;
	};
	test('the lamp is off at the start, on after a puncture, and off with the spare or in a new run', () => {
		const game = begin();
		expect(game.punctures.lamp).toBe(false);
		play(game, 1, REST);
		expect(game.punctures.lamp).toBe(false);
		game.punctures.puncture(1, 'nails');
		play(game, 5, REST);
		expect(game.punctures.lamp).toBe(true);
		// Nobody changes a wheel on a car that rolls.
		expect(game.punctures.change()).toBe(false);
		play(game, 8, STOP);
		expect(game.punctures.change()).toBe(true);
		const { s } = game;
		play(game, 3, { gas: 1, brake: 0, steer: 0 }, () => {
			if (game.punctures.changing) expect(Math.abs(game.s - s)).toBeLessThan(0.05);
		});
		expect(game.punctures.tire?.doing).toBe('spare');
		expect(game.car.corners[1].spare).toBe(true);
		expect(game.car.backward).toBe(false);
		expect(game.punctures.lamp).toBe(false);
		expect(game.s).toBeGreaterThan(s);
		expect(new Game(5).punctures.lamp).toBe(false);
		// There's no second spare.
		game.punctures.puncture(2, 'nails');
		play(game, 15, REST);
		expect(game.phase).toBe('over');
		expect(game.end).toBe('flat');
		expect(game.hits).toEqual([]);
	});
	test('a hedgehog curls up, punctures the tire that meets it, and walks off unharmed', () => {
		for (const [k, off] of [
			[1, -REAL.track / 2],
			[0, REAL.track / 2]
		]) {
			const game = begin();
			const one = game.punctures.add('hedgehog', 62, game.d + off);
			let nearest = 9;
			let [curled, met] = [0, false];
			const did = new Set<string>();
			play(game, 3.5, REST, () => {
				if (!met && game.punctures.tire) [met, curled] = [true, one.curl];
				did.add(one.doing);
				if (one.doing !== 'rolls' || one.since < 0.1) return;
				for (const { x, z } of game.car.corners)
					nearest = Math.min(nearest, Math.hypot(x - one.x, z - one.z));
			});
			expect(met).toBe(true);
			expect(curled).toBe(1);
			expect(game.punctures.tire).toMatchObject({ wheel: k, by: 'hedgehog', doing: 'flat' });
			expect(nearest).toBeGreaterThan(0.3);
			// It takes a while, and then it goes on its way.
			play(game, 14, STOP, () => did.add(one.doing));
			expect([...did]).toEqual(expect.arrayContaining(['curls', 'rolls', 'sulks', 'leaves']));
			expect(one.curl).toBe(0);
			expect(Math.sign(one.d)).toBe(Math.sign(one.shove.d || one.d));
			// It's only one tire, and nothing that counts as a hit.
			expect(game.car.corners.filter(({ leaks }) => leaks)).toHaveLength(1);
			expect(game.hits).toEqual([]);
			expect(game.phase).toBe('driving');
		}
	});
	test('between the wheels, nothing happens', () => {
		const game = begin();
		game.punctures.add('hedgehog', 60, game.d);
		play(game, 3, REST);
		expect(game.s).toBeGreaterThan(62);
		expect(game.punctures.tire).toBeUndefined();
	});
	test('they stay out of the lanes, now and then along the road', () => {
		let many = 0;
		for (const seed of [1, 2, 3]) {
			const game = new Game(seed);
			const seen = new Set<number>();
			for (let s = 60; s < 9000; s += 100) {
				game.phase = 'driving';
				const { x, y, z, heading } = game.road.place(s, 0);
				game.car.place(x, y, z, heading);
				game.s = s;
				game.step(STEP, REST);
				for (const { id, kind, d } of game.punctures.all) {
					if (kind !== 'hedgehog') continue;
					seen.add(id);
					expect(Math.abs(d)).toBeGreaterThan(3);
				}
			}
			many += seen.size;
		}
		expect(many).toBeGreaterThan(20);
		expect(many).toBeLessThan(65);
	});
});
