/** The drive without its picture: road, land, hits, power, and a car that a script drives. */
import { describe, expect, test } from 'vitest';
import { Driving, flat, FLAT, type Input } from './driving';
import { Game } from './game';
import { touch, type Box, type Hit } from './hits';
import { forest, plot } from './land';
import type { Word } from './patrol';
import { Pilot } from './pilot';
import { Hybrid } from './power';
import { REAL } from './real';
import { hardness, Road } from './road';
import { cover, gripOf } from './surface';
import { TUNE } from './tune';

const STEP = 1 / 120;
/** GitHub's machines take five times as long, and their minutes count: there, one short drive has to do. The laptop drives them all. */
const SHORT = !!process.env.CI;
const begin = (game: Game) => void (game.phase = 'driving');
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
			expect(wheels).toBeLessThan(engine + battery);
			expect(wheels).toBeGreaterThan((engine + battery) * 0.78);
			expect(engine).toBeLessThanOrEqual(REAL.engine);
			expect(engine + battery).toBeLessThanOrEqual(REAL.system + 0.01);
		}
	});
	test('slow and gentle is electric, and burns nothing', () => {
		const drive = run(40, 3);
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
		expect(soft.charge).toBeGreaterThan(REAL.battery.aim);
		expect(soft.flow.discs).toBeCloseTo(0);
		const { battery, discs } = run(100, 0, 120, 1).flow;
		expect(battery).toBeLessThan(-20);
		expect(battery).toBeGreaterThan(-26);
		expect(-battery / REAL.gears + discs).toBeGreaterThan(112);
		expect(-battery + discs).toBeLessThan(120);
		expect(run(60, 0, 15, 4, 0.8).flow.battery).toBeGreaterThan(-0.5);
	});
	test('a low battery starts the engine, and gets charged', () => {
		const drive = run(30, 5, 0, 20, 0.4);
		expect(drive.flow.mode).toBe('charging');
		expect(drive.charge).toBeGreaterThan(0.4);
	});
});

