/**
 * The game without its picture: the car on its road, and what comes toward it. `step` moves everything by a moment, so tests can drive it too.
 */
import { Driving, type Input, type Under } from './driving';
import { bump, meet, touch, type Box, type Hit, type Shove } from './hits';
import { height, plot, POCKETS, pocketAt, pocket, TILE, type Plot, EDGE, shore } from './land';
import { Patrol } from './patrol';
import { Airbags } from './airbags';
import { allows } from './limit';
import { parking } from './parking';
import { Punctures } from './punctures';
import { clamp, hash, mix, noise, random, smooth, toward } from './random';
import { Beyond, ENTRY, HALF, Road } from './road';
import { LANES, RAMPS, Route, type Gate, type Leg, type RouteSign } from './route';
import { REAL } from './real';
import { cover, gripOf } from './surface';
import { EcoScore } from './eco';
import type { Outing } from './outing';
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
	/** On the motorway for good: it comes out of one tunnel and goes into the other. */
	main?: boolean;
	/** Its height, where that isn't the land's: in a tunnel, and on side roads. */
	up?: number;
	/** Nobody can meet it: it's in a tunnel. */
	below?: boolean;
	/** On a side road, past the corner where our way leaves the major road. */
	off?: boolean;
	/** It stands in the preschool's lot, with nobody in it. */
	parked?: boolean;
	/** It came up behind the car, and stays there. */
	trails?: boolean;
	/** Flashes its lights, since the car's high beams dazzle it. */
	flashes?: boolean;
	/** Once the car has hit it, it slides over the map and not along the road. */
	shove?: Shove;
}
export type SignKind =
	| RouteSign
	| 'elk'
	| 'works'
	| 'bend-left'
	| 'bend-right'
	| 'arrow-left'
	| 'arrow-right'
	| 'triangle';
export interface Sign {
	id: number;
	kind: SignKind;
	s: number;
	d: number;
}
export type End =
	| Kind
	| 'tree'
	| 'rock'
	| 'house'
	| 'bales'
	| 'rail'
	| 'wall'
	| 'river'
	| 'roll'
	| 'stuck'
	| 'flat';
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
/** For who drives: one still sees them in the mirrors. */
const DRIVES = 200;
/** After a hit, the run is over once the car rests, but no sooner and no later than that, in seconds. */
const [SOONEST, LATEST] = [1.6, 9];
/** Standing in the snow with a foot on the gas for that long, it's stuck. */
const STUCK = 5;
/** Off the road for that many seconds, and slower than that or hardly getting on, in m/s: then there's a way back onto it. */
const LOST = { after: 2, pace: 4.2, gains: 2.5 };
/** The wheel helps in bends, but not around the corner of a junction: there, one decides where to go. */
const eased = (curve: number) => curve * (1 - smooth(1 / 60, 1 / 25, Math.abs(curve)));
/** Slower than that into a rail or a fence, in m/s, the drive goes on. */
const SCRATCH = 4;
/** And into a car in the lot: at walking speed it only gets a nudge. */
const NUDGE = 2.2;
/** Whoever trails the car goes another way that many meters before a corner or a ramp. Nobody sees it, since it's behind. */
const TURNS = 110;

