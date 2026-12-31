/** The way to the preschool and back: its shape, and a script that drives all of it. */
import { describe, expect, test } from 'vitest';
import { Game } from './game';
import { height, plot, TILE } from './land';
import { parking } from './parking';
import { Pilot } from './pilot';
import { RAMPS, Route, TUNNEL, type Leg } from './route';

const STEP = 1 / 120;
const SHORT = !!process.env.CI;
const LEGS: Leg[] = ['there', 'back'];

describe('the route', () => {
	const [there, back] = LEGS.map((leg) => new Route(1, leg));
	test('is about 5 km without a gap, and never steeper than 6%', () => {
		expect(there.long).toBeGreaterThan(4800);
		expect(there.long).toBeLessThan(5500);
		for (const road of [there, back]) {
			let end = 0;
			for (const { from, to, long } of road.sections) {
				expect(from).toBeCloseTo(end, 6);
				expect(to - from).toBeCloseTo(long, 6);
				end = to;
			}
			expect(end).toBeCloseTo(road.long, 6);
			let last = road.at(0);
			let steep = 0;
			for (let s = 1; s < road.long; s++) {
				const now = road.at(s);
				expect(Math.hypot(now.x - last.x, now.z - last.z)).toBeCloseTo(1, 1);
				steep = Math.max(steep, Math.abs(now.y - last.y));
				last = now;
			}
			expect(steep).toBeLessThan(0.0605);
			expect(steep).toBeGreaterThan(0.05);
		}
	});
	test('is the same road from both ends', () => {
		for (let s = 0; s <= there.long; s += 53)
			for (const d of [-9, -1.8, 0, 3]) {
				const [a, b] = [there.place(s, d), back.place(there.long - s, -d)];
				for (const axis of ['x', 'y', 'z'] as const) expect(a[axis]).toBeCloseTo(b[axis], 6);
				expect(there.land(a.x, a.z)).toBeCloseTo(back.land(a.x, a.z), 6);
			}
	});
	test('a place finds its spot on it', () => {
		for (const road of [there, back])
			for (let s = 40; s < road.long - 60; s += 37)
				for (const d of [-8, -1.8, 0, 6]) {
					const { x, z } = road.place(s, d);
					// On the inside of a tight corner, two spots are as good.
					if (Math.abs(road.at(s).curve * d) > 0.5) continue;
					const found = road.find(x, z);
					expect(found.s, `${road.leg} ${s} ${d}`).toBeCloseTo(s, 0);
					expect(found.d).toBeCloseTo(d, 1);
				}
	});
	test('its tunnels are deep enough, and the ramps meet the motorway on its level', () => {
		for (const road of [there, back]) {
			const { from, to } = road.motorway;
			for (const [mouth, way] of [
				[from, 1],
				[to, -1]
			]) {
				expect(road.at(mouth).y - road.low(mouth)).toBeGreaterThan(TUNNEL - 0.8);
				const joins = mouth + way * RAMPS.joins;
				expect(road.at(joins).y).toBeCloseTo(road.low(joins), 1);
			}
		}
	});
	test('nothing stands on it, and the land has no cliffs beside it', () => {
		const seen = new Set<string>();
		for (let s = 0; s < there.long; s += 40) {
			const { x, z } = there.at(s);
			for (const [u, v] of [
				[0, 0],
				[1, 0],
				[0, 1],
				[-1, 0],
				[0, -1]
			])
				seen.add(`${Math.floor(x / TILE) + u}|${Math.floor(z / TILE) + v}`);
		}
		let trees = 0;
		for (const key of seen) {
			const { trees: here, yards } = plot(
				there,
				...(key.split('|').map(Number) as [number, number])
			);
			trees += here.length;
			for (const one of here) {
				const { s, d } = there.find(one.x, one.z);
				expect(there.deck(s, d, one.x, one.z).out).toBeGreaterThan(one.stout ? 4 : 2);
			}
			for (const { kind, x, z, half } of yards) {
				const { s, d } = there.find(x, z);
				const least = Math.min(...half) + (kind === 'shelter' ? 1 : 2);
				expect(there.deck(s, d, x, z).out, `${kind} at ${s}, ${d}`).toBeGreaterThan(least);
			}
		}
		expect(trees).toBeGreaterThan(1000);
		let worst = { steep: 0, s: 0, d: 0 };
		for (let s = 10; s < there.long - 10; s += 7)
			for (let d = 5; d < 60; d += 2)
				for (const side of [1, -1]) {
					if (there.rails(s).length) continue;
					const [a, b] = [d, d + 1].map((off) => there.place(s, off * side));
					const steep = Math.abs(height(there, a.x, a.z) - height(there, b.x, b.z));
					if (steep > worst.steep) worst = { steep, s, d: d * side };
				}
		expect(worst.steep, JSON.stringify(worst)).toBeLessThan(1.2);
	});
	test('its signs and limits belong to the way one drives', () => {
		for (const road of [there, back]) {
			for (const { s, d, kind } of road.signs) {
				expect(d, kind).toBeLessThan(-road.half(s) - 0.8);
				if (!kind.startsWith('limit-')) continue;
				expect(road.limit(s)).toBe(Number(kind.slice(6)));
			}
			expect(new Set(road.sections.map(({ limit }) => limit))).toEqual(
				new Set([30, 50, 70, 80, 100])
			);
		}
	});
});