const at = (kmh = 0, sideways = 0) => {
	const car = new Driving();
	car.place(0, 0, 0, 0, kmh / 3.6, sideways);
	return car;
};
describe('the engine’s temperature', () => {
	const run = (drive: Hybrid, seconds: number, kmh: number, want: number) => {
		for (let t = 0; t < seconds; t += STEP) drive.step(STEP, kmh, want, 0);
		return drive.water;
	};
	const { water } = REAL;
	test('it warms up within minutes, first rests at 40 °C, as the real one does, and never gets too hot', () => {
		const drive = new Hybrid();
		drive.water = 20;
		drive.cabin = REAL.winter.cabin;
		for (let t = 0; t < 0.5; t += STEP) drive.step(STEP, 30, 0, 0);
		expect(drive.flow.turns).toBe(true);
		let first = 0;
		for (let t = 0; t < 600 && !first; t += STEP) if (!drive.step(STEP, 30, 0, 0).turns) first = t;
		console.log('from 20 °C to its first rest', first.toFixed(0), 's');
		expect(drive.water).toBeGreaterThan(water.rests - 0.2);
		expect(first).toBeGreaterThan(45);
		expect(first).toBeLessThan(300);
		const hard = run(new Hybrid(), 900, 120, 45);
		expect(hard).toBeGreaterThan(water.opens);
		expect(hard).toBeLessThan(98);
	});
	test('driving on electricity cools it, and the cabin’s heat more so', () => {
		const [with0, without] = [new Hybrid(), new Hybrid()];
		for (const one of [with0, without]) Object.assign(one, { water: 75, charge: 0.68 });
		with0.cabin = REAL.winter.cabin;
		const [a, b] = [with0, without].map((one) => run(one, 60, 40, 3));
		expect(with0.fuel).toBe(0);
		expect(b).toBeLessThan(74);
		expect(a).toBeLessThan(b - 1);
		expect(a).toBeGreaterThan(65);
	});
});
describe('rolling with no foot on the pedals', () => {
	/** Seconds from each speed to the next, on the flat. */
	const times = (speeds: number[], set: (car: Driving) => void = () => {}) => {
		const car = at(speeds[0] + 2);
		set(car);
		const passed: number[] = [];
		for (let t = 0; t < 200 && passed.length < speeds.length; t += STEP) {
			car.step(STEP, { gas: 0, brake: 0, steer: 0 });
			if (car.kmh <= speeds[passed.length]) passed.push(t);
		}
		return passed.slice(1).map((t, k) => t - passed[k]);
	};
	const WAY = [80, 60, 40, 20];
	/**
	 * The Prius v's road load by the US authority (see `REAL.air`) at its test weight, with the 190 N that drivers' logs show, gives 17.5, 20, and 24 s.
	 * Cold winter tires take some off that: about 20 s for the last one.
	 */
	test('in D, it slows down as the real one', () => {
		const all = times(WAY);
		console.log('from 80 to 60, 40, and 20', all.map((one) => one.toFixed(1)).join(' '), 's');
		const winter = times(WAY, (car) => (car.stiff = REAL.winter.stiff));
		console.log('the same on cold tires', winter.map((one) => one.toFixed(1)).join(' '), 's');
		[17, 19.5, 22].forEach((real, k) => {
			expect(Math.abs(all[k] / real - 1)).toBeLessThan(0.12);
			expect(winter[k]).toBeLessThan(all[k]);
		});
		expect(Math.abs(winter[2] / 20 - 1)).toBeLessThan(0.12);
	});
	test('B holds it back about twice as much', () => {
		const [d, b] = [times(WAY), times(WAY, (car) => (car.low = true))];
		console.log('in B', b.map((one) => one.toFixed(1)).join(' '), 's');
		b.forEach((one, k) => {
			expect(one).toBeLessThan(d[k] * 0.65);
			expect(one).toBeGreaterThan(d[k] * 0.35);
		});
	});
	test('a full battery changes nothing about that: the engine turns without fuel', () => {
		const full = times(WAY, (car) => (car.hybrid.charge = 0.8));
		times(WAY).forEach((one, k) => expect(Math.abs(full[k] / one - 1)).toBeLessThan(0.05));
		for (const low of [false, true]) {
			const drive = new Hybrid();
			drive.charge = 0.8;
			for (let t = 0; t < 3; t += STEP) drive.step(STEP, 60, 0, 0, low ? 11 : 3.2, low);
			expect(Math.abs(drive.flow.battery)).toBeLessThan(1);
			expect(drive.flow.rpm).toBeGreaterThan(low ? 2500 : 1200);
			expect(drive.fuel).toBe(0);
			expect(drive.charge).toBeLessThanOrEqual(0.8);
		}
	});
	test('what it takes goes into the battery, and fades out near walking pace', () => {
		const amps = (kmh: number) => {
			const car = at(kmh);
			for (let t = 0; t < 1.5; t += STEP) car.step(STEP, { gas: 0, brake: 0, steer: 0 });
			return ((-car.hybrid.flow.battery - REAL.aside) * 1000) / 201.6;
		};
		// Drivers read 10 to 21 A at higher speeds, with lights and computers taken off. This car is a bit below that.
		console.log('A at 80, 65, 50, 35', [80, 65, 50, 35].map((v) => amps(v).toFixed(1)).join(' '));
		// Above 70, turning the engine takes some of it.
		expect(amps(80)).toBeGreaterThan(4);
		expect(amps(65)).toBeGreaterThan(7);
		expect(amps(65)).toBeLessThan(21);
		expect(amps(35)).toBeGreaterThan(3);
		expect(amps(4)).toBeLessThan(0);
	});
	test('the first bit of the pedal takes it away, with no jump', () => {
		const gains = Array.from({ length: 21 }, (_, k) => {
			const car = at(50);
			for (let t = 0; t < 1; t += STEP) car.step(STEP, { gas: k * 0.005, brake: 0, steer: 0 });
			return car.speed;
		});
		gains.slice(1).forEach((one, k) => {
			expect(one).toBeGreaterThan(gains[k]);
			expect(one - gains[k]).toBeLessThan(0.05);
		});
	});
});

