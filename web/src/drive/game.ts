/**
 * The game without its picture: the car on its road, and what comes toward it. `step` moves everything by a moment, so tests can drive it too.
 */
import { Driving, type Input, type Under } from './driving';
import { bump, meet, touch, type Box, type Hit, type Shove } from './hits';
import { height, plot, POCKETS, pocketAt, pocket, TILE, type Plot, EDGE, shore } from './land';
import { Patrol } from './patrol';
import { Airbags } from './airbags';
import { Punctures } from './punctures';
import { clamp, mix, noise, random, smooth, toward } from './random';
import { hardness, HALF, LANE, Road } from './road';
import { REAL } from './real';
import { cover, gripOf } from './surface';
import { EcoScore } from './eco';
import { Trip } from './trip';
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
	/** Flashes its lights, since the car's high beams dazzle it. */
	flashes?: boolean;
	/** Once the car has hit it, it slides over the map and not along the road. */
	shove?: Shove;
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
export type End = Kind | 'tree' | 'rock' | 'house' | 'bales' | 'roll' | 'stuck' | 'flat';
export type Lights = 'off' | 'position' | 'low' | 'high';
/** What the car is on, all in all. */
export interface Ground {
	/** How high it is, below the rear axle. */
	y: number;
	/** Meters up per meter ahead. */
	slope: number;
	/** 0 to 1: how much of it stands in loose snow. */
	snow: number;
	/** The road's own bend here, 0 when the car isn't on it. */
	curve: number;
}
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
/** What they weigh, in kg. All others weigh as much as a car. */
const MASS: Partial<Record<Kind, number>> = {
	lorry: 12000,
	truck: 9000,
	digger: 8000,
	elk: 400,
	board: 8
};
const STILL: ReadonlySet<Kind> = new Set(['truck', 'board', 'digger']);
/** How far ahead things are made, beyond what one can see. */
const AHEAD = 460;
const BEHIND = 60;
/** After a hit, the run is over once the car rests, but no sooner and no later than that, in seconds. */
const [SOONEST, LATEST] = [1.6, 9];
/** Standing in the snow with a foot on the gas for that long, it's stuck. */
const STUCK = 5;

export class Game {
	readonly road: Road;
	readonly car = new Driving();
	lights: Lights = 'low';
	/** All that the car has hit, in order. A thing counts once. */
	readonly hits: Hit[] = [];
	/** Called at the first touch of each hit, while the car still has its speed: this is what airbags wait for. */
	onhit?: (hit: Hit) => void;
	readonly trip = new Trip();
	readonly eco = new EcoScore();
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
	ground: Ground = { y: 0, slope: 0, snow: 0, curve: 0 };
	/** Counts what was made and taken away, so that the picture knows when to look. */
	version = 0;
	readonly patrol: Patrol;
	readonly punctures: Punctures;
	readonly airbags = new Airbags();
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
	#dazzles = 0;
	#stands = 0;
	#rests = 0;
	readonly #known = new Set<unknown>();
	/** The car's own spot, from which its wheels find theirs. */
	readonly #land = (x: number, z: number) => this.under(x, z);

