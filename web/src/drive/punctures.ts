/**
 * What punctures a tire, and what comes after: hedgehogs beside the road, a few nails at roadworks, the flat tire, and the one spare. What a flat
 * tire does to the car is in `driving.ts`. Hedgehogs never get hurt: whatever touches one, it rolls aside as a ball, looks offended, and leaves.
 */
import type { Game } from './game';
import { pocketAt, POCKETS } from './land';
import { clamp, mix, random, toward } from './random';
import { TUNE } from './tune';

export type SpikeKind = 'hedgehog' | 'nails' | 'plank';
/** `rolls` is after a wheel met it, and `sulks` is what it thinks of that. */
export type Doing = 'walks' | 'sniffs' | 'curls' | 'rolls' | 'sulks' | 'leaves';
export interface Spike {
	id: number;
	kind: SpikeKind;
	s: number;
	d: number;
	x: number;
	z: number;
	/** Radians to the left of the road's way, and of +z. */
	turn: number;
	heading: number;
	/** Its look, 0 to 1. */
	look: number;
	doing: Doing;
	/** Seconds in this state. */
	since: number;
	/** m/s over the ground, for its feet. */
	pace: number;
	/** 0 is on its feet, 1 is a ball. */
	curl: number;
	/** How far it has rolled, in m, along the road and to the left, and how fast it still does. */
	rolled: { s: number; d: number };
	shove: { s: number; d: number };
	/** Where it wants to go. */
	goal: { s: number; d: number };
	/** Where it lives: along the road, and from where to where across it. */
	home: { s: number; near: number; far: number };
	/** It has punctured a tire, and does that only once. */
	pricked: boolean;
}
export interface Tire {
	/** Front left, front right, rear left, rear right. */
	wheel: number;
	by: SpikeKind;
	doing: 'flat' | 'changing' | 'spare';
	/** Seconds in this state. */
	since: number;
}

/** Half as far as a wheel's middle can be from it and still meet it, along the road and across: half a tire is 0.1 of that. */
const REACH: Record<SpikeKind, [number, number]> = {
	hedgehog: [0.2, 0.19],
	nails: [0.4, 0.34],
	plank: [0.55, 0.24]
};
/** Seconds: until the new wheel is on, and until one drives again. The page is dark in between. */
export const CHANGE = { on: 1.2, done: 2.3 };
/** An offended hedgehog, and the land around it, stays until it's that far behind, in m. */
export const OFFENDED = 230;
/** How fast a rolling ball gets slower, in m/s². */
export const SLOWS = 3.4;
/** The pressure lamp comes on below that share of the air. Toyota gives no number, and US rules ask for 0.75. */
const LOW = 0.75;

export class Punctures {
	all: Spike[] = [];
	tire?: Tire;
	/** Counts what comes and goes, so that the picture knows when to look. */
	version = 0;
	readonly #game: Game;
	readonly #end: () => void;
	readonly #next: () => number;
	#ids = 0;
	#planned: number;
	/** Where the wheels were a step ago. */
	#were: { x: number; z: number }[] = [];

	constructor(game: Game, seed: number, end: () => void) {
		this.#game = game;
		this.#end = end;
		this.#next = random(seed ^ 0x2c1b3c6d);
		this.#planned = mix(260, 700, this.#next());
	}