describe('the car', () => {
	const drive = (car: Driving, seconds: number, gas = 0, brake = 0, steer = 0, land = FLAT) => {
		for (let t = 0; t < seconds; t += STEP) car.step(STEP, { gas, brake, steer }, land);
		return car;
	};
	/** The most that its nose points away from where it goes, in degrees. */
	const slid = (car: Driving, seconds: number, input: Input, grip: number) => {
		let most = 0;
		for (let t = 0; t < seconds; t += STEP) {
			car.step(STEP, input, flat(grip));
			most = Math.max(most, Math.abs(Math.atan2(car.drift, Math.abs(car.speed))));
		}
		return (most * 180) / Math.PI;
	};
	test('stands still, with the weight on its wheels as weighed', () => {
		const car = drive(at(), 3);
		const loads = car.corners.map(({ load }) => load);
		const all = loads.reduce((a, b) => a + b);
		expect(all).toBeCloseTo(REAL.mass * G, 0);
		expect((loads[0] + loads[1]) / all).toBeCloseTo(REAL.front, 3);
		expect(Math.hypot(car.x, car.y, car.z)).toBeLessThan(0.001);
	});
	test('gets to 100 km/h in about 11 s, and to 165 but no faster', () => {
		const car = at();
		let t = 0;
		for (; car.kmh < 100 && t < 30; t += STEP) car.step(STEP, { gas: 1, brake: 0, steer: 0 });
		expect(t).toBeGreaterThan(9.5);
		expect(t).toBeLessThan(13);
		expect(drive(car, 90, 1).kmh).toBeGreaterThan(158);
		expect(car.kmh).toBeLessThanOrEqual(165.5);
	});
	test('turns around within its real circle, about 11 m from curb to curb', () => {
		const car = at(5.4);
		let [low, high] = [0, 0];
		for (let t = 0; t < 40; t += STEP) {
			car.step(STEP, { gas: car.speed < 1.5 ? 0.1 : 0, brake: 0, steer: 1 });
			if (t < 5) continue;
			if (t < 5 + STEP) [low, high] = [car.x, car.x];
			[low, high] = [Math.min(low, car.x), Math.max(high, car.x)];
		}
		const outer = Math.hypot((high - low) / 2 + REAL.track / 2, REAL.wheelbase);
		expect(outer).toBeGreaterThan(5);
		expect(outer).toBeLessThan(5.9);
	});
	test('stops within the way that the grip allows, on tarmac, snow, and ice', () => {
		for (const grip of [TUNE.grip.tarmac, TUNE.grip.snow, TUNE.grip.ice]) {
			const car = drive(at(80), 25, 0, 1, 0, flat(grip));
			const least = (80 / 3.6) ** 2 / 2 / G / grip;
			expect(Math.abs(car.speed)).toBeLessThan(0.001);
			// Air and rolling help a little on ice.
			expect(car.z).toBeGreaterThan(least * 0.88);
			expect(car.z).toBeLessThan(least * 1.08);
			expect(Math.abs(car.x)).toBeLessThan(0.01);
		}
	});
	test('the outer wheels carry more in a bend, and tires hold only so much', () => {
		for (const grip of [TUNE.grip.tarmac, TUNE.grip.snow]) {
			const car = at(70);
			for (let t = 0; t < 4; t += STEP) {
				car.step(STEP, { gas: 0.3, brake: 0, steer: 1 }, flat(grip), 0.02);
				const [a, b, c, d] = car.corners.map(({ load }) => load);
				if (t > 1) expect(b + d).toBeGreaterThan(a + c + 1000);
			}
			expect(car.speed * car.turns).toBeLessThan(grip * G * 1.02);
			expect(car.lean).toBeGreaterThan(0.01);
		}
	});
	test('leans out of a bend, dips when braking, and backs up slowly', () => {
		const car = drive(at(54), 1, 0.2, 0, 1);
		expect(car.side).toBeGreaterThan(2);
		expect((car.lean * 180) / Math.PI).toBeGreaterThan(2);
		expect((car.lean * 180) / Math.PI).toBeLessThan(6);
		drive(car, 0.6, 0, 1);
		expect(car.dip).toBeLessThan(-0.01);
		// Held down, the pedal only holds the car. Pressed once more, it's for backward.
		expect(Math.abs(drive(car, 8, 0, 1).speed)).toBeLessThan(0.001);
		drive(car, 0.1);
		drive(car, 8, 0, 1);
		expect(car.backward).toBe(true);
		expect(car.speed).toBeLessThan(-1);
		expect(car.kmh).toBeLessThan(15);
	});
	test('steady at 90, it takes what such a car takes', () => {
		const car = drive(at(90), 30, 0.12);
		const [fuel, z] = [car.hybrid.fuel, car.z];
		for (let t = 0; t < 120; t += STEP)
			car.step(STEP, { gas: car.kmh < 90 ? 0.2 : 0.05, brake: 0, steer: 0 });
		const uses = ((car.hybrid.fuel - fuel) / (car.z - z)) * 1e5;
		expect(uses).toBeGreaterThan(3.4);
		expect(uses).toBeLessThan(5.4);
	});
	test('no speed comes from nothing', () => {
		for (const grip of [TUNE.grip.tarmac, TUNE.grip.ice])
			for (const [kmh, sideways] of [
				[90, 0],
				[60, 12],
				[-20, -15]
			]) {
				const car = at(kmh, sideways);
				const first = car.energy();
				let most = first;
				for (let t = 0; t < 12; t += STEP) {
					car.step(STEP, { gas: 0, brake: 0, steer: Math.sign(Math.sin(t * 2)) }, flat(grip));
					expect(car.energy()).toBeLessThan(most * 1.002 + 5);
					most = Math.min(most, car.energy());
				}
				expect(most).toBeLessThan(first);
			}
		// With gas, it gets no more than its drive gives.
		const car = at();
		let given = 0;
		for (let t = 0; t < 8; t += STEP) {
			car.step(STEP, { gas: 1, brake: 0, steer: 0.4 });
			given += car.hybrid.flow.wheels * 1000 * STEP;
		}
		expect(car.energy()).toBeLessThan(given * 1.02 + 2000);
	});
	test('its steps are its own, however the time comes', () => {
		const [a, b] = [1 / 120, 1 / 60].map((dt) => {
			const car = at(60);
			for (let k = 0; k < 2 / dt - 0.5; k++) car.step(dt, { gas: 0.5, brake: 0, steer: 0.5 });
			return car;
		});
		expect(a.x).toBeCloseTo(b.x, 6);
		expect(a.heading).toBeCloseTo(b.heading, 6);
	});
	test('stability control keeps its tail in, and without it the car slides', () => {
		const lifts = { gas: 0, brake: 0, steer: 1 };
		for (const grip of [TUNE.grip.tarmac, TUNE.grip.snow]) {
			const [on, off] = [true, false].map((stability) => {
				const car = at(grip > 0.5 ? 85 : 65);
				car.stability = stability;
				slid(car, 1, { ...lifts, gas: 0.6 }, grip);
				return slid(car, 2.5, lifts, grip);
			});
			expect(on).toBeLessThan(14);
			expect(off).toBeGreaterThan(on + 15);
		}
		// Without the wheel turned, there's nothing to do for it.
		const calm = drive(at(90), 2, 0.3);
		expect(calm.works).toBeUndefined();
	});
	test('a slide can be caught', () => {
		const car = at(65);
		car.stability = false;
		const snow = TUNE.grip.snow;
		slid(car, 0.8, { gas: 0.3, brake: 0, steer: 1 }, snow);
		expect(slid(car, 0.9, { gas: 0, brake: 0, steer: 1 }, snow)).toBeGreaterThan(9);
		slid(car, 1.2, { gas: 0.2, brake: 0, steer: -0.6 }, snow);
		slid(car, 1.5, { gas: 0.2, brake: 0, steer: 0 }, snow);
		expect(Math.abs(Math.atan2(car.drift, car.speed))).toBeLessThan(0.08);
		expect(car.kmh).toBeGreaterThan(30);
	});
	test('it slides sideways over flat snow and tarmac without tipping', () => {
		for (const land of [flat(TUNE.grip.snow), flat(TUNE.grip.loose, 1), FLAT])
			for (const sideways of [8, 15, 25]) {
				const car = at(0, sideways);
				let least = 1;
				for (let t = 0; t < 10; t += STEP) {
					car.step(STEP, { gas: 0, brake: 0, steer: 0 }, land);
					least = Math.min(least, car.upright);
				}
				expect(least).toBeGreaterThan(0.98);
				expect(Math.abs(car.drift)).toBeLessThan(0.1);
			}
	});
	test('more grip than any road has would tip it, as its track and height say', () => {
		const falls = (grip: number) => {
			const car = at(0, 14);
			let least = 1;
			for (let t = 0; t < 4; t += STEP) {
				car.step(STEP, { gas: 0, brake: 0, steer: 0 }, flat(grip));
				least = Math.min(least, car.upright);
			}
			return least < 0.4;
		};
		const steady = REAL.track / 2 / REAL.massHigh;
		expect(steady).toBeCloseTo(1.36, 2);
		expect(falls(steady * 0.85)).toBe(false);
		expect(falls(steady * 1.5)).toBe(true);
	});
	test('lying on its side, it stays there', () => {
		const car = at();
		car.place(0, 0.35, 0, 0, 0, 0, Math.PI / 2);
		drive(car, 5);
		expect(Math.abs(car.upright)).toBeLessThan(0.5);
		expect(car.pace).toBeLessThan(0.1);
		expect(car.lies).toBe(true);
	});
});