describe('a careful driver', { timeout: 120000 }, () => {
	test('gets there and back without a hit, and parks', () => {
		const told: unknown[] = [];
		for (const seed of SHORT ? [1] : [1, 2, 3, 4, 5, 6])
			for (const leg of SHORT ? (['there'] as const) : LEGS) {
				const game = new Game(seed, leg);
				const pilot = new Pilot(100);
				const most = SHORT ? 100 : 700;
				while (!game.arrived && game.phase !== 'over' && game.time < most)
					game.step(
						STEP,
						game.phase === 'ready' ? { gas: 0.2, brake: 0, steer: 0 } : pilot.drive(game)
					);
				const { end, s, d, time, trip, punctures } = game;
				told.push({
					seed,
					leg,
					end,
					flat: punctures.tire?.by,
					s: Math.round(s),
					d: +d.toFixed(1),
					arrived: game.arrived,
					time: Math.round(time),
					uses: trip.average?.toFixed(1)
				});
				expect(end, JSON.stringify(told, null, 1)).toBeUndefined();
				expect(punctures.tire).toBeUndefined();
				if (!SHORT) expect(game.arrived, JSON.stringify(told, null, 1)).toBe(true);
				else expect(s).toBeGreaterThan(600);
			}
		console.log(told.map((one) => JSON.stringify(one)).join('\n'));
	});
});