/** A road with the land around it, and where on it the car is. */
export class Region {
	/** The way to the preschool or back, or nothing on the endless road. */
	readonly route?: Route;
	s = 0;
	readonly #plots = new Map<string, Plot>();
	constructor(readonly road: Road) {
		if (road instanceof Route) this.route = road;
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
}

export class Game {
	/** Where the car is: on the route or the endless road that it was made with, or on one beyond it. */
	here: Region;
	/** The endless road behind the gate that's close, or behind which the car is. It's known early, so that its picture can be made in time. */
	beyond?: Region & { gate: Gate };
	/** Called right before the car is taken to another place, while the picture still shows this one. */
	onmove?: () => void;
	/** Where the car was made. */
	readonly #home: Region;
	/** Added to how high the car is, so that going over to another road isn't a climb. */
	#lifted = 0;
	readonly car = new Driving();
	lights: Lights = 'low';
	/** All that the car has hit, in order. A thing counts once. */
	readonly hits: Hit[] = [];
	/** Called at the first touch of each hit, while the car still has its speed: this is what airbags wait for. */
	onhit?: (hit: Hit) => void;
	trip = new Trip();
	eco = new EcoScore();
	/** The trip to the preschool and back, on the route. It counts each step's petrol, and says when somebody behind gets impatient. */
	outing?: Outing;
	things: Thing[] = [];
	signs: Sign[] = [];
	phase: Phase = 'ready';
	end?: End;
	/** Seconds since the start, and since the hit. */
	time = 0;
	since = 0;
	/** What the last sign that the car passed allows, in km/h: this is what the car shows. At the start, it's what holds there. */
	posted = 0;
	/** How far to the left of the road's middle the car is. */
	d = 0;
	/** Meters, only what's driven forward along the road. */
	distance = 0;
	ground: Ground = { y: 0, slope: 0, snow: 0, curve: 0 };
	/** Counts what was made and taken away, so that the picture knows when to look. */
	version = 0;
	patrol: Patrol;
	readonly punctures: Punctures;
	readonly airbags = new Airbags();
	readonly #next: () => number;
	#ids = 0;
	#planned = 420;
	#kinds: Kind[] = [];
	#bend = 0;
	#limit = 60;
	#pocket = 0;
	#parked = false;
	/** Where 50 is allowed, from and to. */
	#slow: [number, number][] = [];
	#oncoming = 6;
	#mains = 0;
	#dazzles = 0;
	#stands = 0;
	#rests = 0;
	/** Seconds beside the road, and how fast one gets on along it, over the last few of them. */
	#strays = 0;
	#gains = 0;
	readonly #known = new Set<unknown>();
	/** The car's own spot, from which its wheels find theirs. */
	readonly #land = (x: number, z: number) => this.under(x, z);

