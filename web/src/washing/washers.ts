/**
 * The washers, live: what each pump pushes through its hoses, how far the water has come, and what leaves at the nozzles or where a part is off.
 *
 * Computed: the flow, from the pump's pressure, the hoses' length and width in the model, heights, and the nozzles' openings. What stands in a hose
 * moves on by it, and runs back or out by itself when the pump is off. `prepare/washers.ts` reads all shapes off the model.
 */
export type P = [number, number, number];
export interface Piece {
	/** The part's node. */
	node: string;
	/** Millimeters along the way. */
	from: number;
	to: number;
}
export interface Way {
	/** From the pump to the nozzle, in the car's millimeters, and how far the inner wall is there. */
	points: [number, number, number, number][];
	pieces: Piece[];
}
export interface Jet {
	from: P;
	way: P;
	/** The model's own body stands in the way, this many millimeters from the nozzle. */
	blocked?: { by: string; after: number };
}
/** Heights above a grid of `n` places along x and z, -1 where there's no glass. */
export interface Glass {
	x: number;
	z: number;
	step: number;
	n: [number, number];
	y: number[];
}
export interface Blade {
	halves: { node: string; ends: [P, P] }[];
}
export interface WasherPack {
	/** By the nozzle's node. */
	ways: Record<string, Way>;
	jets: Record<string, Jet>;
	/** The tank's lowest and highest places, in mm. */
	tank: [number, number];
	windshield: Glass;
	rear: Glass;
	blades: { front: Blade[]; rear: Blade[] };
}

/**
 * What no document gives us. `free`: sellers of pumps that replace the rear one's number (85330-60180) say 1,900 to 2,200 ml a minute. All others are
 * guesses: the pressure at which the pump can't push any more, in Pa, and each nozzle's opening in mm². The front one's slit in the model is far
 * wider than one that would make a jet.
 */
export const GUESS = {
	free: 2000 / 60,
	most: 2e5,
	opening: { 'washer-nozzle-right': 1.5, 'washer-nozzle-left': 1.5, 'washer-nozzle-rear': 2.3 }
} as Readonly<{ free: number; most: number; opening: Record<string, number> }>;

const WATER = 1000;
const G = 9.81;
const STICKY = 1e-3;
const VALVE = 'washer-valve';

/** One stretch without a fork. */
export class Line {
	readonly points: Way['points'];
	readonly pieces: Piece[];
	/** Up to each place: millimeters, ml, and what the friction grows with when the water runs smoothly and when it whirls. */
	readonly #along: number[] = [0];
	readonly #ml: number[] = [0];
	readonly #smooth: number[] = [0];
	readonly #whirl: number[] = [0];
	readonly nozzle?: string;
	/** How far the water stands, in mm. */
	filled = 0;
	/** ml a second now, backward below 0. */
	flow = 0;
	/** The part that's off: from there on, nothing comes. */
	off?: Piece;

