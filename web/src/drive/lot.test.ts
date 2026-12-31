/** The preschool's lot and the ground: the same when one leaves as when one arrived, and a way out of every spot that counts as parked. */
import { describe, expect, test } from 'vitest';
import type { Input } from './driving';
import { Game } from './game';
import { Outing } from './outing';
import { leaving, parking } from './parking';
import { Pilot } from './pilot';
import { REAL } from './real';
import { cover } from './surface';

const STEP = 1 / 120;
const SHORT = !!process.env.CI;
const still: Input = { gas: 0, brake: 0, steer: 0 };
const run = (game: Game, seconds: number, input: Input = still) => {
	for (let t = 0; t < seconds; t += STEP) game.step(STEP, input);
};
const lot = ({ things }: Game) =>
	things
		.filter(({ parked }) => parked)
		.map(({ look, box: { x, z, heading } }) => ({
			look,
			x: +x.toFixed(4),
			z: +z.toFixed(4),
			way: +Math.cos(heading).toFixed(4)
		}))
		.sort((a, b) => a.x - b.x || a.z - b.z);
/** Parked at the preschool, that far off its mark and turned, having come from far away as one does. */
function parked(seed: number, ahead = 0, left = 0, turned = 0) {
	const game = new Game(seed, 'there');
	const { s, d } = game.route!.goal;
	game.phase = 'driving';
	const go = (at: number, off: number, by: number) => {
		const { x, y, z, heading } = game.road.place(at, off);
		[game.s, game.d] = [at, off];
		game.car.place(x, y, z, heading + by);
		run(game, 0.2);
	};
	for (const back of [3000, 700, 400, 100]) go(s - back, -game.road.lane(s - back), 0);
	// Its middle is that far off, and `s` is its rear axle.
	const far = REAL.length / 2 - REAL.rearOverhang;
	go(s + ahead + far * (1 - Math.cos(turned)), d + left - far * Math.sin(turned), turned);
	return game;
}
/** The same trip, with the kids in the car. */
function leaves(before: Game, seed = before.seed + 1) {
	const game = new Game(seed, 'back', before.road.seed);
	game.takes(before);
	return game;
}

describe('the lot', { timeout: 60000 }, () => {
	test('has the same cars at the same places before and after, and they’re there when one comes', () => {
		for (let seed = 1; seed <= (SHORT ? 3 : 30); seed++) {
			const before = parked(seed);
			const cars = lot(before);
			expect(cars.length, `${seed}`).toBeGreaterThan(1);
			expect(lot(leaves(before))).toEqual(cars);
		}
	});
	test('keeps a car where one has pushed it, and ours where one left it', () => {
		const before = parked(3, 0.8, -0.6, 0.2);
		const one = before.things.find((thing) => thing.parked)!;
		one.shove = { x: 0.8, z: 0.3, turns: 0.2 };
		run(before, 2);
		const after = leaves(before);
		run(after, 0.5);
		expect(lot(after)).toEqual(lot(before));
		for (const axis of ['x', 'z', 'y'] as const)
			expect(after.car[axis]).toBeCloseTo(before.car[axis], 2);
		expect(Math.cos(after.car.heading - before.car.heading)).toBeCloseTo(1, 4);
	});
	test('a spare wheel stays on for the way home', () => {
		const before = parked(3);
		before.car.fit(1);
		before.punctures.tire = { wheel: 1, by: 'nails', doing: 'spare', since: 9 };
		const after = leaves(before);
		expect(after.car.corners.map(({ spare }) => spare)).toEqual([false, true, false, false]);
		expect(after.punctures.tire?.doing).toBe('spare');
	});
	test('stays as it is when one gets put back onto the road there', () => {
		const game = leaves(parked(4));
		const cars = lot(game);
		game.phase = 'driving';
		expect(game.back()).toBe(true);
		expect(lot(game)).toEqual(cars);
		run(game, 1);
		expect(game.end).toBeUndefined();
	});
});

describe('the ground', { timeout: 60000 }, () => {
	test('has the same snow and ice on the way there and back', () => {
		for (let seed = 1; seed <= 30; seed++) {
			const [there, back] = [new Game(seed, 'there').route!, new Game(99, 'back', seed).route!];
			for (let s = 1.3; s < there.long; s += 7.7)
				for (const d of [-8, -2.6, -0.4, 1, 3.4]) {
					const [a, b] = [cover(there, s, d), cover(back, there.long - s, -d)];
					expect(b.snow, `${seed}: ${s}, ${d}`).toBeCloseTo(a.snow, 6);
					expect(b.ice, `${seed}: ${s}, ${d}`).toBeCloseTo(a.ice, 6);
				}
		}
	});
	test('and what falls goes on falling, or not, while the kids get in', () => {
		for (let seed = 1; seed <= 10; seed++) {
			const before = parked(seed);
			expect(leaves(before).snowing).toBeCloseTo(before.snowing, 1);
		}
	});
});