	/** Without a leg, it's the endless road. `seed` is for who and what one meets, and `ground` for the road itself: its snow, and who parks there. */
	constructor(
		readonly seed: number,
		leg?: Leg,
		ground = seed
	) {
		this.here = this.#home = new Region(leg ? new Route(ground, leg) : new Road(ground));
		this.patrol = new Patrol(this, seed);
		this.punctures = new Punctures(this, seed, () => this.#end('flat'));
		this.#next = random(seed ^ 0x5bd1e995);
		const { s, d, turn } = this.route?.start ?? { s: 8, d: -this.road.lane(8), turn: 0 };
		const { x, y, z, heading } = this.road.place(s, d);
		this.car.place(x, y, z, heading + turn);
		[this.s, this.d] = [s, d];
		if (this.route) this.#planned = this.#oncoming = 0;
		this.car.hybrid.warm = REAL.starts;
		this.#plan();
		this.remember();
	}
	get road() {
		return this.here.road;
	}
	get route() {
		return this.here.route;
	}
	/** Where the car is along the road. */
	get s() {
		return this.here.s;
	}
	set s(s: number) {
		this.here.s = s;
	}
	/** On a trip, but off its route. */
	get astray() {
		return this.here !== this.#home;
	}
	/** Down on the motorway's level, where our road is above it. */
	get below() {
		return !!this.route?.below(this.s, this.car.y);
	}
	/** How high the ground is there, for whoever is on the car's level. */
	height(x: number, z: number) {
		return height(this.road, x, z, undefined, this.car.y);
	}
	/** 0 to 1: how much of the way is behind the car. */
	get progress() {
		if (!this.route) return 0;
		const { start, goal } = this.route;
		return clamp((this.s - start.s) / (goal.s - start.s), 0, 1);
	}
	/** Whether the car stands where the way ends, on its mark. */
	get arrived() {
		if (!this.route || this.car.pace > 0.15 || this.s < this.route.goal.s - 9) return false;
		return parking(this, this.route).inside;
	}

	/** The ground at a place near the car. */
	under(x: number, z: number): Under {
		const { road } = this;
		const { s, d } = road.find(x, z, this.s);
		const level = this.car.y;
		const deck = road.deck(s, d, x, z, level);
		const covered = cover(road, s, d, deck);
		// Lay-bys are plowed.
		const loose = smooth(0.05, 0.7, deck.out) * (1 - pocket(road, s, d));
		const packed = gripOf(covered);
		// A lake is ice with a bit of snow on it.
		const lake = Math.abs(d) > EDGE ? smooth(1.02, 0.95, shore(road, { s, d })) : 0;
		const at = {
			grip: mix(mix(packed, TUNE.grip.loose, loose), TUNE.grip.ice, lake),
			white: covered.snow * (1 - covered.ice),
			loose: loose * (1 - 0.9 * lake)
		};
		if (deck.out < 0) {
			// The road is flat from side to side.
			const { heading } = road.at(s);
			const rises = (road.deck(s + 1, d, x, z, level).y - road.deck(s - 1, d, x, z, level).y) / 2;
			return { y: deck.y, dx: rises * Math.sin(heading), dz: rises * Math.cos(heading), ...at };
		}
		const high = (u: number, v: number) => height(road, u, v, road.find(u, v, s), level);
		return {
			y: height(road, x, z, { s, d }, level),
			dx: (high(x + 0.12, z) - high(x - 0.12, z)) / 0.24,
			dz: (high(x, z + 0.12) - high(x, z - 0.12)) / 0.24,
			...at
		};
	}
	/** 0 to 1: it snows for a while now and then. */
	get snowing() {
		// It goes on while the kids get in.
		const s = this.route?.since(this.s) ?? this.s;
		return smooth(0.52, 0.72, noise(s, 0, 900, 40)) * smooth(300, 700, s);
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
	/** Looks for the last limit behind the car, after it was put somewhere. */
	remember() {
		const signs = this.route?.signs ?? this.signs;
		const last = signs.findLast(({ kind, s }) => allows(kind) && s <= this.s + REAL.wheelbase);
		this.posted = (last && allows(last.kind)) ?? this.limit(this.s);
	}
	/** Reads the signs that the front axle has passed since it was at `from`. */
	#read(from: number, to: number) {
		if (to <= from) return;
		for (const { kind, s } of this.signs)
			if (s > from + REAL.wheelbase && s <= to + REAL.wheelbase)
				this.posted = allows(kind) ?? this.posted;
	}
	/** How fast one may drive there, in km/h. For what the car knows of it, ask `posted`. */
	limit(s: number) {
		if (this.#slow.some(([from, to]) => s > from && s < to)) return 50;
		return this.route?.limit(s) ?? 80;
	}
	#sign(kind: SignKind, s: number, d = -this.road.half(s) - 1.6) {
		// None in the middle of a lay-by.
		if (pocket(this.road, s, d) > 0.1) s -= 45;
		if (s < this.s + 30) return;
		this.signs.push({ id: ++this.#ids, kind, s, d });
		this.version++;
	}
	#put(thing: Thing) {
		const { route } = this;
		let { x, z, heading } = this.road.place(thing.s, thing.d);
		if (route && thing.main) {
			const { from, to } = route.motorway;
			thing.up = route.low(thing.s);
			thing.below = thing.s < from || thing.s > to;
		} else if (route && thing.wish < 0) {
			const past = route.through(thing.s, thing.d);
			thing.off = past.off;
			thing.up = past.off ? past.y : undefined;
			if (past.off) ({ x, z, heading } = past);
		}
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
		if (this.route) this.#stand(this.route, far);
		else this.#bends(far);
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
			if ([-70, 0, 60].some((on) => !this.road.wild(this.#planned + on))) {
				this.#planned += 40;
				continue;
			}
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
			const hard = this.road.hard(at);
			const [few, many] = TUNE.others.gap;
			this.#planned += this.#block(at) + mix(few, many, hard) * mix(0.7, 1.3, this.#next());
		}
	}
	/** The route's own signs, always the same, and who parks where. */
	#stand(route: Route, far: number) {
		for (; this.#bend < route.signs.length && route.signs[this.#bend].s < far; this.#bend++) {
			const { kind, s, d } = route.signs[this.#bend];
			this.signs.push({ id: ++this.#ids, kind, s, d });
			this.version++;
		}
		// Made too early, they'd be taken away again as too far off.
		if (this.#parked || route.spots[0].s > far) return;
		this.#parked = true;
		const turn = route.leg === 'there' ? 0 : Math.PI;
		route.spots.forEach(({ s, d, taken }, k) => {
			if (taken) this.add('car', s, d, { turn, parked: true, look: hash(k, 9, route.seed) });
		});
	}
	#bends(far: number) {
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
	}
	/** Something in the way. Gives its length. */
	#block(s: number): number {
		// Each comes once before any comes again.
		if (!this.#kinds.length) {
			const all: Kind[] =
				this.route || s < 1000
					? ['truck', 'elk', 'tractor']
					: ['truck', 'elk', 'digger', 'tractor', 'elk'];
			for (; all.length;) this.#kinds.push(...all.splice(Math.floor(this.#next() * all.length), 1));
		}
		let kind = this.#kinds.shift()!;
		// Slow ones may not get as far as the motorway.
		if (kind === 'tractor' && this.route && !this.road.wild(s + 900)) kind = 'elk';
		if (kind === 'truck') {
			this.add('truck', s, -3.05);
			this.#sign('triangle', s - 70, -HALF + 0.35);
			return 20;
		}
		if (kind === 'tractor') {
			this.add('tractor', s, -this.road.lane(s), { speed: 30 / 3.6, wish: 30 / 3.6 });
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
		const across = -side * mix(1.3, mix(1.8, 3, this.road.hard(s)), next());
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
			if (other !== one && !other.below && !!other.main >= !!one.main)
				look(other.s, other.d, other.box.long, other.box.wide);
		if (this.patrol.owns(one)) return near;
		if (one.below && !this.below) return near;
		const { route } = this;
		// At a corner, those on the major road see the car come from the side.
		if (route && !one.main && !one.trails && one.wish) {
			const { from, to } = route.major;
			const end = one.s < from + 70 ? 'from' : one.s > to - 70 ? 'to' : undefined;
			if (end) {
				const { x, z } = this.box;
				const at = route.along(x, z, end);
				look(at.s, at.d, 2.4, 1.6);
				return near;
			}
		}
		// Whoever comes down the ramp gets let in.
		if (route && one.main && way > 0 && one.d < -4) {
			const u = this.s - route.motorway.from;
			if (u > RAMPS.down && u < RAMPS.gone) look(this.s + 1.4, one.d, 2.4, 1);
		}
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
		if (this.route) this.#passes(this.route, dt);
		else this.#comes(dt);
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
				const may = Math.sqrt(Math.max(2 * 5 * (room - (one.trails ? 13 : 6)), 0));
				const bend = Math.sqrt(3.2 / Math.max(Math.abs(this.road.at(one.s).curve), 1e-4));
				const wish = Math.min(Math.abs(one.wish), one.main ? Infinity : this.#allowed(one, way));
				const goal = way * Math.min(wish, may, one.off ? Infinity : bend);
				const slower = Math.abs(goal) < Math.abs(one.speed) - 0.4;
				one.brakes = slower;
				one.speed = toward(one.speed, goal, dt * (slower ? (one.trails ? 9 : 6) : 1.8));
				one.s += one.speed * dt;
				if (this.route && one.wish < 0 && !one.main) one.d = this.road.lane(one.s) + 0.05;
			}
			this.#put(one);
		}
		this.#leave();
	}
	/** On the route, others keep to the limits, more or less, and slow down before one begins. */
	#allowed({ s, look }: Thing, way: number) {
		if (!this.route) return Infinity;
		const [here, soon] = [s, s + way * 45].map(
			(at) => (this.limit(at) / 3.6) * (0.95 + 0.13 * look)
		);
		return Math.min(here, Math.sqrt(soon ** 2 + 2 * 1.3 * 45));
	}
	/** Who comes toward the car on the route, and who drives along on the motorway. */
	#passes(route: Route, dt: number) {
		const { major, motorway } = route;
		this.#oncoming -= dt * clamp(this.car.kmh / 40, 0.25, 1);
		const next = this.#next;
		const far = Math.min(this.s + AHEAD - 20, major.to + 120);
		if (this.#oncoming < 0 && !this.patrol.busy && this.s > major.from - 260) {
			this.#oncoming = mix(9, 20, next());
			if (far > this.s + 150 && !this.things.some(({ s, wish }) => wish < 0 && s > far - 60)) {
				const lorry = next() < 0.15;
				const kind = lorry ? 'lorry' : next() < 0.07 ? 'police' : 'car';
				const wish = -(lorry ? 78 : mix(74, 90, next())) / 3.6;
				this.add(kind, far, route.lane(far) + 0.05, { speed: wish / 2, wish });
			}
		}
		if (this.s < motorway.from - 300 || this.s > motorway.to + 60) return;
		this.#mains -= dt;
		if (this.#mains > 0) return;
		this.#mains = mix(1.6, 4.2, next());
		const ahead = next() < 0.5;
		const heavy = next() < 0.25;
		const quick = !heavy && next() < 0.5;
		const speed =
			(heavy ? mix(82, 88, next()) : quick ? mix(106, 122, next()) : mix(94, 101, next())) / 3.6;
		// They come out of the tunnels, or from behind and from ahead beyond where one sees.
		const s = ahead
			? Math.min(motorway.to + 30, this.s + AHEAD)
			: Math.max(motorway.from - 30, this.s - 230);
		const way = ahead ? -1 : 1;
		const d = -way * LANES[quick ? 0 : 1];
		// Whoever is on the ramp gets some room to come in.
		if (this.things.some((one) => one.main && Math.abs(one.d - d) < 1 && Math.abs(one.s - s) < 45))
			return;
		this.add(heavy ? 'lorry' : 'car', s, d, { speed: way * speed, wish: way * speed, main: true });
	}
	#comes(dt: number) {
		this.#oncoming -= dt * clamp(this.car.kmh / 40, 0.25, 1);
		if (this.#oncoming < 0 && !this.patrol.busy) {
			const [few, many] = TUNE.others.oncoming;
			const hard = this.road.hard(this.s);
			this.#oncoming = mix(few, many, hard) * mix(0.5, 1.5, this.#next());
			const far = this.s + AHEAD - 20;
			if (!this.things.some(({ s, wish }) => wish < 0 && s > far - 45)) {
				const lorry = this.#next() < 0.2;
				const wish = -mix(lorry ? 68 : 72, lorry ? 80 : 92, this.#next()) / 3.6;
				const kind = lorry ? 'lorry' : this.#next() < 0.07 ? 'police' : 'car';
				this.add(kind, far, this.road.lane(far) + 0.05, { speed: wish, wish });
			}
		}
	}
	/** Takes away what's out of sight for good. */
	#leave() {
		const before = this.things.length + this.signs.length;
		const stays = (one: Thing | Sign) =>
			one.s >
				this.s -
					(!('box' in one) || !one.wish ? BEHIND : one.main && one.wish > 0 ? 260 : DRIVES) ||
			('box' in one && this.patrol.owns(one) && one.s > this.s - 600);
		const { route } = this;
		// Gone into a tunnel, or into the woods along a side road.
		const gone = ({ s, main, wish, kind, trails }: Thing) =>
			!!route &&
			((trails && (s > route.major.to - TURNS || route.section(s + TURNS).kind === 'ramp')) ||
				(kind === 'tractor' && s > route.motorway.from + RAMPS.parts
					? Math.abs(s - this.s) > 90
					: main
						? wish < 0
							? s < route.motorway.from - 40
							: s > route.motorway.to + 40
						: wish < 0 && s < route.major.from - 125));
		this.things = this.things.filter(
			(one) => stays(one) && !gone(one) && one.s < this.s + AHEAD + 600
		);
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
	*#touched(): Generator<{
		what: End;
		key: unknown;
		box: Box;
		mass: number;
		thing?: Thing;
		gives?: number;
	}> {
		const box = this.box;
		const { route, below } = this;
		// Whoever is in a tunnel doesn't meet those on the road above it.
		const deep = below && route!.mouth(this.s) < 0;
		for (const thing of this.things)
			if ((thing.below ? below : !deep) && touch(box, thing.box))
				yield {
					what: thing.kind,
					key: thing,
					box: thing.box,
					mass: MASS[thing.kind] ?? 1500,
					thing
				};
		if (route) {
			for (const wall of route.walls)
				if (wall.low === below && touch(box, wall))
					yield {
						what: below ? 'wall' : 'rail',
						key: wall,
						box: wall,
						mass: Infinity,
						gives: wall.gives
					};
			const at = route.find(box.x, box.z, this.s);
			for (const { d, kind } of route.sides(at.s, below)) {
				if (Math.abs(at.d - d) > 3.2) continue;
				const [a, b] = [at.s - 4, at.s + 4].map((s) => {
					const now = [...route.sides(s, below)].find(
						(one) => one.kind === kind && one.d * d >= 0 && Math.abs(one.d - d) < 2
					);
					return route.place(s, now?.d ?? d);
				});
				const rail: Box = {
					x: (a.x + b.x) / 2,
					z: (a.z + b.z) / 2,
					heading: Math.atan2(b.x - a.x, b.z - a.z),
					long: 4,
					wide: 0.08
				};
				if (touch(box, rail))
					yield {
						what: kind === 'wall' ? kind : 'rail',
						key: `${kind}${Math.sign(d)}`,
						box: rail,
						mass: Infinity
					};
			}
		} else if (Math.abs(this.d) < 6) return;
		// Nothing grows in a tunnel.
		if (deep) return;
		const [i, j] = [Math.floor(box.x / TILE), Math.floor(box.z / TILE)];
		for (let u = i - 1; u <= i + 1; u++)
			for (let v = j - 1; v <= j + 1; v++) {
				const { trees, yards } = this.here.plot(u, v);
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
		for (const { what, key, box, mass, thing, gives = SCRATCH } of this.#touched()) {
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
			// Almost as high as the car is, or a tree in the middle of a jump levers it up by some meters.
			const jumps = Math.max(car.pose.y - this.ground.y, 0);
			const hit = bump(
				car,
				{ ...at, y: this.ground.y + 0.52 + 0.7 * jumps },
				mass,
				shove,
				box,
				dt,
				what,
				this.time
			);
			// Along a rail, metal scratches and nothing more.
			if (!first || ((what === 'rail' || what === 'wall') && hit.speed < gives)) continue;
			if (thing?.parked && hit.speed < NUDGE) continue;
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

	/** Someone comes up behind a car that's far too slow, and flashes now and then. */
	#hurry() {
		if (!this.outing?.pushed || !this.route || this.phase !== 'driving') return;
		const behind = this.things.filter(
			({ wish, s, d, box }) =>
				wish > 0 && s < this.s - box.long && s > this.s - 70 && Math.abs(d - this.d) < 2
		);
		const { major } = this.route;
		// One at a time, wherever the car is across the road: a new one for each step in the other lane once was a crowd of thousands.
		const comes = this.things.some(
			({ trails, wish, s, d }) =>
				trails || (wish > 0 && s < this.s && s > this.s - 70 && Math.abs(d + this.road.lane(s)) < 2)
		);
		if (!behind.length && !comes && this.s > major.from + 120 && this.s < major.to - TURNS - 150) {
			const wish = (this.limit(this.s) / 3.6) * 1.04;
			const { kind } = this.route.section(this.s);
			// The motorway has others already.
			if (kind !== 'motorway' && kind !== 'ramp')
				this.add('car', this.s - 58, -this.road.lane(this.s), {
					speed: this.car.speed,
					wish,
					trails: true
				});
		}
		for (const one of behind) one.flashes = this.time % 6 < 0.9 && this.time % 0.45 < 0.22;
	}
	/** The car is beside the road and doesn't get away from there, so it may want `back`. */
	get lost() {
		return (
			this.phase === 'driving' &&
			this.#strays > LOST.after &&
			!this.punctures.changing &&
			(this.car.pace < LOST.pace || this.#gains < LOST.gains)
		);
	}
	#stray(dt: number, s: number, d: number, snow: number) {
		const { x, y, z } = this.car;
		const off = snow > 0.2 || (this.road.deck(s, d, x, z, y).out > 0.5 && !pocket(this.road, s, d));
		this.#strays = off ? this.#strays + dt : 0;
		this.#gains = mix(this.#gains, (s - this.s) / dt, 1 - Math.exp(-dt / 3));
	}
	/** Goes over to another road: whoever was on this one is gone, and what's ahead there gets made. */
	#enter(region: Region, s: number) {
		this.here = region;
		this.s = s;
		this.things = [];
		this.signs = [];
		this.punctures.clear(s);
		this.patrol = new Patrol(this, this.seed + 1);
		this.#kinds = [];
		this.#slow = [];
		this.#bend = this.#pocket = this.#oncoming = 0;
		this.#parked = false;
		// A road of its own has a sign soon after one comes onto it.
		this.#limit = s + 60;
		this.#planned = s + 160;
		this.version++;
	}
	/** On a way off the route, it knows the road behind it, and takes the car there and back without a halt. */
	#ways() {
		const { car, route, beyond } = this;
		const past = ({ x, z, heading }: Gate) => {
			const [dx, dz] = [car.x - x, car.z - z];
			const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
			return { along: dx * sin + dz * cos, d: dx * cos - dz * sin };
		};
		const entry = ({ road }: Region) => {
			const { x, y, z, heading } = road.at(ENTRY);
			return { x, y, z, heading };
		};
		const go = (region: Region, a: ReturnType<typeof entry>, b: typeof a, s: number, d: number) => {
			this.onmove?.();
			const by = b.heading - a.heading;
			const { y } = car;
			car.move([a.x, a.y, a.z], [b.x, b.y, b.z], by);
			// Into a lane of that road.
			const [cos, sin] = [Math.cos(b.heading), Math.sin(b.heading)];
			car.move([0, 0, 0], [cos * d, 0, -sin * d], 0);
			this.#lifted += y - car.y;
			this.#enter(region, s);
			this.d = region.road.find(car.x, car.z, region.route && s).d;
			this.#plan();
		};
		if (route) {
			const gate = this.gate;
			if (!gate) return;
			if (beyond?.gate !== gate)
				this.beyond = Object.assign(
					new Region(new Beyond(this.seed + 17 * (1 + route.gates.indexOf(gate)))),
					{ gate, s: ENTRY }
				);
			const { along, d } = past(gate);
			if (along < 0) return;
			const lane = gate.kind === 'tunnel' ? Math.sign(d) * this.beyond!.road.lane(ENTRY) : d;
			go(this.beyond!, gate, entry(this.beyond!), ENTRY + along, clamp(lane, -3, 3) - d);
		} else if (this.astray && this.s < ENTRY - 25) {
			// Whoever turns around comes back out of where they went in.
			const { gate } = beyond!;
			const lane = gate.kind === 'tunnel' ? Math.sign(this.d) * LANES[1] : this.d;
			const home = this.#home;
			const [along, a] = [this.s - ENTRY, gate.heading];
			const s = home.road.find(gate.x + Math.sin(a) * along, gate.z + Math.cos(a) * along).s;
			go(home, entry(beyond!), gate, s, lane - this.d);
			this.remember();
		}
	}
	/** The way off the route on which the car is, if it's on one. */
	get gate(): Gate | undefined {
		const { car, route } = this;
		return route?.gates.find(({ kind, x, z, heading, half, near }) => {
			const [dx, dz] = [car.x - x, car.z - z];
			const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
			const along = dx * sin + dz * cos;
			return (
				along > -near &&
				along < 30 &&
				Math.abs(dx * cos - dz * sin) < half &&
				(kind === 'arm' || this.below || this.car.y < route.low(this.s) + 1)
			);
		});
	}
	/**
	 * Back on the road: in its lane beside where the car stands, or before the junction where it left its way. Petrol and time stay counted. It
	 * stands there, whatever it did before.
	 */
	back() {
		if (this.phase !== 'driving' || this.punctures.changing) return false;
		this.onmove?.();
		const home = this.astray ? this.beyond!.gate.home : this.gate?.home;
		if (this.astray) this.#enter(this.#home, home!);
		this.#lifted = 0;
		const { route } = this;
		const s = home ?? Math.max(this.s, 8);
		const last = route ? route.goal.s - 22 : Infinity;
		// There, or a bit before, where nobody is.
		const spots = Array.from({ length: 16 }, (_, k) => Math.max(Math.min(s, last) - k * 5, 8));
		this.skip(spots.find((to) => this.#clear(to)) ?? spots[0]);
		this.#strays = this.#stands = this.#gains = 0;
		return true;
	}
	/** Whether nothing is there, and nobody comes so fast from behind that they couldn't stop. */
	#clear(to: number) {
		const lane = -this.road.lane(to);
		return this.things.every(({ s, d, kind, speed, box, below }) => {
			if (below || Math.abs(d - lane) > (kind === 'elk' ? 9 : 2.6)) return true;
			const gap = Math.abs(s - to) - box.long;
			return gap > (s > to ? 16 : 10 + Math.max(speed, 0) ** 2 / 9);
		});
	}
	/** The way home starts as the way there ended: the car as one parked it, on the wheels that it has, among the same others. */
	takes({ car, things, punctures }: Game) {
		this.car.place(car.x, car.y, car.z, car.heading);
		Object.assign(this, this.road.find(car.x, car.z, this.s));
		car.corners.forEach(({ air, leaks, spare }, k) =>
			Object.assign(this.car.corners[k], { air, leaks, spare })
		);
		this.punctures.tire = punctures.tire;
		const theirs = things.filter(({ parked }) => parked);
		for (const one of this.things) {
			// Somebody may have pushed it.
			const was = one.parked && theirs.find(({ look }) => look === one.look);
			if (!was || !was.shove) continue;
			Object.assign(one.box, was.box);
			one.shove = { x: 0, z: 0, turns: 0 };
		}
	}
	/** Puts the car at the roadside there, to go on after a crash, and clears its first meters. */
	skip(to: number) {
		const d = -this.road.lane(to);
		const { x, y, z, heading } = this.road.place(to, d);
		this.car.place(x, y, z, heading);
		[this.s, this.d] = [to, d];
		this.#plan();
		this.remember();
		this.things = this.things.filter(
			({ s, main, parked }) => main || parked || s < to - 12 || s > to + 70
		);
		this.punctures.all.splice(
			0,
			Infinity,
			...this.punctures.all.filter(({ s }) => s < to - 5 || s > to + 50)
		);
		this.version++;
	}

	step(dt: number, input: Input) {
		const { car } = this;
		if (this.phase === 'over') return;
		if (this.phase === 'ready') {
			// Whoever leaves the lot starts backward.
			if (!(input.gas > 0 || (this.route?.leg === 'back' && input.brake > 0))) return;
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
		if (!ending) this.#ways();
		const { road } = this;
		const { x, z, heading } = car;
		const { s, d } = road.find(x, z);
		if (s > this.s && !ending) this.distance += s - this.s;
		// The trip ends with a hit.
		if (!ending) {
			const { mode, battery } = car.hybrid.flow;
			const braked = mode === 'braking' || mode === 'rolling' ? Math.max(-battery, 0) : 0;
			this.trip.step(dt, Math.abs(car.speed) * dt, car.hybrid.fuel - burnt, braked);
			this.eco.step(dt, car.kmh, car.hybrid.flow);
			// Whoever waits for something ahead, or has a flat tire, doesn't hold anybody up.
			const waits =
				!!this.punctures.lamp ||
				this.things.some(
					(one) =>
						one.wish >= 0 &&
						!one.below &&
						one.s > s &&
						one.s - s < (one.kind === 'elk' ? 130 : 25 + car.speed * 4) &&
						(one.kind === 'elk' || Math.abs(one.d - d) < 2.6)
				);
			const now = {
				speed: car.speed,
				s,
				y: car.y + this.#lifted,
				arrived: this.arrived,
				waits,
				astray: this.astray
			};
			this.outing?.step(dt, car.hybrid.fuel - burnt, now);
		}
		const snow =
			car.corners.reduce((sum, { load, under }) => sum + (load ? under.loose : 0), 0) / 4;
		this.#stray(dt, s, d, snow);
		this.#read(this.s, s);
		this.s = s;
		this.d = d;
		const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
		const { route } = this;
		// Air pushes from the side on the bridge.
		if (route) {
			const wind = route.wind(s, this.time);
			const way = road.at(s).heading;
			car.wind = [Math.cos(way) * wind, 0, -Math.sin(way) * wind];
		}
		const y = height(road, x, z, { s, d }, car.y);
		const ahead = this.height(x + sin * REAL.wheelbase, z + cos * REAL.wheelbase);
		this.ground = {
			y,
			slope: (ahead - y) / REAL.wheelbase,
			snow,
			curve:
				snow < 0.5 && Math.cos(heading - road.at(s).heading) > 0.5
					? eased(road.at(s + car.speed * 0.25).curve)
					: 0
		};
		this.#plan();
		this.#traffic(dt);
		this.#flash(dt);
		this.#hurry();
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
		// The ice at the banks doesn't hold a car.
		if (route && car.y < route.bridge.water - 0.3 && Math.abs(route.river(x, z)) < 60)
			this.#end('river');
	}
}