describe('wrong ways', { timeout: 60000 }, () => {
	/** Puts the car there, turned by that much to the left, and lets it go on. */
	const go = (leg: Leg, s: number, d: number, speed: number, turned: number, seconds: number) => {
		const game = new Game(1, leg);
		const { x, z, heading } = game.road.place(s, d);
		game.phase = 'driving';
		[game.s, game.d] = [s, d];
		game.car.place(x, game.under(x, z).y, z, heading + turned, speed);
		for (let t = 0; t < seconds; t += STEP)
			game.step(STEP, { gas: game.car.speed < speed ? 0.2 : 0, brake: 0, steer: 0 });
		return game;
	};
	test('straight on into a side road, nothing happens', () => {
		const { to } = new Route(1).major;
		const game = go('there', to - 4, -1.85, 9, 0, 9);
		expect(game.end).toBeUndefined();
		expect(game.car.kmh).toBeGreaterThan(20);
		const { x, z } = game.car;
		expect(game.road.deck(game.s, game.d, x, z).out).toBeLessThan(0);
	});
	test('side roads and tunnels lead into the endless road, and back again', () => {
		for (const leg of LEGS) {
			const { gates, long } = new Route(1, leg);
			expect(gates.length).toBe(5);
			for (const { x, z, y, heading, kind, home } of gates) {
				const game = new Game(1, leg);
				game.phase = 'driving';
				const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
				// 20 m before it, on the right.
				const [u, v] = [x - sin * 20 - cos * 2, z - cos * 20 + sin * 2];
				game.s = game.road.find(u, v).s;
				game.car.place(u, y, v, heading, 12);
				const go = (seconds: number) => {
					for (let t = 0; t < seconds; t += STEP) {
						// Nobody else is there, since the car comes out of nowhere.
						game.things = [];
						game.step(STEP, { gas: 0.15, brake: 0, steer: 0 });
					}
				};
				go(0.1);
				expect(game.beyond, kind).toBeDefined();
				expect(game.astray).toBe(false);
				go(3);
				expect(game.astray, `${leg} ${kind} ${home} ${game.s} ${game.d} ${game.end}`).toBe(true);
				expect(game.end).toBeUndefined();
				expect(game.car.speed).toBeGreaterThan(10);
				expect(game.d).toBeCloseTo(kind === 'tunnel' ? -1.85 : -2, 0);
				// Turned around, it comes out where it went in.
				const { road, s } = game;
				const there = road.place(s, 1.9);
				game.car.place(there.x, there.y, there.z, there.heading + Math.PI, 12);
				go(6);
				expect(game.astray, `${kind} back`).toBe(false);
				expect(game.car.y - game.ground.y).toBeCloseTo(0, 0);
				// And by the button.
				game.s = game.road.find(u, v).s;
				game.car.place(u, y, v, heading, 12);
				go(3);
				expect(game.astray, `${leg} ${kind} ${game.end}`).toBe(true);
				expect(game.back()).toBe(true);
				expect(game.astray).toBe(false);
				expect(game.s).toBeCloseTo(home, 1);
				expect(game.s).toBeLessThan(long);
				expect(game.car.pace).toBe(0);
				const { x: cx, z: cz } = game.car;
				expect(game.road.deck(game.s, game.d, cx, cz).out).toBeLessThan(0);
			}
		}
	});
	test('from the snow beside the road, it goes back into its lane', () => {
		for (const leg of [...LEGS, undefined]) {
			const game = new Game(1, leg);
			const { x, z, heading } = game.road.place(1500, 5);
			game.phase = 'driving';
			game.s = 1500;
			game.car.place(x, game.under(x, z).y, z, heading + 1);
			game.step(STEP, { gas: 0, brake: 0, steer: 0 });
			expect(game.back(), `${leg} ${game.end} ${game.phase}`).toBe(true);
			expect(game.d).toBeCloseTo(-game.road.lane(game.s), 1);
			expect(Math.abs(game.s - 1500)).toBeLessThan(3);
		}
	});
	test('a parked car hears what it misses', () => {
		for (const leg of LEGS) {
			const game = new Game(1, leg);
			const route = game.route!;
			const { s, d } = route.goal;
			const at = (ahead: number, left: number, turned = 0) => {
				const { x, y, z, heading } = route.place(s + ahead, d + left);
				game.s = s + ahead;
				game.car.place(x, y, z, heading + turned);
				return parking(game, route);
			};
			expect(at(0, 0)).toMatchObject({ inside: true });
			expect(at(1.2, -0.8, 0.3)).toMatchObject({ inside: true });
			expect(at(-6, 0).misses).toBe('further');
			expect(at(0, 2.2).misses).toBe('right');
			expect(at(-40, 0).misses).toBeUndefined();
		}
	});
	test('arrows lie before each corner and ramp, and not on the rest', () => {
		for (const leg of LEGS) {
			const { turns, long } = new Route(1, leg);
			// On the way home, also out of the lot.
			expect(turns.length).toBe(leg === 'back' ? 6 : 5);
			expect(turns.reduce((sum, { from, to }) => sum + to - from, 0)).toBeLessThan(long / 5);
			for (const { from, to } of turns) expect(to).toBeGreaterThan(from + 30);
		}
	});
	test('a railing holds: along it the car only scratches, and a hard hit ends the drive', () => {
		const { from } = new Route(1).bridge;
		const soft = go('there', from + 20, -2.6, 14, -0.08, 5);
		expect(soft.end).toBeUndefined();
		expect(Math.abs(soft.d)).toBeLessThan(soft.road.half(soft.s));
		const hard = go('there', from + 20, 1, 16, -0.9, 6);
		expect(hard.end).toBe('rail');
		expect(Math.abs(hard.d)).toBeLessThan(hard.road.half(hard.s) + 0.5);
	});
});
