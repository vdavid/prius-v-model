/** The machine itself: what goes in comes out, nothing swings up, and speeds, sprints, and thirst are those of the real one. */
import { describe, expect, test } from 'vitest';
import { Driving } from './driving';
import { GENERATOR, MOTOR, petrolFor, RPM, turnsFor, lostIn } from './machines';
import { Hybrid } from './power';
import { REAL } from './real';

const STEP = 1 / 60;
const sum = ({ books: b, stored }: Hybrid) => ({
	in: b.petrol + b.gave,
	out: b.engine + b.motors + b.battery + b.gears + b.aside + b.wheels + stored
});
const hold = (car: Driving, kmh: number) => ({
	gas: Math.min(Math.max((kmh - car.kmh) * 0.12 + 0.05, 0), 1),
	brake: 0,
	steer: 0
});

describe('the drivetrain', { timeout: 60000 }, () => {
	test('energy: in is what came out, what was lost, and what’s stored', () => {
		const car = new Driving();
		const inputs = [
			[1, 0, 14],
			[0.2, 0, 20],
			[0, 0, 8],
			[0, 0.3, 6],
			[0, 1, 6],
			[0.5, 0, 9],
			[0, 0, 4],
			[0, 0.15, 12]
		];
		let before = { ...car.hybrid.books };
		for (const [gas, brake, seconds] of inputs)
			for (let t = 0; t < seconds; t += STEP) {
				car.step(STEP, { gas, brake, steer: 0 });
				const { books } = car.hybrid;
				for (const lost of ['engine', 'motors', 'battery', 'gears'] as const)
					expect(books[lost], lost).toBeGreaterThan(before[lost] - 0.02);
				before = { ...books };
			}
		const all = sum(car.hybrid);
		console.log('kJ in and out', all.in.toFixed(1), all.out.toFixed(1), car.hybrid.books);
		expect(all.out / all.in).toBeCloseTo(1, 3);
	});
	test('the engine’s map: 220 to 230 g/kWh along its line, and more beside it', () => {
		const grams = (kw: number, rpm: number) =>
			(petrolFor((kw * 1000 * RPM) / rpm, rpm / RPM) / kw / 43) * 3600;
		for (const kw of [9, 15, 20, 30]) {
			expect(grams(kw, turnsFor(kw))).toBeGreaterThan(218);
			expect(grams(kw, turnsFor(kw))).toBeLessThan(233);
			expect(grams(kw, turnsFor(kw) * 1.7)).toBeGreaterThan(grams(kw, turnsFor(kw)));
		}
		expect(grams(73, 5200)).toBeLessThan(290);
	});
	test('the motor’s map, against what ORNL measured', () => {
		const left = (rpm: number, nm: number) => {
			const kw = ((rpm / RPM) * nm) / 1000;
			return kw / (kw + lostIn(MOTOR, nm, rpm / RPM));
		};
		for (const [rpm, nm, share] of [
			[2000, 40, 0.93],
			[2000, 200, 0.81],
			[4000, 145, 0.9],
			[5000, 60, 0.95],
			[6000, 10, 0.86],
			[10000, 20, 0.91]
		])
			expect(Math.abs(left(rpm, nm) - share), `${rpm} ${nm}`).toBeLessThan(0.03);
	});
	test('from 0 to 100 as published, 11.3 s', () => {
		const car = new Driving();
		let t = 0;
		const log: string[] = [];
		for (; t < 30 && car.kmh < 100; t += STEP) {
			car.step(STEP, { gas: 1, brake: 0, steer: 0 });
			const { speeds: w, torques: n, flow } = car.hybrid;
			if (Math.round(t * 60) % 60 === 0)
				log.push(
					[
						t.toFixed(0),
						car.kmh,
						w.engine * RPM,
						w.generator * RPM,
						n.engine,
						n.generator,
						n.motor,
						flow.battery,
						flow.engine
					]
						.map((x) => (typeof x === 'number' ? x.toFixed(0) : x))
						.join(' ')
				);
			expect(Math.abs(w.generator * RPM)).toBeLessThan(GENERATOR.rpm);
		}
		console.log('0 to 100 in', t.toFixed(1), 's\n' + log.join('\n'));
		expect(t).toBeGreaterThan(10.4);
		expect(t).toBeLessThan(12.2);
	});
	test('steady speeds: turns and motor speeds follow from the teeth', () => {
		const rows = [30, 50, 65, 80, 100, 120, 160].map((kmh) => {
			const car = new Driving();
			car.place(0, 0, 0, 0, kmh / 3.6);
			for (let t = 0; t < 200; t += STEP) car.step(STEP, hold(car, kmh));
			const { fuel, charge } = car.hybrid;
			const z = car.z;
			let [ran, turns, n] = [0, 0, 0];
			for (let t = 0; t < 400; t += STEP) {
				car.step(STEP, hold(car, kmh));
				n++;
				if (car.hybrid.speeds.engine > 5) {
					ran++;
					turns += car.hybrid.speeds.engine * RPM;
				}
			}
			const { engine, generator, ring } = car.hybrid.speeds;
			expect(30 * generator + 78 * ring).toBeCloseTo(108 * engine, 3);
			// Above some 70, the engine always turns.
			if (kmh > 72) expect(ran).toBe(n);
			else if (kmh < 65) expect(ran / n).toBeLessThan(0.97);
			const liters =
				car.hybrid.fuel -
				fuel -
				((car.hybrid.charge - charge) * REAL.batteryKwh) / REAL.petrolKwh / 0.33;
			return `${kmh}: ${car.kmh.toFixed(0)} km/h ${((liters / (car.z - z)) * 1e5).toFixed(2)} l/100, runs ${((ran / n) * 100).toFixed(0)}% at ${(turns / Math.max(ran, 1)).toFixed(0)}, MG2 ${((ring * RPM * 58) / 22).toFixed(0)}, charge ${car.hybrid.charge.toFixed(2)}, water ${car.hybrid.water.toFixed(0)}`;
		});
		console.log(rows.join('\n'));
	});
	/**
	 * The old European test cycle, by its own speeds. Toyota has 4.6 to 4.9 l/100 km for this car by its later conversion (toyota-se-prius-plus-2018-09),
	 * and the ADAC measured 2.6 in town with a warm engine, 5.0 on country roads, and 7.5 on the motorway (adac-prius-plus-2015).
	 */
	test('the test cycle takes what Toyota and the ADAC say', () => {
		// Seconds, and km/h at their end.
		const town = [
			[11, 0],
			[4, 15],
			[8, 15],
			[5, 0],
			[21, 0],
			[12, 32],
			[24, 32],
			[11, 0],
			[21, 0],
			[26, 50],
			[12, 50],
			[8, 35],
			[13, 35],
			[12, 0],
			[7, 0]
		];
		const land = [
			[20, 0],
			[41, 70],
			[50, 70],
			[8, 50],
			[69, 50],
			[13, 70],
			[50, 70],
			[35, 100],
			[30, 100],
			[20, 120],
			[10, 120],
			[34, 0],
			[20, 0]
		];
		const run = (cycle: number[][], times: number, car = new Driving()) => {
			car.stiff = 0.78;
			car.mass = 1625;
			// No lights and no blower on the test stand.
			car.hybrid.aside = 0.3;
			const [z, fuel, charge] = [car.z, car.hybrid.fuel, car.hybrid.charge];
			let [from, off, n] = [car.kmh, 0, 0];
			for (let k = 0; k < times; k++)
				for (const [seconds, to] of cycle) {
					for (let t = 0; t < seconds; t += STEP) {
						const goal = from + ((to - from) * t) / seconds;
						const pulls = (to - from) / 3.6 / seconds;
						const more = (goal - car.kmh) / 3.6;
						const force = car.mass * (pulls + more * 1.5) + (goal ? 130 + 0.036 * goal ** 2 : 0);
						const most = Math.min(
							REAL.launch,
							(REAL.system * REAL.gears * 1000) / Math.max(car.speed, 1)
						);
						const holds = goal > 3 ? 190 + 50 : 0;
						car.step(STEP, {
							gas: force > 0 ? Math.min(force / most, 1) : 0,
							brake:
								force < -holds || !goal
									? Math.min((-force - holds) / (0.95 * 9.81 * car.mass) + (goal ? 0 : 0.2), 1)
									: 0,
							steer: 0
						});
						n++;
						if (car.hybrid.speeds.engine < 5) off++;
					}
					from = to;
				}
			const back = ((car.hybrid.charge - charge) * REAL.batteryKwh) / REAL.petrolKwh / 0.33;
			return {
				car,
				km: (car.z - z) / 1000,
				off: off / n,
				uses: ((car.hybrid.fuel - fuel - back) / (car.z - z)) * 1e5
			};
		};
		const cold = new Driving();
		cold.hybrid.water = 23;
		const first = run(town, 4, cold);
		const second = run(land, 1, cold);
		const all = (first.uses * first.km + second.uses * second.km) / (first.km + second.km);
		const warm = run(town, 4);
		const rural = run(land, 1);
		console.log(
			'cycle, cold:',
			first.uses.toFixed(1),
			second.uses.toFixed(1),
			'all',
			all.toFixed(1),
			'km',
			(first.km + second.km).toFixed(1),
			'warm town',
			warm.uses.toFixed(1),
			'with the engine off for',
			warm.off.toFixed(2),
			'warm land',
			rural.uses.toFixed(1)
		);
		expect(all).toBeGreaterThan(4.2);
		expect(all).toBeLessThan(5.2);
		expect(warm.uses).toBeLessThan(4);
		// Most of town is electric, as Argonne found.
		expect(warm.off).toBeGreaterThan(0.6);
		expect(rural.uses).toBeLessThan(5);
	});
	test('steps of any length give the same, and nothing swings up', () => {
		const run = (step: number) => {
			const car = new Driving();
			for (let k = 0; k < 20 / step - 0.5; k++)
				car.step(step, { gas: k * step < 10 - step / 2 ? 0.6 : 0, brake: 0, steer: 0 });
			return car;
		};
		const [a, b] = [run(1 / 60), run(1 / 30)];
		expect(a.kmh).toBeCloseTo(b.kmh, 1);
		expect(a.hybrid.fuel).toBeCloseTo(b.hybrid.fuel, 4);
		const car = run(1 / 60);
		const shoves: number[] = [];
		for (let t = 0; t < 2; t += STEP) {
			car.step(STEP, { gas: 0.3, brake: 0, steer: 0 });
			if (t > 1) shoves.push(car.hybrid.torques.shafts);
		}
		expect(Math.max(...shoves) - Math.min(...shoves)).toBeLessThan(60);
	});
});