	constructor(seed: number) {
		this.road = new Road(seed);
		this.patrol = new Patrol(this, seed);
		this.punctures = new Punctures(this, seed, () => this.#end('flat'));
		this.#next = random(seed ^ 0x5bd1e995);
		const { x, y, z, heading } = this.road.place(8, -LANE);
		this.car.place(x, y, z, heading);
		this.s = 8;
		this.car.hybrid.warm = REAL.starts;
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
	/** The ground at a place near the car. */
	under(x: number, z: number): Under {
		const { road } = this;
		const { s, d } = road.find(x, z, this.s);
		const covered = cover(road.seed, s, d);
		// Lay-bys are plowed.
		const loose = smooth(HALF + 0.05, HALF + 0.7, Math.abs(d)) * (1 - pocket(road, s, d));
		const packed = gripOf(covered);
		// A lake is ice with a bit of snow on it.
		const lake = Math.abs(d) > EDGE ? smooth(1.02, 0.95, shore(road, { s, d })) : 0;
		const at = {
			grip: mix(mix(packed, TUNE.grip.loose, loose), TUNE.grip.ice, lake),
			white: covered.snow * (1 - covered.ice),
			loose: loose * (1 - 0.9 * lake)
		};
		if (Math.abs(d) < HALF) {
			// The road is flat from side to side.
			const { y, heading } = road.at(s);
			const rises = (road.at(s + 1).y - road.at(s - 1).y) / 2;
			return { y, dx: rises * Math.sin(heading), dz: rises * Math.cos(heading), ...at };
		}
		const high = (u: number, v: number) => height(road, u, v, road.find(u, v, s));
		return {
			y: height(road, x, z, { s, d }),
			dx: (high(x + 0.12, z) - high(x - 0.12, z)) / 0.24,
			dz: (high(x, z + 0.12) - high(x, z - 0.12)) / 0.24,
			...at
		};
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
		this.punctures.works(s + 16, long * 5);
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
			if (one.shove) {
				this.#slide(dt, one, one.shove);
				continue;
			}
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
	/** What the car touches: how it's in the way, what it weighs, and how high it's hit. */
	*#touched(): Generator<{ what: End; key: unknown; box: Box; mass: number; thing?: Thing }> {
		const box = this.box;
		for (const thing of this.things)
			if (touch(box, thing.box))
				yield {
					what: thing.kind,
					key: thing,
					box: thing.box,
					mass: MASS[thing.kind] ?? 1500,
					thing
				};
		if (Math.abs(this.d) < 6) return;
		const [i, j] = [Math.floor(box.x / TILE), Math.floor(box.z / TILE)];
		for (let u = i - 1; u <= i + 1; u++)
			for (let v = j - 1; v <= j + 1; v++) {
				const { trees, yards } = this.plot(u, v);
				for (const tree of trees) {
					const { kind, x, z, stout } = tree;
					const trunk = { x, z, heading: 0, long: stout, wide: stout };
					if (stout && touch(box, trunk))
						yield {
							what: kind === 'rock' ? 'rock' : 'tree',
							key: tree,
							box: trunk,
							mass: Infinity
						};
				}
				for (const yard of yards) {
					const { kind, x, z, turn, half } = yard;
					const walls = { x, z, heading: turn, long: half[0], wide: half[1] };
					if (touch(box, walls))
						yield {
							what: kind === 'bales' ? 'bales' : 'house',
							key: yard,
							box: walls,
							mass: Infinity
						};
				}
			}
	}
	#collide(dt: number) {
		const { car } = this;
		for (const { what, key, box, mass, thing } of this.#touched()) {
			const at = meet(this.box, box);
			if (!at) continue;
			const first = !this.#known.has(key);
			let shove = thing?.shove;
			if (thing && !shove) {
				const { heading } = this.road.at(thing.s);
				const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
				const across = thing.speed && thing.kind === 'elk' ? thing.across : 0;
				const along = thing.kind === 'elk' ? 0 : thing.speed;
				shove = {
					x: sin * along + cos * across,
					z: cos * along - sin * across,
					turns: 0
				};
				if (mass < 5000 || along) thing.shove = shove;
			}
			const hit = bump(
				car,
				{ ...at, y: this.ground.y + 0.52 },
				mass,
				shove,
				box,
				dt,
				what,
				this.time
			);
			if (!first) continue;
			this.#known.add(key);
			this.#happened(hit);
			this.#end(what);
		}
		// Onto its side or its roof.
		if (car.lies && !this.#known.has('ground')) {
			this.#known.add('ground');
			const { pace } = car;
			this.#happened({
				what: 'roll',
				time: this.time,
				speed: pace,
				change: Math.min(pace, 4),
				from: car.onRight ? -Math.PI / 2 : Math.PI / 2,
				side: car.onRight ? 'right' : 'left',
				hard: clamp(pace / 25, 0.1, 0.5)
			});
			this.#end('roll');
		}
	}
	#happened(hit: Hit) {
		this.hits.push(hit);
		this.airbags.feel(hit);
		this.onhit?.(hit);
	}
	#end(why: End) {
		// Tipping over is what one remembers, whatever came first.
		if (this.phase === 'ending' && why === 'roll') this.end = why;
		if (this.phase !== 'driving') return;
		this.end = why;
		this.phase = 'ending';
		this.version++;
	}
	/** What the car has pushed slides on until the road stops it. */
	#slide(dt: number, one: Thing, shove: Shove) {
		const pace = Math.hypot(shove.x, shove.z);
		const less = pace ? Math.max(pace - 5 * dt, 0) / pace : 0;
		shove.x *= less;
		shove.z *= less;
		shove.turns = toward(shove.turns, 0, 3 * dt);
		one.box.x += shove.x * dt;
		one.box.z += shove.z * dt;
		one.box.heading += shove.turns * dt;
		Object.assign(one, this.road.find(one.box.x, one.box.z, one.s));
		one.speed = 0;
		one.brakes = true;
	}
	/** Who drives toward high beams for a while tells so. */
	#flash(dt: number) {
		const seen = this.things.filter(
			({ wish, s }) => wish < 0 && s > this.s + 15 && s < this.s + 230
		);
		this.#dazzles = this.lights === 'high' && seen.length ? this.#dazzles + dt : 0;
		const beat = this.#dazzles - TUNE.dazzled;
		for (const one of this.things)
			one.flashes = beat > 0 && seen.includes(one) && beat < 2.4 && beat % 0.5 < 0.24;
	}

	step(dt: number, input: Input) {
		const { car, road } = this;
		if (this.phase === 'over') return;
		if (this.phase === 'ready') {
			if (!(input.gas > 0)) return;
			this.phase = 'driving';
		}
		this.time += dt;
		const ending = this.phase === 'ending';
		const burnt = car.hybrid.fuel;
		// After a hit the driver brakes, and all comes to rest.
		car.step(
			dt,
			ending ? { gas: 0, brake: 0.6, steer: 0 } : { ...input, parks: this.punctures.changing },
			this.#land,
			ending ? 0 : this.ground.curve
		);
		const { x, z, heading } = car;
		const { s, d } = road.find(x, z);
		if (s > this.s && !ending) this.distance += s - this.s;
		// The trip ends with a hit.
		if (!ending) {
			const { mode, battery } = car.hybrid.flow;
			const braked = mode === 'braking' ? Math.max(-battery, 0) : 0;
			this.trip.step(dt, Math.abs(car.speed) * dt, car.hybrid.fuel - burnt, braked);
			this.eco.step(dt, car.kmh, car.hybrid.flow);
		}
		this.s = s;
		this.d = d;
		const snow =
			car.corners.reduce((sum, { load, under }) => sum + (load ? under.loose : 0), 0) / 4;
		const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
		const y = height(road, x, z, { s, d });
		const ahead = height(road, x + sin * REAL.wheelbase, z + cos * REAL.wheelbase);
		this.ground = {
			y,
			slope: (ahead - y) / REAL.wheelbase,
			snow,
			curve:
				snow < 0.5 && cos * Math.cos(road.at(s).heading) > 0.5
					? road.at(s + car.speed * 0.25).curve
					: 0
		};
		this.#plan();
		this.#traffic(dt);
		this.#flash(dt);
		this.#collide(dt);
		this.punctures.step(dt);
		if (ending) {
			this.since += dt;
			this.#rests = car.pace < 0.25 && Math.abs(car.turns) < 0.15 ? this.#rests + dt : 0;
			if (this.since > LATEST || (this.since > SOONEST && this.#rests > 0.6)) this.phase = 'over';
			return;
		}
		// Whoever stands there with a flat tire isn't stuck.
		const tries = input.gas > 0 || (input.brake > 0 && this.punctures.tire?.doing !== 'flat');
		this.#stands =
			car.pace < 0.35 && snow > 0.2 && tries && !this.punctures.changing ? this.#stands + dt : 0;
		if (this.#stands > STUCK) this.#end('stuck');
	}
}
