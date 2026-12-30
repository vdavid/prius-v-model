/**
 * Live rain: drops that run along the walls of a grid of cubes. It's the project's rain test (blender/flow.mjs) with an amount and a time: the same
 * walls, and the same rules, that water falls, runs to the nearest edge, fills a hollow to its rim, and spills there. Every drop is counted: what
 * was poured is always on the car or gone.
 *
 * It leaves out: pressure, water that clings to an overhang, and wind on water that has landed.
 */
import type { Frame, Spot } from './types';

/** Where water on a cube's floor goes next: along x, along z, or nowhere since it stands in a hollow. */
const WAYS = { NONE: 0, LEFT: 1, RIGHT: 2, BACK: 3, FRONT: 4, UP: 5, DOWN: 6, HOLLOW: 8 };
/** How fast water runs along a surface, and how fast rain falls, in m/s. */
const RUN = 0.4;
const RAIN = 5;
const MOST = 3;

export const LANDED = 1;
export const INSIDE = 2;
const ASLEEP = 4;

const G = 9.81;

/**
 * For each free cube, the next one on its best way out, and whether it lies in a hollow. As `rims` in blender/flow.mjs, which only says how high
 * water has to rise, by a flood from outside that takes the lowest row first.
 */
export function waysOut({ n: [nx, ny, nz] }: Pick<Frame, 'n'>, kind: Uint8Array, out?: Uint8Array) {
	const sy = nx;
	const sz = nx * ny;
	const way = out?.length === kind.length ? out.fill(0) : new Uint8Array(kind.length);
	let now = new Int32Array(1 << 18);
	let next = new Int32Array(1 << 18);
	let count = 0;
	let later = 0;
	const grown = (list: Int32Array) => {
		const more = new Int32Array(list.length * 2);
		more.set(list);
		return more;
	};
	const { LEFT, RIGHT, BACK, FRONT, UP, DOWN, HOLLOW } = WAYS;
	/** `to`: the way from `i` toward the one that found it. 7 is out of the grid. */
	const open = (i: number, to: number) => {
		if (way[i] || kind[i]) return;
		way[i] = to;
		if (count === now.length) now = grown(now);
		now[count++] = i;
	};
	for (let level = 0; level < ny; level++) {
		[now, next] = [next, now];
		// They were free and unseen when they were put here, but may have been reached since.
		const waiting = later;
		count = 0;
		later = 0;
		for (let k = 0; k < waiting; k++) {
			const i = now[k];
			if (way[i]) continue;
			way[i] = DOWN;
			now[count++] = i;
		}
		const base = level * sy;
		if (level === 0)
			for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) open(base + z * sz + x, 7);
		for (let x = 0; x < nx; x++) (open(base + x, 7), open(base + (nz - 1) * sz + x, 7));
		for (let z = 0; z < nz; z++) (open(base + z * sz, 7), open(base + z * sz + nx - 1, 7));
		for (let k = 0, top = level === ny - 1; k < count || top; k++) {
			if (k >= count) {
				// Last of all, what only opens to the top.
				top = false;
				for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) open(base + z * sz + x, 7);
				if (k >= count) break;
			}
			const i = now[k];
			const x = i % nx;
			const z = (i / sz) | 0;
			const y = ((i - z * sz) / nx) | 0;
			const deep = y < level ? HOLLOW : 0;
			if (deep) way[i] |= HOLLOW;
			if (x) open(i - 1, RIGHT);
			if (x < nx - 1) open(i + 1, LEFT);
			if (z) open(i - sz, FRONT);
			if (z < nz - 1) open(i + sz, BACK);
			if (y) open(i - sy, UP);
			if (y < ny - 1 && !way[i + sy] && !kind[i + sy]) {
				if (y < level) open(i + sy, DOWN);
				else {
					if (later === next.length) next = grown(next);
					next[later++] = i + sy;
				}
			}
		}
	}
	return way;
}

