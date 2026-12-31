/**
 * The car's own eco score: three bars and a number out of 100, for how the last start, cruise, and stop went.
 *
 * What's known: the page has these three (owner's manual, toyota-us-prius-v-my18 p99, which calls them Eco-Start, Eco-Cruise, and Eco-Stop), and
 * the number sums them up. Toyota's manual of the Prius from 2016, which has the same page, says what raises each: starting off gently, staying in
 * the ECO area, and letting go of the pedal early before a stop. David's photos and films of his car add that each bar stays dark until there's
 * something to rate, and that the number is the mean of those that are lit, finer than the bars: 84 with 5 and 3 bars, and 70 once 2 more came.
 *
 * **Estimated: all numbers below.** Toyota doesn't say how much of what counts how much, or when a new round begins.
 */
import type { Flow } from './power';
import { clamp, smooth } from './random';
import { REAL } from './real';

/** Where the indicator's areas end, 0 to 1 along the bar: CHG as measured in the photos, the middle, and ECO. */
export const AREAS = { charge: 0.179, half: 0.5, eco: 0.827 };
/** Along the bar from CHG over ECO to PWR, 0 to 1. Its middle is where the engine has to join, as the manual says. Toyota gives no kW. */
export function reach(kw: number) {
	if (kw < 0) return AREAS.charge * (1 - clamp(-kw / 25, 0, 1) ** 0.6);
	const steps = [
		[0, AREAS.charge],
		[11, AREAS.half],
		[60, AREAS.eco],
		[REAL.system, 1]
	];
	const k = Math.max(1, steps.findIndex(([at]) => kw <= at) || 1);
	const [[a, x], [b, y]] = [steps[k - 1], steps[k]];
	return x + ((y - x) * (kw - a)) / (b - a);
}

export type Part = 'accelerate' | 'cruise' | 'decelerate';
export const PARTS: readonly Part[] = ['accelerate', 'cruise', 'decelerate'];
/** From how many m/s² on it's no cruise anymore. */
const [FASTER, SLOWER] = [0.35, -0.45];
/** Seconds of each until its bars show, and seconds that a rating remembers. */
const [LEAST, SPAN] = [{ accelerate: 2.5, cruise: 5, decelerate: 2 }, 22];
/** Standing that long, and then going again, begins a new round, in seconds. */
const STOOD = 1.5;

export class EcoScore {
	/** 0 to 1 each, and nothing until there was enough of it. */
	readonly #rates = { accelerate: 0, cruise: 0, decelerate: 0 };
	readonly #seconds = { accelerate: 0, cruise: 0, decelerate: 0 };
	#kmh = 0;
	/** m/s², calmed. */
	#gains = 0;
	#stood = 0;

	step(dt: number, kmh: number, { wheels, battery, discs }: Flow) {
		const gains = (kmh - this.#kmh) / 3.6 / dt;
		this.#kmh = kmh;
		this.#gains += (gains - this.#gains) * (1 - Math.exp(-dt / 0.4));
		if (kmh < 1) {
			this.#stood += dt;
			return;
		}
		if (this.#stood > STOOD) for (const part of PARTS) this.#rates[part] = this.#seconds[part] = 0;
		this.#stood = 0;
		const at = reach(wheels / REAL.gears);
		if (this.#gains > FASTER) this.#rate('accelerate', 1 - smooth(0.52, 0.95, at), dt);
		else if (this.#gains < SLOWER) {
			// What the discs turn into heat is what an earlier foot would have saved, and hard braking comes from looking too late.
			const back = Math.max(-battery, 0) / REAL.gears;
			const wasted = discs > 0.5 ? discs / (discs + back) : 0;
			this.#rate('decelerate', (1 - wasted) * (1 - smooth(1.4, 3.2, -this.#gains)), dt);
		} else if (kmh > 12) this.#rate('cruise', 1 - smooth(0.42, 0.8, at), dt);
	}
	#rate(part: Part, good: number, dt: number) {
		const seconds = (this.#seconds[part] += dt);
		// A plain mean at first, which later forgets.
		this.#rates[part] += (good - this.#rates[part]) * Math.min(1, dt / Math.min(seconds, SPAN));
	}
	/** 0 to 1, or nothing yet. */
	rate(part: Part) {
		return this.#seconds[part] >= LEAST[part] ? this.#rates[part] : undefined;
	}
	/** How many of five are lit. */
	bars(part: Part) {
		const rate = this.rate(part);
		return rate === undefined ? 0 : Math.max(1, Math.round(rate * 5));
	}
	/** Out of 100, or nothing until there's one rating. */
	get total() {
		const known = PARTS.map((part) => this.rate(part)).filter((rate) => rate !== undefined);
		return known.length
			? Math.round((known.reduce((sum, rate) => sum + rate, 0) / known.length) * 100)
			: undefined;
	}
}
