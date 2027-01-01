/** Listens to the car by numbers: the right frequencies, no clipping, no clicks, and silence when all rests. */
import { describe, expect, test } from 'vitest';
import { Driving } from './driving';
import { heardOf } from './view/heard';
import { SILENT, Voice, type Heard } from './view/voice';

const RATE = 48000;
const play = (seconds: number, how: (t: number) => Partial<Heard>, voice = new Voice(RATE)) => {
	const out = new Float32Array(Math.round(seconds * RATE));
	const block = 800;
	for (let k = 0; k < out.length; k += block) {
		voice.hear({ ...SILENT, ...how(k / RATE) });
		voice.render(out.subarray(k, k + block));
	}
	return out;
};
const late = (all: Float32Array, from: number, to = all.length / RATE) =>
	all.subarray(from * RATE, to * RATE);
const db = (all: Float32Array) =>
	10 * Math.log10(all.reduce((sum, x) => sum + x * x, 0) / all.length + 1e-14);
/** How loud one frequency is, in dB. */
const at = (all: Float32Array, hertz: number) => {
	let [re, im] = [0, 0];
	all.forEach((x, k) => {
		const w = 0.5 - 0.5 * Math.cos((2 * Math.PI * k) / all.length);
		re += x * w * Math.cos((2 * Math.PI * hertz * k) / RATE);
		im += x * w * Math.sin((2 * Math.PI * hertz * k) / RATE);
	});
	return 20 * Math.log10((4 * Math.hypot(re, im)) / all.length + 1e-9);
};
const peak = (all: Float32Array) => all.reduce((most, x) => Math.max(most, Math.abs(x)), 0);
/** The biggest jump of the curve's slope: a click has a huge one. */
const click = (all: Float32Array) => {
	let most = 0;
	for (let k = 2; k < all.length; k++)
		most = Math.max(most, Math.abs(all[k] - 2 * all[k - 1] + all[k - 2]));
	return most;
};
const idle = { engine: 1200 / 60, load: 0.15, burns: 1 };
const pushed = {
	engine: 4500 / 60,
	load: 0.95,
	burns: 1,
	speed: 22,
	wheels: 11,
	motor: 90,
	drives: 0.7,
	generator: 120,
	generates: 0.8
};
const town = { speed: 8.3, wheels: 4.2, motor: 41, drives: 0.25, generator: -64 };

