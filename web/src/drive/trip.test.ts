/**
 * What driving takes, against real ones of this model on spritmonitor.de (read on 2026-12-30, ten cars, 7,000 to 270,000 km each): 5.4 to 6.6 l/100 km
 * over the years, 4.5 to 5.5 for calm tanks in summer, and 6 to 8 in winter.
 */
import { describe, expect, test } from 'vitest';
import { Driving, FLAT, type Input } from './driving';
import { Game } from './game';
import { Pilot } from './pilot';
import { REAL } from './real';
import { LEAF, per100, Trip } from './trip';

const STEP = 1 / 60;
const drive = (seconds: number, how: (car: Driving, t: number) => Partial<Input>, warm = 1) => {
	const car = new Driving();
	car.hybrid.warm = warm;
	const trip = new Trip();
	for (let t = 0; t < seconds; t += STEP) {
		const burnt = car.hybrid.fuel;
		car.step(STEP, { gas: 0, brake: 0, steer: 0, ...how(car, t) }, FLAT);
		const { mode, battery } = car.hybrid.flow;
		trip.step(
			STEP,
			Math.abs(car.speed) * STEP,
			car.hybrid.fuel - burnt,
			mode === 'braking' || mode === 'rolling' ? Math.max(-battery, 0) : 0
		);
	}
	return { trip, car };
};
/**
 * l/100 km with what the battery gained or lost counted as petrol. Logs over thousands of km have that in them, and a few minutes here don't: it starts at
 * `aim`, and often ends fuller.
 */
const even = ({ trip, car }: { trip: Trip; car: Driving }) =>
	per100(
		trip.liters -
			((car.hybrid.charge - REAL.battery.aim) * REAL.batteryKwh) / REAL.petrolKwh / 0.33,
		trip.meters
	);
const hold =
	(kmh: number, most = 1) =>
	(car: Driving) => ({
		gas: Math.min(Math.max((kmh - car.kmh) * 0.15, 0), most)
	});
/** Between two speeds, over and over. */
const waves = (gas: number, brake: number, seconds = 400, warm = 1) => {
	let stops = false;
	let waits = 0;
	return drive(
		seconds,
		(car) => {
			if (!stops && car.kmh > 58) stops = true;
			if (stops && car.kmh < 0.5 && (waits += STEP) > 6) [stops, waits] = [false, 0];
			return stops ? { brake } : { gas };
		},
		warm
	);
};

// Minutes of driving take seconds here, and more on a slow machine.
describe('what it takes', { timeout: 60000 }, () => {
	test('steady driving', () => {
		const at = (kmh: number) => drive(400, hold(kmh, 0.4)).trip.average!;
		const all = [50, 70, 90, 110, 130].map(at);
		console.log('steady 50 to 130', all.map((one) => one.toFixed(1)).join(' '));
		expect(all[0]).toBeGreaterThan(2.4);
		expect(all[0]).toBeLessThan(4.3);
		expect(all[2]).toBeGreaterThan(4.3);
		expect(all[2]).toBeLessThan(5.5);
		expect(all[4]).toBeGreaterThan(6.5);
		expect(all[4]).toBeLessThan(8.5);
	});
	test('calm driving in traffic takes less than a heavy foot', () => {
		const [calm, hard] = [waves(0.25, 0.1), waves(1, 0.8)].map(even);
		console.log('stop and go, calm and hard', calm.toFixed(1), hard.toFixed(1));
		expect(calm).toBeGreaterThan(3.5);
		expect(calm).toBeLessThan(5.5);
		expect(hard).toBeGreaterThan(calm * 1.3);
	});
	test('braking early gets back what braking late turns into heat', () => {
		const [early, late] = [waves(0.4, 0.1).trip, waves(0.4, 0.9).trip];
		console.log('braking early and late', early.average!.toFixed(1), late.average!.toFixed(1));
		expect(early.average!).toBeLessThan(late.average! * 0.88);
		const back = (trip: Trip) => trip.minutes.reduce((sum, one) => sum + one.back, 0);
		expect(back(early)).toBeGreaterThan(back(late) * 1.5);
		expect(back(early)).toBeGreaterThan(LEAF);
	});
	test('rolling costs nothing, and the current number says so', () => {
		const { trip, car } = drive(40, (one, t) => (t < 25 ? hold(80)(one) : {}));
		expect(car.kmh).toBeGreaterThan(50);
		expect(trip.now).toBeLessThan(0.2);
	});
	test('lifting off before a stop beats keeping on and braking', () => {
		const stop = (roll: number, brake: number) => {
			const { car, trip } = drive(400, (one) => {
				const far = one.z;
				if (far > 1500) return { brake: 1 };
				if (far < 1500 - roll) return hold(80, 0.5)(one);
				const needs = (one.speed * one.speed) / 2 / Math.max(1500 - far, 1);
				return needs > brake ? { brake: Math.min(needs / 7, 1) } : {};
			});
			expect(car.speed).toBeCloseTo(0);
			return trip.liters;
		};
		expect(stop(550, 0.6)).toBeLessThan(stop(40, 5) * 0.85);
	});
	test('the first minutes with a cold engine take more', () => {
		const at = (warm: number) => drive(180, hold(60, 0.3), warm).trip.average!;
		console.log('three minutes at 60, cold and warm', at(REAL.starts).toFixed(1), at(1).toFixed(1));
		expect(at(REAL.starts)).toBeGreaterThan(at(1) * 1.15);
	});
	test('keys only know all or nothing, and still get low numbers: a push, a roll, and no brakes', () => {
		let pushes = true;
		const { trip } = drive(400, (car) => {
			if (car.kmh > 78) pushes = false;
			else if (car.kmh < 62) pushes = true;
			return { gas: pushes ? 1 : 0 };
		});
		console.log('pushing and rolling, 62 to 78', trip.average!.toFixed(1));
		expect(trip.average!).toBeGreaterThan(2.7);
		// All of the pedal has the engine at 5,200 turns, far from where it's thrifty.
		expect(trip.average!).toBeLessThan(6);
	});
	test('the script driver on the game’s own road', () => {
		for (const most of process.env.CI ? [60] : [60, 78]) {
			const said = [];
			for (const seed of most === 60 && !process.env.CI ? [5, 6] : [5]) {
				const game = new Game(seed);
				const pilot = new Pilot(most);
				for (let t = 0; t < 420 && game.phase !== 'over'; t += STEP) {
					game.step(STEP, pilot.drive(game));
					if (Math.abs(t - 60) < STEP / 2 || Math.abs(t - 240) < STEP / 2)
						said.push(`${Math.round(t)} s: ${game.trip.average?.toFixed(1)}`);
				}
				said.push(
					`${(game.distance / 1000).toFixed(1)} km: ${game.trip.average!.toFixed(1)}, even ${even(game).toFixed(1)}`
				);
				// Calm is what this model's owners get in winter. Faster, it brakes hard for bends, and pays for it.
				const takes = even(game);
				expect(takes).toBeGreaterThan(4.3);
				expect(takes).toBeLessThan(most === 60 ? 7.2 : 11);
			}
			console.log(`script driver, up to ${most} km/h`, said.join(', '));
		}
	});
	test('slow, there is no current number, and minutes add up', () => {
		const { trip } = drive(130, hold(3, 0.05));
		expect(trip.now).toBeUndefined();
		const { trip: far } = drive(150, hold(70));
		expect(far.minutes.length).toBe(3);
		expect(far.minutes.reduce((sum, one) => sum + one.liters, 0)).toBeCloseTo(far.liters, 9);
	});
});
