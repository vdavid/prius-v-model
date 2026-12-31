/**
 * The drops of the washers' jets: they fly under gravity, land on the real glass, run down it, and the wipers push them along. Where they land is
 * computed. How they spread, stick, and run is made up, so that it looks like water.
 */
import type { Glass, Mouth, P } from './washers';

/** ml in a drop. */
const DROP = 0.015;
const [NONE, FLIES, RUNS, LEAVES] = [0, 1, 2, 3];
/** By how many degrees a jet spreads across and up. A front nozzle's slit makes a fan. */
export const SPREAD = { front: [30, 2], rear: [7, 3], hole: [9, 9] } as const;

/** Millimeters above a place on the glass, or nothing beside it. */
export function heightOn({ x, z, step, n: [nx, nz], y }: Glass, px: number, pz: number) {
	const [i, j] = [(px - x) / step, (pz - z) / step];
	const [a, b] = [Math.floor(i), Math.floor(j)];
	if (a < 0 || b < 0 || a >= nx - 1 || b >= nz - 1) return;
	const at = a + nx * b;
	const [p, q, r, s] = [y[at], y[at + 1], y[at + nx], y[at + nx + 1]];
	if (p < 0 || q < 0 || r < 0 || s < 0) return;
	const [u, v] = [i - a, j - b];
	return (p * (1 - u) + q * u) * (1 - v) + (r * (1 - u) + s * u) * v;
}

/** A blade's half on the glass, as `[x, z]` of both ends, before and now. */
export interface Swipe {
	before: [number, number, number, number];
	now: [number, number, number, number];
}
const side = ([ax, az, bx, bz]: Swipe['now'], x: number, z: number) =>
	(bx - ax) * (z - az) - (bz - az) * (x - ax);

export class Spray {
	/** Four numbers a drop, in meters, as `Drops` takes them. The last is 2 for one that's there. */
	readonly places: Float32Array;
	readonly #most: number;
	readonly #state: Uint8Array;
	readonly #speed: Float32Array;
	readonly #age: Float32Array;
	/** Where each was before the last step, and whether it landed in that. */
	readonly #back: Float32Array;
	readonly #fresh: Uint8Array;
	readonly #on: Uint8Array;
	readonly #glasses: Glass[];
	readonly #random: () => number;
	#next = 0;
	#owed = 0;
	/** How many have been used at most. */
	high = 0;
	/** Drops that still move. */
	moving = 0;
	/** How many landed on each glass so far. */
	readonly landed: number[];

	constructor(glasses: Glass[], most = 8000, random = Math.random) {
		this.#glasses = glasses;
		this.#most = most;
		this.#random = random;
		this.places = new Float32Array(most * 4);
		this.#state = new Uint8Array(most);
		this.#speed = new Float32Array(most * 3);
		this.#age = new Float32Array(most);
		this.#back = new Float32Array(most * 3);
		this.#fresh = new Uint8Array(most);
		this.#on = new Uint8Array(most);
		this.landed = glasses.map(() => 0);
	}
	clear() {
		this.#state.fill(NONE);
		this.places.fill(0);
		this.high = this.moving = this.#next = this.#owed = 0;
		this.landed.fill(0);
	}
	/** How many drops lie on a glass now. */
	on = (glass: number) =>
		this.#state.reduce((sum, state, k) => sum + +(state === RUNS && this.#on[k] === glass), 0);