export function unbits(bits: Uint8Array, size: number, out = new Uint8Array(size)) {
	for (let i = 0; i < size; i++) out[i] = (bits[i >> 3] >> (i & 7)) & 1;
	return out;
}

/** Small, fast, and the same each time for the same seed. */
export function dice(seed: number) {
	let a = seed >>> 0;
	return () => {
		a = (a + 0x6d2b79f5) | 0;
		let t = Math.imul(a ^ (a >>> 15), 1 | a);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
}

export interface Rainfall {
	/** Liters per square meter and hour, over all of it. */
	mm?: number;
	/** m/s that the wind blows toward the car's left and its front. */
	wind?: [number, number];
	/** Liters per second from a hose, at a place in mm, `wide` mm across. */
	hose?: { at: Spot; liters: number; wide: number };
	/** Liters per second, spread over these cubes. */
	line?: { cubes: Int32Array; liters: number };
}

export class Water {
	readonly frame: Frame;
	/** So many drops fill a cube. */
	readonly full: number;
	/** Milliliters in a drop. */
	readonly ml: number;
	/** Seconds that one tick stands for. */
	readonly tick: number;
	readonly #size: number;
	#kind: Uint8Array;
	#way: Uint8Array;
	/** How many drops are in each cube, those in the air left out. */
	readonly #many: Uint8Array;
	readonly #random: () => number;
	readonly #most: number;
	/** The lowest row that still counts. */
	readonly #gone: number;
	readonly #dry: { from: Spot; to: Spot }[];

	/** By drop: its cube or -1, its speed in cubes per tick, how long it has looked for a way in vain, and what it is. */
	readonly cube: Int32Array;
	readonly #speed: Float32Array;
	readonly #part: Float32Array;
	readonly #tired: Uint8Array;
	readonly what: Uint8Array;
	/** Drops slide sideways in the wind: how far between two cubes they are, along x and z. */
	readonly #aside: Float32Array;
	readonly #free: Int32Array;
	#frees: number;
	/** All drops up to here may be in use. */
	high = 0;

	poured = 0;
	/** Ran off, and fell past without touching anything. */
	gone = 0;
	missed = 0;
	/** There's more water than it can follow, so no more comes. */
	crowded = false;
	/** Drops that got into a place that should stay dry, by place. */
	readonly inside: number[];
	#owed = 0;
	#wind: [number, number] = [0, 0];

	constructor(
		frame: Frame,
		kind: Uint8Array,
		{
			most = 60000,
			gone = -Infinity,
			dry = [],
			seed = 1,
			full = 8
		}: {
			full?: number;
			most?: number;
			gone?: number;
			dry?: { box: [Spot, Spot] }[];
			seed?: number;
		} = {}
	) {
		this.frame = frame;
		this.#size = kind.length;
		this.full = full;
		this.ml = frame.h ** 3 / full / 1000;
		this.tick = frame.h / 1000 / RUN;
		this.#kind = kind;
		this.#way = waysOut(frame, kind);
		this.#many = new Uint8Array(kind.length);
		this.#random = dice(seed);
		this.#most = most;
		this.#gone = Math.floor((gone - frame.low[1]) / frame.h);
		this.#dry = dry.map(({ box: [a, b] }) => ({ from: this.#at(a), to: this.#at(b) }));
		this.inside = dry.map(() => 0);
		this.cube = new Int32Array(most).fill(-1);
		this.#speed = new Float32Array(most);
		this.#part = new Float32Array(most);
		this.#aside = new Float32Array(most * 2);
		this.#tired = new Uint8Array(most);
		this.what = new Uint8Array(most);
		this.#free = Int32Array.from({ length: most }, (_, k) => most - 1 - k);
		this.#frees = most;
	}

	#at(p: Spot): Spot {
		return p.map((v, k) => Math.floor((v - this.frame.low[k]) / this.frame.h)) as Spot;
	}
	/** The cube at a place in mm, or -1 outside. */
	index(p: Spot) {
		const [x, y, z] = this.#at(p);
		const [nx, ny, nz] = this.frame.n;
		return x < 0 || y < 0 || z < 0 || x >= nx || y >= ny || z >= nz ? -1 : x + nx * (y + ny * z);
	}
	/** On the car, and still in the air. */
	get on() {
		return this.#most - this.#frees;
	}

	/** Other walls, such as with a door open. Water where a wall is now gets out of its way. */
	setWalls(kind: Uint8Array) {
		this.#kind = kind;
		this.#way = waysOut(this.frame, kind, this.#way);
		for (let k = 0; k < this.high; k++) {
			const i = this.cube[k];
			if (i < 0) continue;
			this.what[k] &= ~ASLEEP;
			this.#tired[k] = 0;
			if (!kind[i]) continue;
			this.#leave(k);
			const near = this.#near(i);
			if (near < 0) this.#end(k);
			else this.#enter(k, near);
		}
	}
	#near(i: number) {
		const [nx, ny] = this.frame.n;
		const steps = [1, -1, nx * ny, -nx * ny, nx, -nx];
		for (let far = 1; far < 12; far++)
			for (const step of steps) {
				const j = i + step * far;
				if (j >= 0 && j < this.#size && !this.#kind[j] && this.#many[j] < this.full) return j;
			}
		return -1;
	}
	clear() {
		for (let k = 0; k < this.high; k++) if (this.cube[k] >= 0) (this.#leave(k), this.#drop(k));
		this.high = 0;
		this.poured = this.gone = this.missed = this.#owed = 0;
		this.inside.fill(0);
	}

	#leave(k: number) {
		if (this.what[k] & LANDED) this.#many[this.cube[k]]--;
	}
	#enter(k: number, i: number) {
		this.cube[k] = i;
		if (this.what[k] & LANDED) this.#many[i]++;
	}
	#drop(k: number) {
		this.cube[k] = -1;
		this.#free[this.#frees++] = k;
	}
	#end(k: number) {
		this.gone++;
		this.#drop(k);
	}
	/** It never touched anything. */
	#miss(k: number) {
		this.missed++;
		this.#drop(k);
	}
	#new(i: number, what: number, speed: number) {
		this.crowded = !this.#frees;
		if (this.crowded) return -1;
		const k = this.#free[--this.#frees];
		if (k >= this.high) this.high = k + 1;
		this.poured++;
		this.what[k] = what;
		this.#speed[k] = speed;
		this.#part[k] = 0;
		this.#aside[k * 2] = this.#aside[k * 2 + 1] = 0;
		this.#tired[k] = 0;
		this.#enter(k, i);
		return k;
	}

	/** Lets as much fall as belongs to one tick. */
	pour({ mm = 0, wind = [0, 0], hose, line }: Rainfall) {
		const { n, h } = this.frame;
		const [nx, ny, nz] = n;
		const random = this.#random;
		const fall = (RAIN * this.tick * 1000) / h;
		this.#wind = wind.map((v) => v / RAIN) as [number, number];
		if (mm) {
			// Slanted rain also comes in through the sides, so it falls on a bigger field.
			const [wx, wz] = this.#wind;
			const lean = [Math.abs(wx) * ny, Math.abs(wz) * ny];
			const wide = nx + lean[0];
			const long = nz + lean[1];
			const area = (wide * long * h * h) / 1e6;
			this.#owed += ((mm * area) / 3600) * this.tick * (1000 / this.ml);
			while (this.#owed >= 1) {
				this.#owed--;
				let x = random() * wide - (wx > 0 ? lean[0] : 0);
				let z = random() * long - (wz > 0 ? lean[1] : 0);
				// Down along its way until it's over the grid.
				let down = 0;
				if (x < 0) down = Math.max(down, -x / wx);
				if (x >= nx) down = Math.max(down, (nx - 0.001 - x) / wx);
				if (z < 0) down = Math.max(down, -z / wz);
				if (z >= nz) down = Math.max(down, (nz - 0.001 - z) / wz);
				x += wx * down;
				z += wz * down;
				const y = Math.floor(ny - 1 - down);
				if (y < 0 || x < 0 || z < 0 || x >= nx || z >= nz) continue;
				const i = Math.floor(x) + nx * (y + ny * Math.floor(z));
				if (this.#kind[i]) continue;
				const k = this.#new(i, 0, fall);
				// Not all at the same height.
				if (k >= 0) this.#part[k] = -random() * fall;
			}
		}
		const pieces = hose ?? line;
		if (!pieces) return;
		this.#owed += pieces.liters * this.tick * (1000 / this.ml);
		// What doesn't find a place now comes a bit later, but doesn't pile up.
		this.#owed = Math.min(this.#owed, 4000);
		for (let tries = Math.ceil(this.#owed) * 3; tries > 0 && this.#owed >= 1; tries--) {
			let i: number;
			if (hose) {
				const a = random() * 6.2832;
				const r = (Math.sqrt(random()) * hose.wide) / 2;
				i = this.index([hose.at[0] + r * Math.cos(a), hose.at[1], hose.at[2] + r * Math.sin(a)]);
			} else i = line!.cubes[Math.floor(random() * line!.cubes.length)];
			if (i < 0 || this.#kind[i] || this.#many[i] >= this.full) continue;
			if (this.#new(i, LANDED, 0.5) < 0) break;
			this.#owed--;
		}
	}

	/** One step for all drops. */
	step() {
		const { n } = this.frame;
		const [nx, ny, nz] = n;
		const sy = nx;
		const sz = nx * ny;
		const FULL = this.full;
		const kind = this.#kind;
		const many = this.#many;
		const faster = (G * this.tick * this.tick * 1000) / this.frame.h;
		const most = (MOST * this.tick * 1000) / this.frame.h;
		const random = this.#random;
		const [wx, wz] = this.#wind;
		for (let k = 0; k < this.high; k++) {
			let i = this.cube[k];
			if (i < 0) continue;
			const what = this.what[k];
			if (what & ASLEEP) {
				// It wakes when there's room below it again.
				if (kind[i - sy] || many[i - sy] >= FULL) continue;
				this.what[k] = what & ~ASLEEP;
				this.#tired[k] = 0;
			}
			if (!(what & LANDED)) {
				this.#fly(k, i, wx, wz);
				continue;
			}
			if (i < sy || kind[i - sy] || many[i - sy] >= FULL) {
				const z = (i / sz) | 0;
				const y = ((i - z * sz) / nx) | 0;
				if (!y || y <= this.#gone) {
					(this.#leave(k), this.#end(k));
					continue;
				}
				// On something: along it.
				this.#speed[k] = 0;
				const x = i % nx;
				const way = this.#way[i];
				let to = way & 7;
				const hollow = !!(way & WAYS.HOLLOW);
				const still = hollow || !to || to > 4;
				if (!x || x === nx - 1 || !z || z === nz - 1) {
					(this.#leave(k), this.#end(k));
					continue;
				}
				// A quarter of them stray, so that water spreads and doesn't run in one line.
				if (still || random() < 0.25) to = 1 + ((random() * 4) | 0);
				const j = i + (to === 1 ? -1 : to === 2 ? 1 : to === 3 ? -sz : sz);
				if (kind[j] || many[j] >= FULL) {
					if (this.#tired[k] < 250) this.#tired[k]++;
				} else {
					many[i]--;
					many[j]++;
					this.cube[k] = j;
					i = j;
					if (still && this.#tired[k] < 250) this.#tired[k]++;
				}
				// In a hollow that's full up to here, there's nothing more to find.
				if (hollow && this.#tired[k] >= 240) this.what[k] |= ASLEEP;
			} else {
				this.#speed[k] = Math.min(this.#speed[k] + faster, most);
				this.#part[k] += Math.max(this.#speed[k], 0.5);
				let steps = this.#part[k] | 0;
				this.#part[k] -= steps;
				if (steps) many[i]--;
				else continue;
				// The row below the lowest one would be another layer's highest.
				let row = ((i / nx) | 0) % ny;
				while (steps-- && row && !kind[i - sy] && many[i - sy] < FULL) ((i -= sy), row--);
				many[i]++;
				this.cube[k] = i;
				this.#tired[k] = 0;
				if (!row || row <= this.#gone) {
					(this.#leave(k), this.#end(k));
					continue;
				}
			}
			if (!(what & INSIDE) && this.#dry.length) this.#look(k, i);
		}
		while (this.high && this.cube[this.high - 1] < 0) this.high--;
	}
	/** Through the air, until it meets something. */
	#fly(k: number, i: number, wx: number, wz: number) {
		const [nx, ny, nz] = this.frame.n;
		const sz = nx * ny;
		const kind = this.#kind;
		this.#part[k] += this.#speed[k];
		let steps = Math.max(0, this.#part[k] | 0);
		this.#part[k] -= steps;
		let landed = false;
		while (steps-- && !landed) {
			for (let axis = 0; axis < 2 && !landed; axis++) {
				const at = k * 2 + axis;
				const wide = axis ? nz : nx;
				this.#aside[at] += axis ? wz : wx;
				while (Math.abs(this.#aside[at]) >= 1) {
					const by = Math.sign(this.#aside[at]);
					this.#aside[at] -= by;
					const next = (axis ? (i / sz) | 0 : i % nx) + by;
					if (next < 0 || next >= wide) return this.#miss(k);
					const j = i + by * (axis ? sz : 1);
					landed = !!kind[j];
					if (landed) break;
					i = j;
				}
			}
			if (landed) break;
			const y = ((i / nx) | 0) % ny;
			if (!y || y <= this.#gone) return this.#miss(k);
			if (kind[i - nx] || this.#many[i - nx] >= this.full) landed = true;
			else i -= nx;
		}
		this.cube[k] = i;
		if (!landed) return;
		// Where it's full, it goes on top.
		while (this.#many[i] >= this.full && i + nx < this.#size && !kind[i + nx]) i += nx;
		if (this.#many[i] >= this.full) return this.#end(k);
		this.what[k] |= LANDED;
		this.#speed[k] = 0;
		this.#enter(k, i);
		this.#look(k, i);
	}
	#look(k: number, i: number) {
		const [nx, ny] = this.frame.n;
		const x = i % nx;
		const z = (i / (nx * ny)) | 0;
		const y = ((i / nx) | 0) % ny;
		for (let one = 0; one < this.#dry.length; one++) {
			const { from, to } = this.#dry[one];
			if (x < from[0] || x > to[0] || y < from[1] || y > to[1] || z < from[2] || z > to[2])
				continue;
			this.what[k] |= INSIDE;
			this.inside[one]++;
			return;
		}
	}

	/** Where every drop is, in meters, with 0 for what's no more: `[x, y, z, 0 none, 1 in the air, 2 on the car, 3 where it should be dry]`. */
	write(out: Float32Array) {
		const { n, h, low } = this.frame;
		const [nx, ny] = n;
		const sz = nx * ny;
		for (let k = 0, at = 0; k < this.high; k++, at += 4) {
			const i = this.cube[k];
			if (i < 0) {
				out[at + 3] = 0;
				continue;
			}
			const what = this.what[k];
			// Each keeps a place of its own within its cube, so that they don't line up.
			const a = ((k * 0.7548777) % 1) * 0.9 - 0.45;
			const b = ((k * 0.5698403) % 1) * 0.9 - 0.45;
			const c = ((k * 0.3819661) % 1) * 0.6 - 0.45;
			out[at] = (low[0] + ((i % nx) + 0.5 + a) * h) / 1000;
			out[at + 1] = (low[1] + ((((i / nx) | 0) % ny) + 0.5 + c) * h) / 1000;
			out[at + 2] = (low[2] + (((i / sz) | 0) + 0.5 + b) * h) / 1000;
			out[at + 3] = what & INSIDE ? 3 : what & LANDED ? 2 : 1;
		}
		return this.high;
	}
}