	constructor(points: Way['points'], pieces: Piece[], nozzle?: string) {
		this.points = points;
		this.pieces = pieces;
		this.nozzle = nozzle;
		for (let k = 1; k < points.length; k++) {
			const [a, b] = [points[k - 1], points[k]];
			const long = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
			const wide = (a[3] + b[3]) / 1000;
			this.#along.push(this.#along[k - 1] + long);
			this.#ml.push(this.#ml[k - 1] + ((Math.PI / 4) * (wide * 1000) ** 2 * long) / 1000);
			this.#smooth.push(this.#smooth[k - 1] + long / 1000 / wide ** 4);
			this.#whirl.push(this.#whirl[k - 1] + long / 1000 / wide ** 4.75);
		}
	}
	get long() {
		return this.#along.at(-1)!;
	}
	/** Where it ends now: at its own end, or where a part is off. */
	get end() {
		return this.off?.from ?? this.long;
	}
	get full() {
		return this.filled >= this.end - 1e-6;
	}
	#read(from: number[], to: number[], at: number) {
		let [low, high] = [0, from.length - 1];
		if (at <= 0) return to[0];
		if (at >= from[high]) return to[high];
		while (high - low > 1) {
			const middle = (low + high) >> 1;
			if (from[middle] <= at) low = middle;
			else high = middle;
		}
		return to[low] + ((to[high] - to[low]) * (at - from[low])) / (from[high] - from[low] || 1);
	}
	mlAt = (mm: number) => this.#read(this.#along, this.#ml, mm);
	mmAt = (ml: number) => this.#read(this.#ml, this.#along, ml);
	/** Millimeters from the middle to the inner wall. */
	wideAt = (mm: number) =>
		this.#read(
			this.#along,
			this.points.map((p) => p[3]),
			mm
		);
	place(mm: number): P {
		return [0, 1, 2].map((j) =>
			this.#read(
				this.#along,
				this.points.map((p) => p[j]),
				mm
			)
		) as P;
	}
	/** Which way the hose looks there. */
	look(mm: number): P {
		const [a, b] = [this.place(mm - 4), this.place(mm + 1)];
		const long = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) || 1;
		return b.map((v, j) => (v - a[j]) / long) as P;
	}
	/** mm² of its opening. */
	get opening() {
		if (!this.off && this.nozzle) return GUESS.opening[this.nozzle];
		const k = this.#along.findIndex((v) => v >= this.end);
		return Math.PI * Math.max(this.points[Math.max(k, 0)][3], 1) ** 2;
	}
	/** Pa that `ml` a second lose up to where the water stands, and at the opening. */
	loss(ml: number) {
		const flow = ml * 1e-6;
		const smooth = ((128 * STICKY) / Math.PI) * this.#read(this.#along, this.#smooth, this.filled);
		const whirl =
			0.241 * WATER ** 0.75 * STICKY ** 0.25 * this.#read(this.#along, this.#whirl, this.filled);
		const out = this.full ? (WATER / 2) * (flow / (this.opening * 1e-6)) ** 2 : 0;
		return Math.max(smooth * flow, whirl * flow ** 1.75) + out;
	}
	add(ml: number) {
		this.filled = Math.min(this.mmAt(Math.max(this.mlAt(this.filled) + ml, 0)), this.end);
	}
}

/** Finds where a falling function gets to zero, between 0 and `most`. */
function zero(most: number, of: (x: number) => number) {
	if (of(0) <= 0) return 0;
	let [low, high] = [0, most];
	for (let k = 0; k < 26; k++) {
		const middle = (low + high) / 2;
		if (of(middle) > 0) low = middle;
		else high = middle;
	}
	return low;
}

export interface Mouth {
	at: P;
	look: P;
	/** ml and meters a second. */
	flow: number;
	speed: number;
	/** Only when it's a nozzle, and not a hole. */
	nozzle?: string;
}

/** One pump with all its hoses: a trunk, and behind the valve a branch to each nozzle. The rear one is only a trunk. */
export class Washer {
	readonly trunk: Line;
	readonly branches: Line[];
	readonly lines: Line[];
	/** All parts on the way, in the water's order. */
	readonly parts: string[];
	/** What closes when the pump stops, so that nothing runs back. */
	readonly valve: boolean;
	mouths: Mouth[] = [];

	/** `level`: how high the tank's water stands at the start, in mm. It stands as high in the hoses. */
	constructor(ways: Record<string, Way>, level: number) {
		const all = Object.entries(ways);
		const [, first] = all[0];
		const same = (k: number) =>
			all.every(([, { points }]) => points[k]?.join() === first.points[k]?.join());
		if (all.length === 1) {
			this.trunk = new Line(first.points, first.pieces, all[0][0]);
			this.branches = [];
		} else {
			let shared = 0;
			while (shared < first.points.length && same(shared)) shared++;
			const points = first.points.slice(0, shared);
			const { long } = new Line(points, []);
			const cut = (pieces: Piece[], from: number, to: number) =>
				pieces
					.filter((one) => one.to > from + 0.1 && one.from < to - 0.1)
					.map((one) => ({
						node: one.node,
						from: Math.max(one.from, from) - from,
						to: Math.min(one.to, to) - from
					}));
			this.trunk = new Line(points, cut(first.pieces, 0, long));
			this.branches = all.map(
				([nozzle, way]) =>
					new Line(way.points.slice(shared - 1), cut(way.pieces, long, Infinity), nozzle)
			);
		}
		this.lines = [this.trunk, ...this.branches];
		this.parts = [...new Set(this.lines.flatMap(({ pieces }) => pieces.map(({ node }) => node)))];
		this.valve = this.parts.includes(VALVE);
		this.take([], level);
	}
	/** Takes parts off, or puts all back with none. The hoses start empty again, up to where the tank's level stands in them. */
	take(nodes: readonly string[], level: number) {
		for (const line of this.lines) {
			line.off = line.pieces.find(({ node }) => nodes.includes(node));
			line.filled = line.flow = 0;
		}
		this.mouths = [];
		const { trunk } = this;
		const high = trunk.points.findIndex((p) => p[1] >= level);
		trunk.filled =
			high < 0
				? trunk.end
				: Math.min(new Line(trunk.points.slice(0, high + 1), []).long, trunk.end);
	}
	/** Whether the valve holds what's in the hoses while the pump rests. */
	get held() {
		return this.valve && !this.trunk.off;
	}
	/** The way that water still has to go to the nearest opening, as a share. */
	get come() {
		if (this.trunk.off || !this.branches.length) return this.trunk.filled / (this.trunk.end || 1);
		const near = this.branches.reduce((a, b) => (a.end < b.end ? a : b));
		return (this.trunk.filled + near.filled) / (this.trunk.end + near.end);
	}
	/** The part that the water is in, the farthest one. */
	get reached() {
		const line = this.branches.findLast(({ filled }) => filled > 0) ?? this.trunk;
		return line.pieces.findLast(({ from }) => from <= line.filled)?.node;
	}