	/** The ways that drops flew in the last step, as pairs of places, for lines that look like a jet. Also of those that just landed: near a nozzle a step is the whole way. Returns how many places. */
	streaks(to: Float32Array) {
		let count = 0;
		for (let k = 0; k < this.high && count + 6 <= to.length; k++) {
			const state = this.#state[k];
			if (state !== FLIES && !(state === RUNS && this.#fresh[k])) continue;
			for (let j = 0; j < 3; j++) {
				to[count + j] = this.places[k * 4 + j];
				to[count + 3 + j] = this.#back[k * 3 + j];
			}
			count += 6;
		}
		return count / 3;
	}
	/** Lets out what these mouths give in `seconds`. `ways`: where a nozzle's jet starts and points, by its node. */
	emit(mouths: Mouth[], ways: Record<string, { from: P; way: P }>, seconds: number) {
		const random = this.#random;
		const all = mouths.reduce((sum, { flow }) => sum + flow, 0);
		if (!all) return;
		this.#owed += (all * seconds) / DROP;
		for (; this.#owed >= 1; this.#owed--) {
			let pick = random() * all;
			const mouth = mouths.find(({ flow }) => (pick -= flow) <= 0) ?? mouths[0];
			const { from, way } = mouth.nozzle ? ways[mouth.nozzle] : { from: mouth.at, way: mouth.look };
			const [wide, tall] =
				SPREAD[!mouth.nozzle ? 'hole' : mouth.nozzle.endsWith('rear') ? 'rear' : 'front'];
			const turn = (((random() * 2 - 1) * wide) / 180) * Math.PI;
			const tilt = (((random() * 2 - 1) * tall) / 180) * Math.PI;
			// Across: level, and square to the jet.
			const flat = Math.hypot(way[0], way[2]) || 1;
			const across: P = [-way[2] / flat, 0, way[0] / flat];
			const up: P = [
				across[1] * way[2] - across[2] * way[1],
				across[2] * way[0] - across[0] * way[2],
				across[0] * way[1] - across[1] * way[0]
			];
			const speed = mouth.speed * (0.94 + random() * 0.12);
			const k = this.#next++ % this.#most;
			this.high = Math.min(Math.max(this.high, k + 1), this.#most);
			for (let j = 0; j < 3; j++) {
				const v =
					(way[j] * Math.cos(turn) * Math.cos(tilt) +
						across[j] * Math.sin(turn) +
						up[j] * Math.sin(tilt)) *
					speed;
				this.#speed[k * 3 + j] = v;
				this.places[k * 4 + j] = from[j] / 1000;
			}
			this.places[k * 4 + 3] = 2;
			this.#state[k] = FLIES;
			this.#age[k] = 0;
		}
	}

	step(seconds: number, swipes: Swipe[][] = []) {
		const [places, speed, random] = [this.places, this.#speed, this.#random];
		this.moving = 0;
		this.#fresh.fill(0);
		for (let k = 0; k < this.high; k++) {
			const state = this.#state[k];
			if (state === NONE) continue;
			const [p, v] = [k * 4, k * 3];
			this.#age[k] = this.#age[k] ? this.#age[k] + seconds : seconds;
			if (state === RUNS) {
				if (this.#run(k, seconds)) this.moving++;
				if (this.#state[k] !== RUNS) continue;
				for (const swipe of swipes[this.#on[k]] ?? []) this.#push(k, swipe);
				continue;
			}
			this.moving++;
			const [x, y, z] = [places[p], places[p + 1], places[p + 2]];
			this.#back.set([x, y, z], v);
			// Those that came out in this step did so at any time of it.
			const flown = this.#age[k] === seconds ? seconds * random() : seconds;
			speed[v + 1] -= 9.81 * flown;
			for (let j = 0; j < 3; j++) places[p + j] += speed[v + j] * flown;
			if (places[p + 1] < 0 || (state === LEAVES && this.#age[k] > 0.35)) {
				this.#state[k] = NONE;
				places[p + 3] = 0;
				continue;
			}
			if (state !== FLIES) continue;
			// A fast drop goes far in a step, so its way is looked at in pieces.
			for (let part = 0.25; part <= 1; part += 0.25) {
				const at = [x, y, z].map((from, j) => (from + (places[p + j] - from) * part) * 1000);
				const nth = this.#glasses.findIndex(
					(glass) =>
						at[1] <= (heightOn(glass, at[0], at[2]) ?? -1) &&
						at[1] > (heightOn(glass, at[0], at[2]) ?? 1e9) - 80
				);
				if (nth < 0) continue;
				places[p] = at[0] / 1000;
				places[p + 1] = heightOn(this.#glasses[nth], at[0], at[2])! / 1000;
				places[p + 2] = at[2] / 1000;
				this.#state[k] = RUNS;
				this.#on[k] = nth;
				this.#age[k] = 0;
				this.landed[nth]++;
				this.#fresh[k] = 1;
				// Some run at once, and most of them creep.
				speed[v] = 0.05 + 0.5 * random() ** 3;
				break;
			}
		}
	}
	/** Down the glass, by how steep it is there, slower and slower. Tells whether it still moves. */
	#run(k: number, seconds: number) {
		const [places, speed] = [this.places, this.#speed];
		const glass = this.#glasses[this.#on[k]];
		const [x, z] = [places[k * 4] * 1000, places[k * 4 + 2] * 1000];
		const now = speed[k * 3] * Math.exp(-this.#age[k] / 2.5);
		if (now < 0.006) return false;
		const here = heightOn(glass, x, z);
		const [right, ahead] = [heightOn(glass, x + 8, z), heightOn(glass, x, z + 8)];
		const [left, behind] = [heightOn(glass, x - 8, z), heightOn(glass, x, z - 8)];
		const slope = (a?: number, b?: number) =>
			here === undefined
				? 0
				: a !== undefined && b !== undefined
					? (a - b) / 16
					: a !== undefined
						? (a - here) / 8
						: b !== undefined
							? (here - b) / 8
							: 0;
		const [sx, sz] = [slope(right, left), slope(ahead, behind)];
		const steep = Math.hypot(sx, sz) || 1e-6;
		const way = (now * seconds * 1000) / Math.sqrt(1 + steep * steep);
		const [nx, nz] = [x - (sx / steep) * way, z - (sz / steep) * way];
		const y = heightOn(glass, nx, nz);
		places[k * 4] = nx / 1000;
		places[k * 4 + 2] = nz / 1000;
		if (y === undefined) {
			this.#state[k] = LEAVES;
			this.#age[k] = 0;
			speed.set([(-sx / steep) * now, -now, (-sz / steep) * now], k * 3);
		} else places[k * 4 + 1] = y / 1000;
		return true;
	}
	/** A blade that went over a drop takes it along, and some of it is gone. */
	#push(k: number, { before, now }: Swipe) {
		const places = this.places;
		const [x, z] = [places[k * 4] * 1000, places[k * 4 + 2] * 1000];
		const [was, is] = [side(before, x, z), side(now, x, z)];
		if (was * is > 0 || was === is) return;
		const [ax, az, bx, bz] = now;
		const [dx, dz] = [bx - ax, bz - az];
		const long = dx * dx + dz * dz;
		const t = ((x - ax) * dx + (z - az) * dz) / long;
		if (t < -0.02 || t > 1.02) return;
		if (this.#random() < 0.06) {
			this.#state[k] = NONE;
			places[k * 4 + 3] = 0;
			return;
		}
		// To the side that it was on, a few millimeters ahead of the rubber.
		const off = ((was > 0 ? 1 : -1) * (4 + 8 * this.#random())) / Math.sqrt(long);
		const [nx, nz] = [ax + dx * t - dz * off, az + dz * t + dx * off];
		const y = heightOn(this.#glasses[this.#on[k]], nx, nz);
		places[k * 4] = nx / 1000;
		places[k * 4 + 2] = nz / 1000;
		if (y === undefined) {
			this.#state[k] = LEAVES;
			this.#speed.set([0, 0, 0], k * 3);
		} else places[k * 4 + 1] = y / 1000;
		this.#speed[k * 3] = 0.05 + 0.4 * this.#random() ** 2;
		this.#age[k] = 0;
	}
}
