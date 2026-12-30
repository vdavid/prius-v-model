/**
 * The road: endless, and made as one drives. A place on it is `s`, meters from the start, and `d`, meters to the left of its middle. It always
 * leads more or less toward +z, so it never crosses itself, and any place on the map finds its spot on the road by `z` alone.
 */
import type { Pocket, Site } from './land';
import { clamp, mix, noise, random, smooth } from './random';
import { TUNE } from './tune';

/** Between two known points. */
const STEP = 2;
/** The road is 8 m wide, and each lane's middle is that far from its own. */
export const HALF = 4;
export const LANE = 1.85;
/** Never farther from +z than that. */
const TURNED = 1.05;

export interface Spot {
	x: number;
	y: number;
	z: number;
	/** Radians to the left of +z. */
	heading: number;
	/** 1 / radius, positive to the left. */
	curve: number;
}
export interface Bend {
	from: number;
	to: number;
	radius: number;
	left: boolean;
}

/** From 0 at the start to 1. */
export const hardness = (s: number) => clamp(s / TUNE.hardest, 0, 1);
/** The land without a road: soft hills, up to some 7% steep. */
export const hills = (x: number, z: number) =>
	11 * noise(x, z, 260, 1) + 5 * noise(x, z, 120, 2) - 8;

export class Road {
	readonly bends: Bend[] = [];
	readonly #next: () => number;
	readonly #curve: number[] = [];
	readonly #x: number[] = [0];
	readonly #z: number[] = [0];
	readonly #y: number[] = [hills(0, 0)];
	readonly #heading: number[] = [0];
	/** Lay-bys by number, for `land.ts`: `null` where there's none. */
	readonly pockets = new Map<number, Pocket | null>();
	/** Lakes and power lines, likewise. */
	readonly sites = new Map<number, Site | null>();
	#straight = true;

	constructor(readonly seed: number) {
		this.#next = random(seed);
		this.#add(0, 160, 0);
	}

	/** One stretch: its curve comes and goes softly over `ramp` meters. */
	#add(curve: number, long: number, ramp: number) {
		const from = this.#curve.length;
		const steps = Math.round((long + 2 * ramp) / STEP);
		for (let k = 0; k < steps; k++) {
			const along = (k + 0.5) * STEP;
			const now = ramp ? curve * smooth(0, ramp, Math.min(along, steps * STEP - along)) : curve;
			this.#curve.push(now);
			const n = this.#x.length - 1;
			const middle = this.#heading[n] + (now * STEP) / 2;
			const [x, z] = [this.#x[n] + Math.sin(middle) * STEP, this.#z[n] + Math.cos(middle) * STEP];
			this.#x.push(x);
			this.#z.push(z);
			this.#y.push(hills(x, z));
			this.#heading.push(this.#heading[n] + now * STEP);
		}
		if (curve)
			this.bends.push({
				from: from * STEP,
				to: (from + steps) * STEP,
				radius: 1 / Math.abs(curve),
				left: curve > 0
			});
	}
	/** Makes sure that the road is known up to there. */
	reach(s: number) {
		while (this.#curve.length * STEP < s) {
			const at = this.#curve.length * STEP;
			const hard = hardness(at);
			const next = this.#next;
			if (!this.#straight) this.#add(0, mix(mix(90, 40, hard), mix(320, 130, hard), next()), 0);
			else {
				const heading = this.#heading.at(-1)!;
				const [soft, tight] = TUNE.others.bend;
				const radius = mix(mix(soft, tight, hard), 850, next() ** 1.6);
				const left = Math.abs(heading) > 0.55 ? heading < 0 : next() < 0.5;
				const room = TURNED - (left ? heading : -heading);
				const angle = Math.min(mix(0.3, 1.25, next()), room);
				const ramp = Math.min(clamp(radius / 5, 30, 70), (angle * radius) / 1.4);
				this.#add((left ? 1 : -1) / radius, Math.max(angle * radius - ramp, 0), ramp);
			}
			this.#straight = !this.#straight;
		}
	}
	at(s: number): Spot {
		this.reach(s + STEP * 2);
		const n = clamp(s / STEP, 0, this.#curve.length - 1);
		const k = Math.floor(n);
		const t = n - k;
		// Before the start it goes straight on.
		const before = Math.min(s, 0);
		return {
			x: mix(this.#x[k], this.#x[k + 1], t),
			y: before ? hills(0, before) : mix(this.#y[k], this.#y[k + 1], t),
			z: mix(this.#z[k], this.#z[k + 1], t) + before,
			heading: mix(this.#heading[k], this.#heading[k + 1], t),
			curve: this.#curve[k]
		};
	}
	/** The map's place for a spot on or beside the road. */
	place(s: number, d: number) {
		const { x, y, z, heading, curve } = this.at(s);
		return {
			x: x + Math.cos(heading) * d,
			y,
			z: z - Math.sin(heading) * d,
			heading,
			curve
		};
	}
	/**
	 * Where along the road a place is, and how far to the left. Exact near it, and good enough far from it. `near` is an `s` close by, if one
	 * knows it: that's faster.
	 */
	find(x: number, z: number, near?: number): { s: number; d: number } {
		if (z <= 0 && x * x < 1e4 && z < -1) return { s: z, d: x };
		while (this.#z.at(-1)! < z + 40) this.reach(this.#curve.length * STEP + 200);
		let s = near ?? 0;
		if (near === undefined) {
			let [low, high] = [0, this.#z.length - 1];
			while (low < high) {
				const middle = (low + high) >> 1;
				if (this.#z[middle] < z) low = middle + 1;
				else high = middle;
			}
			s = low * STEP;
		}
		let d = 0;
		for (let k = 0; k < 8; k++) {
			const at = this.at(s);
			const [dx, dz] = [x - at.x, z - at.z];
			const [sin, cos] = [Math.sin(at.heading), Math.cos(at.heading)];
			const along = dx * sin + dz * cos;
			d = dx * cos - dz * sin;
			// On the inside of a bend, a step along the road is a shorter one there.
			s = Math.max(s + along / Math.max(1 - d * at.curve, 0.4), -200);
			if (Math.abs(along) < 0.01) break;
		}
		return { s, d };
	}
}
