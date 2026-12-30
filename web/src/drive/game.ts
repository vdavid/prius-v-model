/**
 * The game without its picture: the car on its road, and what comes toward it. `step` moves everything by a moment, so tests can drive it too.
 */
import { Driving, type Ground, type Input } from './driving';
import { touch, type Box } from './hits';
import { height, plot, POCKETS, pocketAt, pocket, TILE, type Plot } from './land';
import { Patrol } from './patrol';
import { clamp, mix, noise, random, smooth, toward } from './random';
import { hardness, HALF, LANE, Road } from './road';
import { REAL } from './real';
import { TUNE } from './tune';

export type Kind = 'car' | 'lorry' | 'tractor' | 'truck' | 'board' | 'digger' | 'elk' | 'police';
/** `young` is a bull with small antlers, and `shed` one that has lost them, as most have by late December. */
export type ElkForm = 'bull' | 'young' | 'shed' | 'cow' | 'calf';
export interface Thing {
	id: number;
	kind: Kind;
	s: number;
	d: number;
	/** Along the road, in m/s: negative comes toward the car. */
	speed: number;
	/** What it would like to drive. */
	wish: number;
	/** For elk: across the road, in m/s to the left. `speed` is then how much of it, from 0 to 1. */
	across: number;
	form?: ElkForm;
	/** For police: blue lights are on. */
	blue?: boolean;
	/** How it stands, against the road, in radians. */
	turn?: number;
	/** Where on the road it stops to look, and for how many seconds. */
	stops?: { d: number; for: number };
	wakes: number;
	box: Box;
	/** Its look, 0 to 1. */
	look: number;
	brakes: boolean;
}
export type SignKind =
	| 'elk'
	| 'works'
	| 'bend-left'
	| 'bend-right'
	| 'limit-50'
	| 'limit-80'
	| 'parking'
	| 'arrow-left'
	| 'arrow-right'
	| 'triangle';
export interface Sign {
	id: number;
	kind: SignKind;
	s: number;
	d: number;
}
export type End = Kind | 'tree' | 'rock' | 'house' | 'bales';
export type Phase = 'ready' | 'driving' | 'ending' | 'over';

const HALVES: Record<Kind, [number, number]> = {
	car: [2.4, 0.9],
	lorry: [5, 1.25],
	tractor: [2.35, 0.88],
	truck: [4.6, 1.22],
	board: [0.12, 0.16],
	digger: [2.7, 1.15],
	elk: [1.15, 0.35],
	police: [2.47, 0.93]
};
const STILL: ReadonlySet<Kind> = new Set(['truck', 'board', 'digger']);
/** How far ahead things are made, beyond what one can see. */
const AHEAD = 460;
const BEHIND = 60;
/** How long the car takes to come to rest after a hit. */
const SOFT = 1.5;

export class Game {
	readonly road: Road;
	readonly car = new Driving();
	things: Thing[] = [];
	signs: Sign[] = [];
	phase: Phase = 'ready';
	end?: End;
	/** Seconds since the start, and since the hit. */
	time = 0;
	since = 0;
	/** Where the car is on the road, and how far to the left. */
	s = 0;
	d = -LANE;
	/** Meters, only what's driven forward along the road. */
	distance = 0;
	ground: Ground = { slope: 0, snow: 0, curve: 0 };
	/** Counts what was made and taken away, so that the picture knows when to look. */
	version = 0;
	readonly patrol: Patrol;
	readonly #next: () => number;
	readonly #plots = new Map<string, Plot>();
	#ids = 0;
	#planned = 420;
	#kinds: Kind[] = [];
	#bend = 0;
	#limit = 60;
	#pocket = 0;
	/** Where 50 is allowed, from and to. */
	#slow: [number, number][] = [];
	#oncoming = 6;

	constructor(seed: number) {
		this.road = new Road(seed);
		this.patrol = new Patrol(this, seed);
		this.#next = random(seed ^ 0x5bd1e995);
		const { x, z, heading } = this.road.place(8, -LANE);
		Object.assign(this.car, { x, z, heading });
		this.s = 8;
		this.#plan();
	}

