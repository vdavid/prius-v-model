/**
 * The road: endless, and made as one drives. A place on it is `s`, meters from the start, and `d`, meters to the left of its middle. It always
 * leads more or less toward +z, so it never crosses itself, and any place on the map finds its spot on the road by `z` alone.
 */
import type { Pocket, Site, Yard } from './land';
import { clamp, mix, noise, random, smooth } from './random';
import { TUNE } from './tune';

/** Between two known points. */
export const STEP = 2;
/** The road is 8 m wide, and each lane's middle is that far from its own. */
export const HALF = 4;
export const LANE = 1.85;
/** From there on out, the land doesn't know about the road any more. */
export const EDGE = 13;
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

/** What's under a place: how high the paved part next to it is, and how far outside of that it lies. */
export interface Deck {
	y: number;
	/** Meters beyond the paved edge, negative on it. */
	out: number;
	/** Meters from the middle of the nearest lane, for where wheels run. */
	lat: number;
	/** Between two paved parts: the land there is as high as `y` says. */
	island?: boolean;
}

/** From 0 at the start to 1. */
export const hardness = (s: number) => clamp(s / TUNE.hardest, 0, 1);
/** The land without a road: soft hills, up to some 7% steep. */
export const hills = (x: number, z: number) =>
	11 * noise(x, z, 260, 1) + 5 * noise(x, z, 120, 2) - 8;

export class Road {
	readonly bends: Bend[] = [];
	readonly #next: () => number;
	protected readonly curves: number[] = [];
	protected readonly xs: number[] = [0];
	protected readonly zs: number[] = [0];
	protected readonly ys: number[] = [this.rise(0, 0)];
	protected readonly headings: number[] = [0];
	/** Lay-bys by number, for `land.ts`: `null` where there's none. */
	readonly pockets = new Map<number, Pocket | null>();
	/** Lakes and power lines, likewise. */
	readonly sites = new Map<number, Site | null>();
	#straight = true;

	/** Half the paved width, and how far from the middle one drives. `route.ts` has others. */
	half(_s: number) {
		return HALF;
	}
	lane(_s: number) {
		return LANE;
	}
	/** 0 to 1: how hard it is there. */
	hard(s: number) {
		return hardness(s);
	}
	/** `high` is how high the one who asks is, for places with a road above another. */
	deck(s: number, d: number, _x?: number, _z?: number, _high?: number): Deck {
		const far = Math.abs(d);
		return { y: this.at(s).y, out: far - HALF, lat: far - LANE };
	}
	/** Meters beside the paved part within which the land comes up or down to it. */
	skirt(_s: number) {
		return EDGE - HALF;
	}
	/** The land away from it. */
	land(x: number, z: number) {
		return this.rise(x, z);
	}
	/** How high the road itself goes. The constructor asks for it, so it can't use anything of the object's own. */
	protected rise(x: number, z: number) {
		return hills(x, z);
	}
	/** 0 to 1: how much forest may stand there, and whether nothing at all may grow. */
	thin(_x: number, _z: number) {
		return 1;
	}
	bare(_x: number, _z: number) {
		return false;
	}
	/** Buildings that stand at certain places, and from where on along it anything grows. */
	readonly yards: Yard[] = [];
	readonly grows: number = -40;
	/** Whether elk, hedgehogs, and parked trucks may be there, and police in a hurry. */
	wild(_s: number) {
		return true;
	}

	/** `draft` lays another road than the endless one. */
	constructor(
		readonly seed: number,
		draft?: (add: (curve: number, long: number, ramp: number) => void, now: () => number) => void
	) {
		this.#next = random(seed);
		if (draft)
			draft(
				(...one) => this.add(...one),
				() => this.curves.length * STEP
			);
		else this.add(0, 160, 0);
	}

	/** One stretch: its curve comes and goes softly over `ramp` meters. */
	protected add(curve: number, long: number, ramp: number) {
		const from = this.curves.length;
		const steps = Math.round((long + 2 * ramp) / STEP);
		for (let k = 0; k < steps; k++) {
			const along = (k + 0.5) * STEP;
			const now = ramp ? curve * smooth(0, ramp, Math.min(along, steps * STEP - along)) : curve;
			this.curves.push(now);
			const n = this.xs.length - 1;
			const middle = this.headings[n] + (now * STEP) / 2;
			const [x, z] = [this.xs[n] + Math.sin(middle) * STEP, this.zs[n] + Math.cos(middle) * STEP];
			this.xs.push(x);
			this.zs.push(z);
			this.ys.push(this.rise(x, z));
			this.headings.push(this.headings[n] + now * STEP);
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
		while (this.curves.length * STEP < s) {
			const at = this.curves.length * STEP;
			const hard = hardness(at);
			const next = this.#next;
			if (!this.#straight) this.add(0, mix(mix(90, 40, hard), mix(320, 130, hard), next()), 0);
			else {
				const heading = this.headings.at(-1)!;
				const [soft, tight] = TUNE.others.bend;
				const radius = mix(mix(soft, tight, hard), 850, next() ** 1.6);
				const left = Math.abs(heading) > 0.55 ? heading < 0 : next() < 0.5;
				const room = TURNED - (left ? heading : -heading);
				const angle = Math.min(mix(0.3, 1.25, next()), room);
				const ramp = Math.min(clamp(radius / 5, 30, 70), (angle * radius) / 1.4);
				this.add((left ? 1 : -1) / radius, Math.max(angle * radius - ramp, 0), ramp);
			}
			this.#straight = !this.#straight;
		}
	}
	at(s: number): Spot {
		this.reach(s + STEP * 2);
		const n = clamp(s / STEP, 0, this.curves.length - 1);
		const k = Math.floor(n);
		const t = n - k;
		// Before the start it goes straight on.
		const before = Math.min(s, 0);
		return {
			x: mix(this.xs[k], this.xs[k + 1], t),
			y: before ? this.rise(0, before) : mix(this.ys[k], this.ys[k + 1], t),
			z: mix(this.zs[k], this.zs[k + 1], t) + before,
			heading: mix(this.headings[k], this.headings[k + 1], t),
			curve: this.curves[k]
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
		while (this.zs.at(-1)! < z + 40) this.reach(this.curves.length * STEP + 200);
		let s = near ?? 0;
		if (near === undefined) {
			let [low, high] = [0, this.zs.length - 1];
			while (low < high) {
				const middle = (low + high) >> 1;
				if (this.zs[middle] < z) low = middle + 1;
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
/** Where one comes onto it from another road, in meters. */
export const ENTRY = 60;
/** The endless road that side roads and tunnels of the route lead to. It's level where one comes onto it, and has woods behind that, too. */
export class Beyond extends Road {
	override readonly grows: number = -500;
	protected override rise(x: number, z: number) {
		const level = hills(0, ENTRY);
		return mix(level, hills(x, z), smooth(40, 240, Math.hypot(x, z - ENTRY)));
	}
}