describe('the way out', { timeout: 240000 }, () => {
	/** Lets the script driver leave, and says how that went. */
	const out = (game: Game) => {
		const pilot = new Pilot(100, 0.45);
		for (; game.time < 90 && game.s < 60 && !game.end;) game.step(STEP, pilot.drive(game));
		return { end: game.end, s: game.s, time: game.time, lost: game.lost, burnt: game.trip.liters };
	};
	test('is there from every spot that counts as parked', () => {
		const told: number[] = [];
		let worst = { time: 0, where: '' };
		const seeds = SHORT ? [1] : [1, 2, 3, 4, 5, 6, 7, 8];
		for (const seed of seeds)
			for (const ahead of [-1.5, 0, 1.5])
				for (const left of [-1, 0, 1])
					for (const turned of [-0.6, 0, 0.6]) {
						const before = parked(seed, ahead, left, turned);
						const where = `${seed}: ${ahead} ahead, ${left} left, turned ${turned}`;
						expect(parking(before, before.route!).inside, where).toBe(true);
						// Whoever stands in another car already isn't what this is about.
						if (before.end || before.things.some(({ shove }) => shove)) continue;
						const game = leaves(before);
						const went = out(game);
						expect(went.end, `${where}, ${JSON.stringify(went)}`).toBeUndefined();
						expect(went.s, `${where}, ${JSON.stringify(went)}`).toBeGreaterThan(59);
						expect(Math.cos(game.car.heading - game.road.at(game.s).heading)).toBeGreaterThan(0.9);
						told.push(went.time);
						worst = went.time > worst.time ? { time: went.time, where } : worst;
					}
		console.log(
			`${told.length} ways out, ${told.toSorted((a, b) => a - b)[told.length >> 1].toFixed(0)} s, at most ${worst.time.toFixed(0)} s, from ${worst.where}`
		);
		expect(told.length).toBeGreaterThanOrEqual(seeds.length * 15);
	});
	test('says how: back out first, then turn around, and then nothing any more', () => {
		const game = leaves(parked(5));
		const said = [leaving(game)];
		const pilot = new Pilot(100, 0.45);
		for (let t = 0; t < 60 && game.s < 60; t += STEP) {
			game.step(STEP, pilot.drive(game));
			const now = leaving(game);
			if (now !== said.at(-1)) said.push(now);
		}
		expect(said).toEqual(['back', 'turn', undefined]);
		expect(leaving(parked(5))).toBeUndefined();
	});
	test('a foot on the wrong pedal ends at the fence, and not the trip', () => {
		for (const seed of [1, 2, 3]) {
			const game = leaves(parked(seed));
			run(game, 6, { gas: 1, brake: 0, steer: 0 });
			expect(game.end).toBeUndefined();
			// While it still rolls back from there, the brake only brakes. Pressed anew, it goes backward.
			run(game, 1, { gas: 0, brake: 1, steer: 0 });
			run(game, 0.2);
			run(game, 5, { gas: 0, brake: 1, steer: 0 });
			expect(game.s).toBeGreaterThan(9);
			expect(game.end).toBeUndefined();
		}
	});
	test('a soft touch leaves the trip as it is, and a hard one ends it', () => {
		for (const [speed, end] of [
			[1.7, undefined],
			[6, 'car']
		] as const) {
			const game = leaves(parked(2));
			const one = game.things.find(({ parked: stands, d }) => stands && Math.abs(d - 4.05) < 0.1)!;
			const { x, y, z } = game.road.place(one.s + 8, one.d);
			game.phase = 'driving';
			game.car.place(x, y, z, one.box.heading, speed);
			run(game, 4, { gas: 0.03, brake: 0, steer: 0 });
			expect(game.end, `${speed}`).toBe(end);
			if (!end) expect(one.shove).toBeDefined();
		}
	});
	test('costs next to nothing', () => {
		const game = leaves(parked(5));
		const outing = new Outing(game.route!, game.car);
		outing.leg = 'back';
		outing.start('back', game.route!, game.car);
		game.outing = outing;
		const { time } = out(game);
		expect(time).toBeLessThan(40);
		expect(outing.held).toBe(0);
		expect(outing.ledger.honest).toBeLessThan(0.02);
	});
});