	/** The land's squares, kept while the car is near. */
	plot(i: number, j: number): Plot {
		const key = `${i}|${j}`;
		const known = this.#plots.get(key);
		if (known) return known;
		if (this.#plots.size > 260) this.#plots.clear();
		const made = plot(this.road, i, j);
		this.#plots.set(key, made);
		return made;
	}
	/** 0 to 1: it snows for a while now and then. */
	get snowing() {
		return smooth(0.52, 0.72, noise(this.s, 0, 900, 40)) * smooth(300, 700, this.s);
	}

	// ---------------------------------------------------------------- What comes

	add(kind: Kind, s: number, d: number, more: Partial<Thing> = {}) {
		const small = more.form === 'calf' ? 0.72 : 1;
		const [long, wide] = HALVES[kind].map((half) => half * small);
		const thing: Thing = {
			id: ++this.#ids,
			kind,
			s,
			d,
			speed: 0,
			wish: 0,
			across: 0,
			wakes: 0,
			look: this.#next(),
			brakes: false,
			...more,
			box: { x: 0, z: 0, heading: 0, long, wide }
		};
		this.#put(thing);
		this.things.push(thing);
		this.version++;
		return thing;
	}
	/** How fast one may drive there, in km/h. */
	limit(s: number) {
		return this.#slow.some(([from, to]) => s > from && s < to) ? 50 : 80;
	}
	#sign(kind: SignKind, s: number, d = -HALF - 1.6) {
		// None in the middle of a lay-by.
		if (pocket(this.road, s, d) > 0.1) s -= 45;
		if (s < this.s + 30) return;
		this.signs.push({ id: ++this.#ids, kind, s, d });
		this.version++;
	}
	#put(thing: Thing) {
		const { x, z, heading } = this.road.place(thing.s, thing.d);
		thing.box.x = x;
		thing.box.z = z;
		thing.box.heading =
			thing.kind === 'elk'
				? heading + (thing.turn ?? (Math.sign(thing.across) * Math.PI) / 2)
				: heading + (thing.wish < 0 ? Math.PI : 0) + (thing.turn ?? 0);
	}
	/** Makes what stands on the road, up to as far as it matters. */
	#plan() {
		const far = this.s + AHEAD;
		this.road.reach(far + 400);
		for (; this.#bend < this.road.bends.length; this.#bend++) {
			const { from, to, radius, left } = this.road.bends[this.#bend];
			if (from > far + 200) break;
			if (radius > 230) continue;
			this.#sign(left ? 'bend-left' : 'bend-right', from - 110);
			// Arrows stand on the outside.
			for (let s = from + 25; s < to - 15; s += 22)
				this.#sign(left ? 'arrow-left' : 'arrow-right', s, (left ? -1 : 1) * (HALF + 1.5));
		}
		for (; this.#limit < far; this.#limit += 1900) this.#sign('limit-80', this.#limit);
		for (; this.#pocket * POCKETS < far; this.#pocket++) {
			const spot = pocketAt(this.road, this.#pocket);
			if (!spot || spot.s < this.s + 60) continue;
			const { s, side, holds } = spot;
			if (side < 0) this.#sign('parking', s - 34);
			if (holds === 'nothing') continue;
			// It looks at those who come.
			const turn = holds === 'police' ? side * 0.16 : side > 0 ? Math.PI : 0;
			this.add(holds, s + 4, side * (HALF + 2.2), { turn });
		}
		while (this.#planned < far) {
			// Where somebody stands in a lay-by, there's enough to look at.
			const near = pocketAt(this.road, Math.floor(this.#planned / POCKETS));
			if (
				near &&
				near.holds !== 'nothing' &&
				this.#planned > near.s - 230 &&
				this.#planned < near.s + 110
			)
				this.#planned = near.s + 110;
			const at = this.#planned;
			const hard = hardness(at);
			const [few, many] = TUNE.others.gap;
			this.#planned += this.#block(at) + mix(few, many, hard) * mix(0.7, 1.3, this.#next());
		}
	}
	/** Something in the way. Gives its length. */
	#block(s: number): number {
		// Each comes once before any comes again.
		if (!this.#kinds.length) {
			const all: Kind[] =
				s < 1000 ? ['truck', 'elk', 'tractor'] : ['truck', 'elk', 'digger', 'tractor', 'elk'];
			for (; all.length;) this.#kinds.push(...all.splice(Math.floor(this.#next() * all.length), 1));
		}
		const kind = this.#kinds.shift()!;
		if (kind === 'truck') {
			this.add('truck', s, -3.05);
			this.#sign('triangle', s - 70, -HALF + 0.35);
			return 20;
		}
		if (kind === 'tractor') {
			this.add('tractor', s, -LANE, { speed: 30 / 3.6, wish: 30 / 3.6 });
			return 260;
		}
		if (kind === 'elk') {
			this.#sign('elk', s - 210);
			this.#elk(s);
			return 0;
		}
		// Roadworks: boards guide around a hole with a digger in it.
		const long = Math.round(mix(5, 9, this.#next()));
		this.#sign('works', s - 200);
		this.#sign('limit-50', s - 120);
		this.#slow.push([s - 120, s + 60 + long * 5]);
		for (let k = 0; k < 5; k++) this.add('board', s + k * 4, mix(-3.7, -0.35, k / 4));
		for (let k = 1; k <= long; k++) this.add('board', s + 16 + k * 5, -0.35);
		this.add('digger', s + 16 + long * 2.7, -2.3);
		this.#sign('limit-80', s + 60 + long * 5);
		return 16 + long * 5;
	}
	/** One at the roadside that may walk across, or that only stands there and looks. A cow often has her calf behind her. */
	#elk(s: number) {
		const next = this.#next;
		const side = next() < 0.5 ? 1 : -1;
		const pick = next();
		const form: ElkForm =
			pick < 0.22 ? 'bull' : pick < 0.36 ? 'young' : pick < 0.52 ? 'shed' : 'cow';
		if (next() < 0.25) {
			this.add('elk', s, side * mix(8, 12, next()), { form, turn: next() * Math.PI * 2 });
			return;
		}
		const d = side * mix(6, 7.5, next());
		const across = -side * mix(1.3, mix(1.8, 3, hardness(s)), next());
		const wakes = mix(65, 105, next());
		const stops = next() < 0.3 ? { d: mix(-2, 2, next()), for: mix(1.5, 3.5, next()) } : undefined;
		this.add('elk', s, d, { form, across, wakes, stops });
		if (form === 'cow' && next() < 0.6)
			this.add('elk', s - 1.2, d + side * 3.4, {
				form: 'calf',
				across,
				wakes: wakes - 1.2,
				stops: stops && { ...stops, d: stops.d + side * 3.4 }
			});
	}
	/** Something in its lane within that distance ahead: how near, or `Infinity`. `way` is 1 with the car's direction. The police keep off the car by themselves. */
	room(one: Thing, way: number): number {
		let near = Infinity;
		const look = (s: number, d: number, half: number, wide: number) => {
			const gap = (s - one.s) * way - half - one.box.long;
			if (gap > -2 && gap < near && Math.abs(d - one.d) < wide + one.box.wide + 0.15) near = gap;
		};
		for (const other of this.things)
			if (other !== one) look(other.s, other.d, other.box.long, other.box.wide);
		if (this.patrol.owns(one)) return near;
		// The car itself may stand across the lanes.
		const turned = this.car.heading - this.road.at(this.s).heading;
		const [sin, cos] = [Math.abs(Math.sin(turned)), Math.abs(Math.cos(turned))];
		const [long, wide] = [REAL.length / 2, REAL.width / 2];
		const middle = long - REAL.rearOverhang;
		look(
			this.s + middle * Math.cos(turned),
			this.d + middle * Math.sin(turned),
			long * cos + wide * sin,
			long * sin + wide * cos
		);
		return near;
	}
	#walk(one: Thing, dt: number) {
		if (!one.wakes || (!one.speed && one.s - this.s > one.wakes)) return;
		const { stops } = one;
		const there = stops && stops.for > 0 && (stops.d - one.d) * one.across < 0.3;
		if (there) stops.for -= dt;
		// It takes a moment to start and to stop, and goes on into the woods.
		one.speed = toward(one.speed, there || Math.abs(one.d) > 26 ? 0 : 1, dt * 1.6);
		one.d += one.across * one.speed * dt;
	}
	#traffic(dt: number) {
		this.#oncoming -= dt * clamp(this.car.kmh / 40, 0.25, 1);
		if (this.#oncoming < 0 && !this.patrol.busy) {
			const [few, many] = TUNE.others.oncoming;
			const hard = hardness(this.s);
			this.#oncoming = mix(few, many, hard) * mix(0.5, 1.5, this.#next());
			const far = this.s + AHEAD - 20;
			if (!this.things.some(({ s, wish }) => wish < 0 && s > far - 45)) {
				const lorry = this.#next() < 0.2;
				const wish = -mix(lorry ? 68 : 72, lorry ? 80 : 92, this.#next()) / 3.6;
				const kind = lorry ? 'lorry' : this.#next() < 0.07 ? 'police' : 'car';
				this.add(kind, far, LANE + 0.05, { speed: wish, wish });
			}
		}
		this.patrol.step(dt);
		for (const one of this.things) {
			if (STILL.has(one.kind)) continue;
			if (this.patrol.owns(one)) {
				this.#put(one);
				continue;
			}
			if (one.kind === 'elk') {
				this.#walk(one, dt);
			} else {
				// They look ahead, too, and brake for what's in their lane.
				const way = Math.sign(one.wish);
				const room = this.room(one, way);
				const may = Math.sqrt(Math.max(2 * 5 * (room - 6), 0));
				const bend = Math.sqrt(3.2 / Math.max(Math.abs(this.road.at(one.s).curve), 1e-4));
				const goal = way * Math.min(Math.abs(one.wish), may, bend);
				const slower = Math.abs(goal) < Math.abs(one.speed) - 0.4;
				one.brakes = slower;
				one.speed = toward(one.speed, goal, dt * (slower ? 6 : 1.8));
				one.s += one.speed * dt;
			}
			this.#put(one);
		}
		const before = this.things.length + this.signs.length;
		const stays = (one: Thing | Sign) =>
			one.s > this.s - BEHIND || ('box' in one && this.patrol.owns(one) && one.s > this.s - 600);
		this.things = this.things.filter((one) => stays(one) && one.s < this.s + AHEAD + 600);
		this.signs = this.signs.filter(stays);
		if (before !== this.things.length + this.signs.length) this.version++;
	}

	// ---------------------------------------------------------------- The car

	get box(): Box {
		const { x, z, heading } = this.car;
		const ahead = REAL.length / 2 - REAL.rearOverhang;
		return {
			x: x + Math.sin(heading) * ahead,
			z: z + Math.cos(heading) * ahead,
			heading,
			long: REAL.length / 2 - 0.05,
			// Corners are rounder than a box, and mirrors fold.
			wide: REAL.width / 2 - 0.05
		};
	}
	#hit(): End | undefined {
		const box = this.box;
		for (const one of this.things) if (touch(box, one.box)) return one.kind;
		if (Math.abs(this.d) < 7) return;
		const [i, j] = [Math.floor(box.x / TILE), Math.floor(box.z / TILE)];
		for (let u = i - 1; u <= i + 1; u++)
			for (let v = j - 1; v <= j + 1; v++) {
				const { trees, yards } = this.plot(u, v);
				for (const { kind, x, z, stout } of trees)
					if (stout && touch(box, { x, z, heading: 0, long: stout, wide: stout }))
						return kind === 'rock' ? 'rock' : 'tree';
				for (const { kind, x, z, turn, half } of yards)
					if (touch(box, { x, z, heading: turn, long: half[0], wide: half[1] }))
						return kind === 'bales' ? 'bales' : 'house';
			}
	}

	step(dt: number, input: Input) {
		const { car, road } = this;
		if (this.phase === 'over') return;
		if (this.phase === 'ready') {
			if (!(input.gas > 0)) return;
			this.phase = 'driving';
		}
		this.time += dt;
		if (this.phase === 'ending') {
			// A soft stop: the car comes to rest, and so does everything else.
			this.since += dt;
			car.speed *= Math.exp(-dt * 7);
			car.step(dt, { gas: 0, brake: 0, steer: 0 }, { ...this.ground, slope: 0 });
			if (this.since > SOFT) this.phase = 'over';
			return;
		}
		car.step(dt, input, this.ground);
		const { s, d } = road.find(car.x, car.z);
		if (s > this.s) this.distance += s - this.s;
		this.s = s;
		this.d = d;
		// Two wheels off already slow it.
		const off = Math.abs(d) + REAL.track / 2;
		const snow = smooth(HALF - 0.05, HALF + 1.3, off) * (1 - pocket(road, s, d));
		const { x, z, heading } = car;
		const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
		const ahead = height(road, x + sin * REAL.wheelbase, z + cos * REAL.wheelbase);
		this.ground = {
			slope: (ahead - height(road, x, z)) / REAL.wheelbase,
			snow,
			curve:
				snow < 0.5 && cos * Math.cos(road.at(s).heading) > 0.5
					? road.at(s + car.speed * 0.25).curve
					: 0
		};
		this.#plan();
		this.#traffic(dt);
		const end = this.#hit();
		if (end) {
			this.end = end;
			this.phase = 'ending';
			this.version++;
		}
	}
	/** Liters per 100 km, once there's enough road to say so. */
	get uses() {
		return this.distance > 300 ? (this.car.hybrid.fuel / this.distance) * 1e5 : undefined;
	}
}