	/** Runs for `seconds`. `level`: the tank's, in mm, or nothing when it's empty. Returns the ml that left the tank, below 0 when it got some back. */
	step(seconds: number, on: boolean, level: number | undefined): number {
		let used = 0;
		const steps = Math.max(1, Math.ceil(seconds / 0.01));
		for (let k = 0; k < steps; k++) used += this.#step(seconds / steps, on, level);
		this.mouths = this.lines.flatMap((line) => {
			if (
				!line.full ||
				line.flow <= 0.05 ||
				(line === this.trunk && !line.off && line.nozzle === undefined)
			)
				return [];
			return [
				{
					at: line.place(line.end),
					look: line.look(line.end),
					flow: line.flow,
					speed: line.flow / line.opening,
					...(line.off ? {} : { nozzle: line.nozzle })
				}
			];
		});
		return used;
	}
	#step(seconds: number, on: boolean, level: number | undefined): number {
		for (const line of this.lines) line.flow = 0;
		if (level === undefined || (!on && this.held)) return 0;
		const { trunk, branches } = this;
		const { free, most } = GUESS;
		const push = (ml: number) => (on ? most * Math.max(0, 1 - ml / free) : 0);
		const rise = (line: Line) => {
			const [, y] = line.place(line.filled);
			return (WATER * G * (level - y)) / 1000;
		};
		if (!trunk.full || !branches.length || trunk.off) {
			const by = rise(trunk);
			if (by < 0 && !on) {
				// A little pump that rests is an open way.
				trunk.flow = -zero(200, (ml) => -by - trunk.loss(ml));
				if (trunk.full) trunk.filled = trunk.end - 0.01;
			} else trunk.flow = zero(200, (ml) => push(ml) + by - trunk.loss(ml));
			const before = trunk.mlAt(trunk.filled);
			trunk.add(trunk.flow * seconds);
			// Less than a drop of a step moves it any more: it stands.
			if (Math.abs(trunk.flow) < 0.02) trunk.flow = 0;
			return trunk.flow < 0 ? trunk.mlAt(trunk.filled) - before : trunk.flow * seconds;
		}
		// What the fork's pressure sends into each branch has to be what the trunk brings.
		const each = (pressure: number) =>
			branches.map((line) => {
				const [, y] = line.place(line.filled);
				const by = pressure - (WATER * G * (y - trunk.place(trunk.end)[1])) / 1000;
				return zero(200, (ml) => by - line.loss(ml));
			});
		const by = rise(trunk);
		trunk.flow = zero(200, (ml) => {
			const pressure = push(ml) + by - trunk.loss(ml);
			return each(pressure).reduce((sum, one) => sum + one, 0) - ml;
		});
		each(push(trunk.flow) + by - trunk.loss(trunk.flow)).forEach((ml, k) => {
			branches[k].flow = ml;
			branches[k].add(ml * seconds);
		});
		return trunk.flow * seconds;
	}
}