	/** On another road, or somewhere else on this one, there are none yet. The flat tire stays. */
	clear(s: number) {
		this.all = [];
		this.#were = [];
		this.#planned = s + mix(200, 500, this.#next());
		this.version++;
	}
	/** Whether the car's lamp for low pressure is on. It stays on without blinking: blinking means that the system itself is broken (owner's manual). */
	get lamp() {
		return this.#game.car.corners.some(({ air, spare }) => !spare && air < LOW);
	}
	/** A hedgehog that has something to say about a wheel, until it's on its way. */
	get offended() {
		if (this.#game.phase !== 'driving' || this.changing) return;
		return this.all.find(
			({ kind, pricked, doing, since }) =>
				kind === 'hedgehog' && pricked && !(doing === 'leaves' && since > 4)
		);
	}
	/** Whether somebody is changing the wheel right now. */
	get changing() {
		return this.tire?.doing === 'changing';
	}
	/** Whether the spare can go on now: only on a car that stands. */
	get ready() {
		return this.tire?.doing === 'flat' && this.#game.car.pace < 0.3;
	}
	change() {
		if (!this.ready || this.#game.phase !== 'driving') return false;
		Object.assign(this.tire!, { doing: 'changing', since: 0 });
		return true;
	}
	/** A wheel loses its air. There's one spare, so the second time ends the run. */
	puncture(wheel: number, by: SpikeKind) {
		const { car, phase } = this.#game;
		const { leaks } = car.corners[wheel];
		if (leaks || phase !== 'driving') return;
		car.puncture(wheel);
		if (this.tire) {
			this.tire.by = by;
			this.#end();
		} else this.tire = { wheel, by, doing: 'flat', since: 0 };
	}

	add(kind: SpikeKind, s: number, d: number, more: Partial<Spike> = {}) {
		const one: Spike = {
			id: ++this.#ids,
			kind,
			s,
			d,
			x: 0,
			z: 0,
			turn: 0,
			heading: 0,
			look: this.#next(),
			doing: 'sniffs',
			since: 0,
			pace: 0,
			curl: 0,
			rolled: { s: 0, d: 0 },
			shove: { s: 0, d: 0 },
			goal: { s, d },
			home: { s, near: Math.abs(d) - 0.3, far: Math.abs(d) + 0.3 },
			pricked: false,
			...more
		};
		this.#put(one);
		this.all.push(one);
		this.version++;
		return one;
	}
	/** Now and then, something fell off a truck there, just outside the row of boards. */
	works(from: number, long: number) {
		if (this.#next() > TUNE.spikes.works) return;
		const kind = this.#next() < 0.6 ? 'nails' : 'plank';
		const s = from + long * mix(0.2, 0.9, this.#next());
		this.add(kind, s, 0.3, { turn: mix(-0.3, 0.3, this.#next()) });
	}
	#plan() {
		const { s, road, things } = this.#game;
		const next = this.#next;
		// Whatever blocks the road is planned further ahead, so it's known here.
		for (const far = s + 330; this.#planned < far;) {
			const at = this.#planned;
			// Whoever comes back from around something has no eye for the roadside.
			const blocked = things.some(
				(one) => !one.wish && one.kind !== 'elk' && at > one.s - 40 && at < one.s + 110
			);
			const near = pocketAt(road, Math.floor(at / POCKETS));
			if (!road.wild(at) || blocked || (near && Math.abs(near.s - at) < 45)) {
				this.#planned += 45;
				continue;
			}
			const [few, many] = TUNE.spikes.hedgehogs;
			this.#planned += mix(few, many, next());
			const side = next() < 0.7 ? -1 : 1;
			// On what the plow left beside the road, and sometimes right at its edge. No car in its lane gets there.
			const edge = next() < 0.45;
			const home = { s: at, near: edge ? 3.15 : 4.35, far: edge ? 3.9 : 5.1 };
			this.add('hedgehog', at, side * mix(home.near, home.far, next()), {
				home,
				turn: next() * 6.28
			});
		}
	}
	#put(one: Spike) {
		const { x, z, heading } = this.#game.road.place(one.s, one.d);
		Object.assign(one, { x, z, heading: heading + one.turn });
	}

	/** Moves all of them, and looks which wheel meets which. */
	step(dt: number) {
		this.#plan();
		const { car, s } = this.#game;
		const { tire } = this;
		if (tire) {
			const before = tire.since;
			tire.since += dt;
			if (tire.doing === 'changing') {
				if (before < CHANGE.on && tire.since >= CHANGE.on) car.fit(tire.wheel);
				if (tire.since >= CHANGE.done) Object.assign(tire, { doing: 'spare', since: 0 });
			}
		}
		for (const one of this.all) {
			if (one.kind === 'hedgehog') {
				this.#live(one, dt);
				this.#put(one);
			}
			if (Math.abs(one.s - s) < 8) this.#meet(one);
		}
		this.#were = car.corners.map(({ x, z }) => ({ x, z }));
		const many = this.all.length;
		const { offended } = this;
		this.all = this.all.filter(
			(one) => one.s > s - (one === offended ? OFFENDED : 60) && Math.abs(one.d) < 24
		);
		if (many !== this.all.length) this.version++;
	}
	#meet(one: Spike) {
		const { car } = this.#game;
		if (one.doing === 'rolls' || this.#were.length < 4) return;
		const [sin, cos] = [Math.sin(one.heading), Math.cos(one.heading)];
		// A ball is round, and has no way that it lies.
		const [long, wide] = REACH[one.kind];
		car.corners.forEach(({ x, z, load }, k) => {
			if (!load || car.pace < 0.2) return;
			const was = this.#were[k];
			const far = Math.hypot(x - was.x, z - was.z);
			if (far > 3) return;
			// Between two steps, a fast wheel is further on than the thing is long.
			for (let t = 0; t <= 1; t += 0.08 / Math.max(far, 0.08)) {
				const [u, v] = [mix(was.x, x, t) - one.x, mix(was.z, z, t) - one.z];
				if (Math.abs(u * sin + v * cos) > long || Math.abs(u * cos - v * sin) > wide) continue;
				if (!one.pricked) this.puncture(k, one.kind);
				one.pricked = true;
				if (one.kind !== 'hedgehog') return;
				// Out from under the car, and a bit along with it.
				const side = k % 2 ? -1 : 1;
				one.rolled = { s: 0, d: 0 };
				one.shove = { s: car.speed * 0.12, d: side * 3.6 };
				one.curl = 1;
				this.#do(one, 'rolls');
				return;
			}
		});
	}

	#do(one: Spike, what: Doing) {
		one.doing = what;
		one.since = 0;
	}
	#live(one: Spike, dt: number) {
		const { car } = this.#game;
		const next = this.#next;
		one.since += dt;
		const [dx, dz] = [car.x - one.x, car.z - one.z];
		const far = Math.hypot(dx, dz);
		const scared = car.pace > 0.7 && far < Math.max(9, car.pace * 1.2);
		const ball = one.doing === 'curls' || one.doing === 'rolls';
		one.curl = toward(one.curl, ball ? 1 : 0, dt * (ball ? 3.2 : 1.1));
		let [pace, way] = [0, one.turn];
		switch (one.doing) {
			case 'walks': {
				const [along, across] = [one.goal.s - one.s, one.goal.d - one.d];
				pace = 0.26;
				way = Math.atan2(across, along);
				if (Math.hypot(along, across) < 0.1 || one.since > 12) this.#do(one, 'sniffs');
				break;
			}
			case 'sniffs':
				if (one.since < 1.5 + 3 * one.look) break;
				one.goal = {
					s: one.home.s + mix(-3, 3, next()),
					d: Math.sign(one.d) * mix(one.home.near, one.home.far, next())
				};
				this.#do(one, 'walks');
				break;
			case 'curls':
				if (scared) one.since = 0;
				// One that has met a wheel has something to say first.
				if (one.since > (one.pricked ? 0.8 : 1.6)) this.#do(one, one.pricked ? 'sulks' : 'sniffs');
				break;
			case 'rolls': {
				const quick = Math.hypot(one.shove.s, one.shove.d);
				const less = Math.max(quick - SLOWS * dt, 0) / Math.max(quick, 1e-6);
				for (const to of ['s', 'd'] as const) {
					one.shove[to] *= less;
					one[to] += one.shove[to] * dt;
					one.rolled[to] += one.shove[to] * dt;
				}
				if (quick < 0.05) this.#do(one, 'curls');
				break;
			}
			case 'sulks':
				// It looks at who did that.
				way = Math.atan2(dx, dz) - (one.heading - one.turn);
				if (one.since > 4.5) this.#do(one, 'leaves');
				break;
			case 'leaves':
				pace = 0.42;
				way = (Math.sign(one.d) * Math.PI) / 2;
		}
		if (scared && one.doing !== 'rolls' && one.doing !== 'curls') this.#do(one, 'curls');
		// Curled up, it doesn't go anywhere.
		one.pace = toward(one.pace, one.curl > 0.1 ? 0 : pace, dt * 0.8);
		if (one.curl > 0.3) return;
		const off = Math.atan2(Math.sin(way - one.turn), Math.cos(way - one.turn));
		one.turn += clamp(off, -1.7 * dt, 1.7 * dt);
		one.s += Math.cos(one.turn) * one.pace * dt;
		one.d += Math.sin(one.turn) * one.pace * dt;
	}
}
