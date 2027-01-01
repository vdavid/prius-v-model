/**
 * What there is to hear of both motors, their inverter, and the gears: a faint, rough buzz when they push or brake, and nothing when they only roll
 * along. `voice.ts` mixes it.
 *
 * Clean tones that rise and fall with the speed sound like a flying saucer. The real thing differs in four ways, and each is in here:
 * - **The inverter's switching stays at 5 kHz at any speed.** Only its sidebands move, up and down alike, so nothing glides. They lie as far apart as
 *   the motor's field turns, 30 to 100 Hz while pulling away, and the ear takes that for a buzz. 5 kHz was the loudest line that Takagi et al. (UbiComp
 *   2014) recorded beside a third-generation plug-in Prius at 5 to 30 km/h, and beyond some 20 km/h the street drowned it.
 * - **The magnets' pull is a whole row of harmonics**, and the case rings where it always rings. Toyota's own papers (SAE 2001-01-1415, 2007-01-2232)
 *   have the 24th order as the one that people hear, at low speed and while braking, where it meets the case's own frequencies.
 * - **No line is clean**: rotors run a hair out of round, and the current is never steady. So each has a width of some 10 Hz.
 * - **It follows the torque.** Without any, the switches rest.
 *
 * From the driver's seat there's next to nothing of it, measured in this car, 2027-01, with a phone in the cabin: between 12 and 60 km/h on electricity, no order
 * of the motor or the gears stands out of the road's noise. Pulling away and the last bit of braking had too little quiet to be sure. While braking in town,
 * the 5 kHz line is there, at the same place at any speed, and so faint under the tires that nobody hears it. So 5 kHz holds for this car, and inside,
 * the switching is left out, and the rest is turned down to where the road covers it. How loud it is outside, how loud each line is, and where the case rings, are still guesses.
 */
import type { Heard } from './voice';

/** Hz, for both inverters. */
const CARRIER = 5000;
/** Pairs of poles: the field turns that often per turn of the rotor. Both motors have eight poles. */
const PAIRS = 4;
/** The gears, as teeth per turn of the drive motor: its own sun gear, the counter gear, and the final drive's pinion (docs/measurements/transaxle.md). */
const TEETH = [22, (54 * 22) / 58, (((54 * 22) / 58) * 22) / 55];
/** How strong each order of the magnets' pull is, by turns of the rotor. */
const PULLS = [
	[8, 0.55],
	[16, 0.4],
	[24, 1],
	[32, 0.35],
	[40, 0.3],
	[48, 0.6],
	[72, 0.3]
] as const;
/** The switching's lines: which multiple of the carrier, how many turns of the field beside it, and how strong. Never quite alike on both sides. */
const SWITCHES = [
	[1, 0, 0.7],
	[1, -1, 0.62],
	[1, 1, 0.7],
	[1, -2, 1],
	[1, 2, 0.86],
	[1, -4, 0.6],
	[1, 4, 0.5],
	[1, -5, 0.22],
	[1, 5, 0.27],
	[2, -1, 0.3],
	[2, 1, 0.26]
] as const;
/** What gets worked out anew once per that many samples, and glides between. */
const STEP = 32;
const { abs, exp, PI, sin } = Math;
const smooth = (a: number, b: number, x: number) => {
	const t = Math.min(Math.max((x - a) / (b - a), 0), 1);
	return t * t * (3 - 2 * t);
};
/** How well the case and the car's body pass on a frequency. It rings at the same ones at any speed, and above them it gets duller fast. */
export function passes(hertz: number) {
	const rings = (at: number, wide: number) => exp(-(((hertz - at) / wide) ** 2));
	return (
		smooth(35, 160, hertz) *
		(1 - smooth(700, 2100, hertz)) *
		(0.3 + 0.8 * rings(290, 90) + 0.7 * rings(560, 130) + 0.45 * rings(980, 160))
	);
}

interface Line {
	/** Turns by themselves, how fast, and how loud, now and per sample. */
	phase: number;
	hertz: number;
	level: number;
	grows: number;
	/** Two slow noises: one for its loudness, one for its pitch. */
	swells: number;
	drifts: number;
}
const line = (k: number): Line => ({
	phase: (k * 0.618) % 1,
	hertz: 0,
	level: 0,
	grows: 0,
	swells: 0,
	drifts: 0
});

export class Motors {
	readonly #lines = Array.from(
		{ length: 2 * (PULLS.length + SWITCHES.length) + TEETH.length },
		(_, k) => line(k)
	);
	/** Those that sound at all right now. */
	readonly #loud: Line[] = [];
	#left = 0;
	#seed = 77;
	/** How much of a slow noise stays from one step to the next: some 9 Hz wide. */
	readonly #stays: number;
	constructor(private readonly rate: number) {
		this.#stays = exp((-2 * PI * 9 * STEP) / rate);
	}
	#noise() {
		let x = this.#seed;
		x ^= x << 13;
		x ^= x >>> 17;
		x ^= x << 5;
		this.#seed = x;
		return x / 2147483648;
	}
	step(now: Heard) {
		if (this.#left === 0) this.#plan(now);
		this.#left--;
		let all = 0;
		for (const one of this.#loud) {
			one.phase += one.hertz / this.rate;
			if (one.phase >= 1) one.phase -= 1;
			one.level += one.grows;
			all += one.level * sin(2 * PI * one.phase);
		}
		return all;
	}
	#plan({ motor, generator, drives, generates, speed, inside }: Heard) {
		this.#left = STEP;
		this.#loud.length = 0;
		const kick = 1.7 * Math.sqrt(1 - this.#stays ** 2);
		let k = 0;
		const say = (hertz: number, level: number, wide: number) => {
			const one = this.#lines[k++];
			one.swells = one.swells * this.#stays + kick * this.#noise();
			one.drifts = one.drifts * this.#stays + kick * this.#noise();
			one.hertz = Math.max(hertz + wide * one.drifts, 0);
			const goal = level * Math.max(1 + 0.45 * one.swells, 0);
			one.grows = (goal - one.level) / STEP;
			if (goal > 1e-7 || one.level > 1e-7) this.#loud.push(one);
			else one.level = 0;
		};
		for (const [turns, works, much] of [
			[abs(motor), drives, 1],
			// Alone it's only heard beside a running engine, which hides most of it.
			[abs(generator), generates, 0.5]
		]) {
			const force = much * smooth(0, 0.04, works) * works ** 0.7;
			// Once the road is louder, nobody hears it. Its own level falls too, since the case passes on less.
			const pulls = force * (0.0105 - 0.0084 * inside) * (1 - 0.82 * smooth(2.2, 7, speed));
			for (const [order, strong] of PULLS)
				say(order * turns, pulls * strong * passes(order * turns), 2 + 0.012 * order * turns);
			// None of it in the cabin. The generator's starts at once with the engine, as a hiss, so it's far fainter.
			const switches =
				force * (much < 1 ? 0.0005 : 0.002) * (1 - inside) * (1 - 0.95 * smooth(2, 6.5, speed));
			for (const [times, beside, strong] of SWITCHES)
				say(times * CARRIER + beside * PAIRS * turns, switches * strong, 5);
		}
		const meshes = (0.12 + 0.88 * drives ** 0.7) * smooth(1.5, 9, speed) * 0.0011;
		for (const teeth of TEETH) {
			const hertz = teeth * abs(motor);
			say(hertz, meshes * (1 - smooth(1500, 3200, hertz)), 4 + 0.015 * hertz);
		}
	}
}