describe('the game', { timeout: 90000 }, () => {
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
		// It gets through all roads from 1 to 40.
		const ends = (SHORT ? [2] : [1, 2, 3, 4, 5, 6, 7, 8]).map((seed) => {
			const game = play(seed, SHORT ? 150 : 420);
			return {
				seed,
				km: +(game.distance / 1000).toFixed(1),
				end: game.end,
				uses: game.trip.average?.toFixed(1),
				flat: game.punctures.tire?.by
			};
		});
		expect(ends.filter(({ end, flat }) => end || flat)).toEqual([]);
		for (const { km } of ends) expect(km).toBeGreaterThan(SHORT ? 1.8 : 4.8);
	});
	/** Drives until the police say that, and gives the game. */
	const until = (what: Word['what'], pilot: (game: Game) => Pilot, from = 1) => {
		for (let seed = from; seed < from + 12; seed++) {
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
	}, 60000);
	test('those in a hurry pass who keeps right, without touching anybody', () => {
		const pilot = new Pilot();
		const game = until('pass', () => pilot, 3);
		const one = game.things.find(({ blue }) => blue)!;
		expect(one.s).toBeLessThan(game.s);
		for (let t = 0; t < 120 && one.s < game.s + 40; t += STEP) game.step(STEP, pilot.drive(game));
		expect(one.s).toBeGreaterThan(game.s + 39);
		expect(game.end).toBeUndefined();
	}, 60000);
	test('driving straight on ends in the woods, with a soft stop', () => {
		const game = new Game(2);
		for (let t = 0; t < 200 && game.phase !== 'over'; t += STEP)
			game.step(STEP, { gas: 0.7, brake: 0, steer: 0.4 });
		expect(game.phase).toBe('over');
		expect(game.end).toBeDefined();
		expect(game.car.speed).toBeLessThan(1);
	});
	/** The car on its road at that speed, forward and to the left. */
	const thrown = (seed: number, s: number, forward: number, sideways: number, turned = 0) => {
		const game = new Game(seed);
		const { x, y, z, heading } = game.road.place(s, -2.5);
		begin(game);
		game.car.place(x, y, z, heading + turned, forward, sideways);
		game.s = s;
		let [least, lifts] = [1, false];
		for (let t = 0; t < 16 && game.phase !== 'over'; t += STEP) {
			game.step(STEP, { gas: 0, brake: 0, steer: 0 });
			least = Math.min(least, game.car.upright);
			lifts ||= game.car.corners.filter(({ load }) => !load).length > 1;
		}
		return { game, least, lifts };
	};
	test('loose snow slows the car', () => {
		const [on, off] = [FLAT, flat(TUNE.grip.tarmac, 1)].map((land) => {
			const car = new Driving();
			car.place(0, 0, 0, 0, 20);
			for (let t = 0; t < 1.5; t += STEP) car.step(STEP, { gas: 0, brake: 0, steer: 0 }, land);
			return car.speed;
		});
		expect(off).toBeLessThan(on - 2.5);
	});
	test('sideways into the ditch, it lifts wheels, and tips when it was fast', () => {
		for (const seed of [1, 2, 3]) {
			const slow = thrown(seed, 90, 2, -6);
			expect(slow.least).toBeGreaterThan(0.7);
			expect(slow.lifts).toBe(true);
			const fast = thrown(seed, 90, 2, -18);
			expect(fast.least).toBeLessThan(0.2);
			// The run ends calmly, and the car lies where it lies.
			expect(fast.game.phase).toBe('over');
			expect(fast.game.end).toBeDefined();
			expect(fast.game.car.pace).toBeLessThan(0.5);
		}
	});
	test('straight off the road, it stays on its wheels', () => {
		for (const seed of [1, 2, 3]) expect(thrown(seed, 90, 14, 0, -0.6).least).toBeGreaterThan(0.7);
	});
	test('a hit is told once, with where it comes from and how hard it is', () => {
		const into = (forward: number, turned = 0) => {
			// The first road with a parked truck soon.
			let game = new Game(1);
			const parked = () => game.things.find(({ kind }) => kind === 'truck');
			for (let seed = 2; !parked(); seed++) game = new Game(seed);
			const told: Hit[] = [];
			game.onhit = (hit) => told.push(hit);
			const truck = parked()!;
			const { x, y, z, heading } = game.road.place(truck.s - 14, truck.d);
			begin(game);
			const [sin, cos] = [Math.sin(turned), Math.cos(turned)];
			game.car.place(x, y, z, heading + turned, forward * cos, -forward * sin);
			game.s = truck.s - 14;
			for (let t = 0; t < 14 && game.phase !== 'over'; t += STEP)
				game.step(STEP, { gas: 0, brake: 0, steer: 0 });
			expect(game.phase).toBe('over');
			expect(told).toEqual(game.hits);
			expect(told.filter(({ what }) => what === truck.kind)).toHaveLength(1);
			return told[0];
		};
		const slow = into(6);
		const fast = into(20);
		const side = into(12, Math.PI / 2);
		expect(slow.side).toBe('front');
		expect(Math.abs(slow.from)).toBeLessThan(0.2);
		expect(slow.hard).toBeLessThan(0.45);
		expect(fast.hard).toBeGreaterThan(0.8);
		expect(fast.speed).toBeGreaterThan(17);
		// Its nose points to the left of the road, so the truck comes from its right.
		expect(side.side).toBe('right');
	});
	test('stuck in the ditch, the run ends too', () => {
		const game = new Game(3);
		const { x, z, heading } = game.road.place(60, -7);
		begin(game);
		game.car.place(x, game.under(x, z).y, z, heading - Math.PI / 2);
		game.s = 60;
		for (let t = 0; t < 40 && game.phase !== 'over'; t += STEP)
			game.step(STEP, { gas: 1, brake: 0, steer: 0 });
		expect(game.phase).toBe('over');
	});
	test('high beams dazzle who comes', () => {
		const game = new Game(1);
		const pilot = new Pilot();
		const flashes = (lights: Game['lights']) => {
			game.lights = lights;
			let some = false;
			for (let t = 0; t < 60; t += STEP) {
				game.step(STEP, pilot.drive(game));
				some ||= game.things.some((one) => one.flashes);
			}
			return some;
		};
		expect(flashes('low')).toBe(false);
		expect(flashes('high')).toBe(true);
	});
});

describe('the road’s cover', () => {
	test('has bare tarmac, packed snow, and some ice, and the start is bare', () => {
		const all = { tarmac: 0, snow: 0, ice: 0 };
		let many = 0;
		for (const road of [1, 2, 3, 4].map((seed) => new Road(seed)))
			for (let s = 0; s < 6000; s += 3)
				for (const d of [-2.6, -1.9, -1.1, 0, 1.1, 1.9, 2.6]) {
					const { snow, ice } = cover(road, s, d);
					if (s < TUNE.road.bare - 80) expect(snow + ice).toBe(0);
					many++;
					all[ice > 0.5 ? 'ice' : snow > 0.5 ? 'snow' : 'tarmac']++;
				}
		expect(all.tarmac / many).toBeGreaterThan(0.45);
		expect(all.snow / many).toBeGreaterThan(0.2);
		expect(all.ice / many).toBeGreaterThan(0.005);
		expect(all.ice / many).toBeLessThan(0.06);
	});
	test('beside it, all is snow', () => {
		expect(cover(new Road(1), 100, 4.5)).toEqual({ snow: 1, ice: 0 });
		expect(gripOf({ snow: 0, ice: 1 })).toBeLessThan(gripOf({ snow: 1, ice: 0 }));
	});
});