describe('the car’s voice', { timeout: 60000 }, () => {
	test('standing with the engine off, there’s nothing at all', () => {
		expect(peak(play(1, () => ({})))).toBe(0);
		// And nothing's left of the engine a second after it stopped.
		const off = play(3, (t) => (t < 1 ? idle : {}));
		expect(db(late(off, 2))).toBeLessThan(-110);
	});
	test('the engine sounds by its burns: two per turn', () => {
		for (const [rpm, load] of [
			[1200, 0.3],
			[2400, 0.7],
			[4500, 0.95]
		]) {
			const all = late(
				play(2, () => ({ engine: rpm / 60, load, burns: 1 })),
				1
			);
			const fires = rpm / 30;
			const own = Math.max(at(all, fires), at(all, 2 * fires));
			// Between two of its harmonics there's far less.
			expect(own - at(all, 1.27 * fires), String(rpm)).toBeGreaterThan(14);
		}
	});
	test('pushed it hums, in town it whispers, and inside it’s duller', () => {
		const levels = Object.fromEntries(
			Object.entries({
				idle,
				'idle inside': { ...idle, inside: 1 },
				pushed,
				'pushed inside': { ...pushed, inside: 1 },
				town,
				'town inside': { ...town, inside: 1 },
				'100 km/h': {
					speed: 27.8,
					wheels: 14,
					engine: 28,
					load: 0.65,
					burns: 1,
					motor: 137,
					drives: 0.2
				},
				'town on snow': { ...town, snow: 1 },
				'town on loose snow': { ...town, loose: 1 }
			}).map(([name, how]) => {
				const all = late(
					play(2, () => how),
					0.7
				);
				expect(peak(all), name).toBeLessThan(0.75);
				return [name, +db(all).toFixed(1)];
			})
		);
		console.log('dB', levels);
		expect(levels.pushed - levels.idle).toBeGreaterThan(6.5);
		expect(levels.pushed - levels.town).toBeGreaterThan(12);
		const [out, into] = [pushed, { ...pushed, inside: 1 }].map((how) =>
			late(
				play(2, () => how),
				1
			)
		);
		// The firing's harmonics, by which one hears the engine. Below them, the cabin's own hum is louder than all outside.
		for (const hertz of [300, 450]) expect(at(into, hertz)).toBeLessThan(at(out, hertz));
		const bright = (all: Float32Array) =>
			[1500, 1700, 2300].reduce((sum, hertz) => sum + at(all, hertz + 13), 0) / 3 - db(all);
		expect(bright(into)).toBeLessThan(bright(out) - 3);
	});
	/**
	 * From the driver's seat, against what a phone heard in this car on a drive, measured 2027-01: the difference between places in the spectrum, between
	 * speeds, and between engine on and off at the same speed. No true levels: the phone may have evened them out.
	 */
	describe('in the cabin', () => {
		const ring = 3.7037 / (50 / 3.6 / 7);
		const seat = (kmh: number, rpm = 0, load = 0): Partial<Heard> => {
			const wheels = (kmh / 3.6) * (ring / 3.7037);
			const gear = (kmh / 3.6) * ring;
			return {
				speed: kmh / 3.6,
				wheels,
				motor: (gear * 58) / 22,
				engine: rpm / 60,
				generator: (3.6 * rpm) / 60 - 2.6 * gear,
				load,
				burns: rpm ? 1 : 0,
				generates: rpm ? 0.6 : 0,
				drives: 0.12,
				inside: 1
			};
		};
		/** dB in a third of an octave, as a sum over its lines. */
		const third = (all: Float32Array, hertz: number) => {
			const [from, to] = [hertz * 2 ** (-1 / 6), hertz * 2 ** (1 / 6)];
			const step = Math.max((to - from) / 30, 0.5);
			let sum = 0;
			for (let at1 = from; at1 < to; at1 += step) sum += 10 ** (at(all, at1) / 10);
			return 10 * Math.log10(sum * step * 2);
		};
		const sits = (how: Partial<Heard>) =>
			late(
				play(3, () => how),
				1
			);
		const all = { slow: sits(seat(25)), town: sits(seat(50)), fast: sits(seat(100)) };
		test('the road is a deep hum with a bump at 250 Hz, and little above 400', () => {
			for (const [one, measured] of [
				[all.town, [5, 0, -9, -17]],
				[all.fast, [2, 0, -10, -13]]
			] as const) {
				const found = [50, 250, 500, 1000].map((hertz) => third(one, hertz));
				console.log('50, 250, 500, 1000 Hz', found.map((x) => (x - found[1]).toFixed(1)).join(' '));
				found.forEach((x, k) => expect(Math.abs(x - found[1] - measured[k])).toBeLessThan(5));
			}
		});
		test('it grows with speed, and its deep end less', () => {
			const grows = (hertz: number) => third(all.fast, hertz) - third(all.slow, hertz);
			console.log('25 to 100 km/h at 50 and 250 Hz', grows(50).toFixed(1), grows(250).toFixed(1));
			expect(Math.abs(grows(50) - 8)).toBeLessThan(3);
			expect(Math.abs(grows(250) - 15)).toBeLessThan(4);
		});
		test('of the engine one hears its firing, and hardly more', () => {
			for (const [kmh, rpm, load] of [
				[35, 1300, 0.5],
				[50, 1300, 0.55]
			]) {
				const [off, on] = [sits(seat(kmh)), sits(seat(kmh, rpm, load))];
				const adds = (hertz: number) => third(on, hertz) - third(off, hertz);
				const more = [80, 125, 160, 200, 250, 315, 400].map(adds);
				console.log(
					`${kmh} km/h`,
					adds(rpm / 30).toFixed(1),
					more.map((x) => x.toFixed(1)).join(' ')
				);
				expect(adds(rpm / 30)).toBeGreaterThan(1.5);
				expect(adds(rpm / 30)).toBeLessThan(7);
				expect(more.reduce((sum, x) => sum + x, 0) / more.length).toBeLessThan(2);
				expect(Math.max(...more)).toBeLessThan(4);
			}
		});
		test('the motor is drowned by the road, even while pulling away', () => {
			const pulls = { ...seat(7), drives: 0.35 };
			const [works, rolls] = [pulls, { ...pulls, drives: 0 }].map((how) => db(sits(how)));
			expect(works - rolls).toBeLessThan(1);
		});
	});
	test('tires on bare tarmac are a low hush, far from a radio’s static, and quieter than on snow', () => {
		/** How loud a noise is around some frequency, for each Hz of it. */
		const around = (all: Float32Array, hertz: number) =>
			10 *
			Math.log10(
				Array.from({ length: 24 }, (_, k) => 10 ** (at(all, hertz * (0.9 + k / 120)) / 10)).reduce(
					(sum, one) => sum + one / 24
				)
			);
		const [bare, snowy] = [0, 1].map((snow) =>
			late(
				play(2, () => ({ speed: 22.2, wheels: 11, snow })),
				1
			)
		);
		const low = around(bare, 800);
		expect(low - around(bare, 2500)).toBeGreaterThan(12);
		expect(low - around(bare, 6000)).toBeGreaterThan(28);
		expect(db(snowy) - db(bare)).toBeGreaterThan(3);
	});
	/** The engine alone, standing, at these turns, from the seat and from outside. */
	const alone = (rpm: number, load: number, inside: number) =>
		late(
			play(2, () => ({ engine: rpm / 60, load, burns: 1, inside })),
			1
		);
	const TURNS = [
		[1300, 0.5],
		[2400, 0.7],
		[3800, 0.86],
		[4800, 0.97]
	];
	test('the engine is a smooth hum, and no broken exhaust: firing leads, and nothing lies between', () => {
		for (const inside of [0, 1])
			for (const [rpm, load] of TURNS) {
				const all = alone(rpm, load, inside);
				const order = (k: number) => at(all, (k * rpm) / 60);
				const say = `${rpm} ${inside}`;
				const [two, four, six, eight] = [2, 4, 6, 8].map(order);
				// A row of strong multiples is a pulse for each burn, which rattles.
				expect(six, say).toBeLessThan(inside ? two - 12 : Math.max(two, four) - 5);
				expect(eight, say).toBeLessThan(Math.max(two, four) - 30);
				if (inside) expect(four, say).toBeLessThan(two - 6);
				// Cylinders that differ give odd and half orders, and noise in time with the burns fills what's between.
				for (const k of [0.5, 1, 1.5, 2.5, 3, 3.5, 5])
					expect(order(k), `${say} order ${k}`).toBeLessThan(two - 40);
			}
	});
	test('the road’s hum doesn’t shake the engine’s, as it would if all were bent', () => {
		const drives = { speed: 22, wheels: 11, inside: 1 };
		const engine = { engine: 3800 / 60, load: 0.86, burns: 1 };
		const [both, road, one] = [{ ...drives, ...engine }, drives, { ...engine, inside: 1 }].map(
			(how) => play(2, () => how)
		);
		// The same noise each time, so what's left is what one does to the other.
		const left = both.map((x, k) => x - road[k] - one[k]);
		expect(db(late(left, 1)) - db(late(one, 1))).toBeLessThan(-30);
	});
	test('the engine brings no hiss: above 1 kHz it adds nothing', () => {
		const joins = { speed: 4.5, wheels: 2.2, motor: 22, drives: 0.3 };
		const high = (all: Float32Array) => {
			let sum = 0;
			for (let hertz = 1100; hertz < 12000; hertz += 23) sum += 10 ** (at(all, hertz) / 10);
			return 10 * Math.log10(sum);
		};
		for (const inside of [0, 1]) {
			const [off, on] = [
				{},
				{ engine: 20, load: 0.5, burns: 1, generator: 30, generates: 0.5 }
			].map((how) =>
				high(
					late(
						play(1.5, () => ({ ...joins, ...how, inside })),
						1
					)
				)
			);
			console.log('above 1 kHz, engine off and on', off.toFixed(1), on.toFixed(1));
			expect(on - off).toBeLessThan(1);
		}
	});
	/** Pulling away on electricity, at 7 km/h. */
	const pulls = { speed: 2, wheels: 1, motor: 9.8, drives: 0.3 };
	/** The loudest single line, and how far it is above all else around it, in dB. */
	const stands = (all: Float32Array, from: number, to: number) => {
		const levels: number[] = [];
		for (let hertz = from; hertz < to; hertz += 4) levels.push(10 ** (at(all, hertz) / 10));
		const most = Math.max(...levels);
		const rest = levels.reduce((sum, one) => sum + one, 0) - most;
		return 10 * Math.log10(most / rest);
	};
	test('the inverter buzzes around 5 kHz at any speed, and nothing there glides', () => {
		for (const [speed, motor] of [
			[1, 4.9],
			[2, 9.8],
			[4, 19.6]
		]) {
			const all = late(
				play(2, () => ({ speed, motor, drives: 0.3 })),
				0.5
			);
			let [sum, weight] = [0, 0];
			for (let hertz = 4200; hertz < 5800; hertz += 4) {
				const power = 10 ** (at(all, hertz) / 10);
				sum += power;
				weight += power * hertz;
			}
			expect(Math.abs(weight / sum - 5000), `${speed} m/s`).toBeLessThan(60);
		}
	});
	test('the motor is a rough hum of many lines, and no clean tone', () => {
		const all = late(
			play(2, () => pulls),
			0.5
		);
		expect(stands(all, 60, 1200)).toBeLessThan(0);
		expect(stands(all, 4200, 5800)).toBeLessThan(0);
	});
	test('from the seat, the buzz is far duller than from outside', () => {
		const [out, into] = [0, 1].map((inside) => {
			const all = late(
				play(2, () => ({ ...pulls, inside })),
				0.5
			);
			let sum = 0;
			for (let hertz = 4800; hertz < 5200; hertz += 4) sum += 10 ** (at(all, hertz) / 10);
			return 10 * Math.log10(sum);
		});
		expect(into).toBeLessThan(out - 10);
	});
	test('the motor is heard by its torque: nothing without, and in town the road covers it', () => {
		const alone = (how: Partial<Heard>) =>
			db(
				late(
					play(2, () => how),
					0.5
				)
			);
		expect(alone(pulls) - alone({ ...pulls, drives: 0 })).toBeGreaterThan(8);
		expect(alone({ motor: 20 })).toBeLessThan(-90);
		const only = alone({ speed: 0, motor: 41, drives: 0 });
		expect(only).toBeLessThan(-90);
		expect(alone(town) - alone({ ...town, drives: 0 })).toBeLessThan(1.5);
	});
	test('starting, stopping, and all changes go without a click', () => {
		const start = play(4, (t) => {
			const engine =
				t < 0.5 ? 0 : t < 1 ? (t - 0.5) * 40 : t < 2.5 ? 20 : Math.max(20 - (t - 2.5) * 40, 0);
			return {
				...town,
				engine,
				load: t > 1 && t < 2.5 ? 0.5 : 0,
				burns: t > 0.95 && t < 2.5 ? 1 : 0
			};
		});
		const steady = play(2, () => ({ ...town, engine: 20, load: 0.5, burns: 1 }));
		console.log(
			'sharpest bend',
			click(start).toFixed(4),
			'steady',
			click(late(steady, 0.5)).toFixed(4)
		);
		expect(click(start)).toBeLessThan(0.002);
		expect(peak(start)).toBeLessThan(0.7);
	});
	test('the brakes’ last bit is heard only as the car comes to rest', () => {
		const stop = play(4, (t) => {
			const speed = Math.max(3 - t, 0);
			return { speed, wheels: speed / 2, pads: 0.5 };
		});
		const mid = db(late(stop, 0.5, 1.2));
		const last = db(late(stop, 2.2, 2.9));
		console.log('dB before and at the last bit', mid.toFixed(1), last.toFixed(1));
		expect(last).toBeGreaterThan(-62);
		expect(db(late(stop, 3.6))).toBeLessThan(-100);
	});
	test('a real drive: a start, a push, rolling out, and braking to a stop', () => {
		const car = new Driving();
		car.hybrid.water = 75;
		const voice = new Voice(RATE);
		const out = new Float32Array(RATE * 34);
		let [silent, runs] = [0, 0];
		for (let k = 0; k < 34 * 60; k++) {
			const t = k / 60;
			car.step(1 / 60, {
				gas: t < 1 ? 0 : t < 8 ? 0.12 : t < 16 ? 1 : 0,
				brake: t > 22 ? 0.35 : 0,
				steer: 0
			});
			const heard = heardOf(car, false);
			if (heard.engine === 0) silent++;
			else runs++;
			voice.hear(heard);
			voice.render(out.subarray(k * 800, (k + 1) * 800));
		}
		// It pulls away on electricity, and the engine is quite off there, and joins for the push.
		expect(silent).toBeGreaterThan(300);
		expect(runs).toBeGreaterThan(300);
		const parts = [
			[3, 6],
			[10, 15],
			[19, 21],
			[32, 34]
		].map(([a, b]) => +db(late(out, a, b)).toFixed(1));
		console.log(
			'dB pulling away, pushing, rolling, and standing',
			parts,
			'peak',
			peak(out).toFixed(2),
			'sharpest bend',
			click(out).toFixed(3)
		);
		expect(parts[1] - parts[0]).toBeGreaterThan(12);
		expect(parts[3]).toBeLessThan(-90);
		expect(peak(out)).toBeLessThan(0.8);
		expect(click(out)).toBeLessThan(0.16);
	});
	test('it’s cheap', () => {
		const begin = performance.now();
		play(10, () => pushed);
		const took = performance.now() - begin;
		console.log('10 s of sound take', took.toFixed(0), 'ms');
		expect(took).toBeLessThan(2500);
	});
});
