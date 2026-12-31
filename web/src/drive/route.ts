/**
 * The way to the preschool and back: about 5 km, the same each time, with invented places. It's one road on one map, and `leg` says from which end
 * one drives it: `s` always grows ahead, and `d` is always to the left of the way one goes. All else in the game works on it as on the endless
 * road (`road.ts`).
 *
 * `draft` below is the way there, stretch by stretch. Everything in here is worked out in its meters, and only what the class gives out is turned
 * around for the way back.
 *
 * The motorway runs through two short tunnels: our road lies on top of each, parts around its mouth, and comes down to it on both sides. So the ramps
 * of both directions are each other's mirror, and nobody can get onto the wrong side.
 */
import type { Pocket, Site, Yard } from './land';
import type { Box } from './hits';
import { clamp, hash, mix, noise, smooth } from './random';
import { LANE, Road, STEP, type Deck, type Spot } from './road';

export type Leg = 'there' | 'back';
export type SectionKind =
	| 'driveway'
	| 'street'
	| 'village'
	| 'country'
	| 'bridge'
	| 'ramp'
	| 'motorway'
	| 'local'
	| 'school'
	| 'yard';
export interface Section {
	kind: SectionKind;
	/** Meters along the leg. */
	from: number;
	to: number;
	long: number;
	/** km/h. */
	limit: number;
}
/** Where the car stands at an end of the way, and how it's turned against the road there. */
export interface Place {
	name: 'home' | 'preschool';
	s: number;
	d: number;
	turn: number;
	/** The spot's own size, in meters. */
	long: number;
	wide: number;
}
export type RouteSign =
	| 'limit-30'
	| 'limit-50'
	| 'limit-70'
	| 'limit-80'
	| 'limit-100'
	| 'crossing'
	| 'bus'
	| 'children'
	| 'wind'
	| 'motorway'
	| 'motorway-end'
	| 'give-way'
	| 'town'
	| 'town-end'
	| 'guide-motorway'
	| 'guide-exit'
	| 'guide-school'
	| 'guide-village'
	| 'guide-home'
	| 'exit'
	| 'parking';
export interface Standing {
	kind: RouteSign;
	s: number;
	d: number;
}
/** What keeps cars on the paved part. */
export interface Rail {
	kind: 'wire' | 'beam' | 'bridge' | 'wall';
	d: number;
}
/** Something solid across the way. `low` ones are down at the motorway, and the others on top of its tunnels. */
export interface Wall extends Box {
	/** Up to that speed, in m/s, it stops a car without harm. */
	gives?: number;
	low: boolean;
}
/** Where a way off the route goes over into the endless road: a side road between its woods, or the dark of a tunnel. */
export interface Gate {
	kind: 'arm' | 'tunnel';
	/** Its middle on the map, and the way that leads out. */
	x: number;
	y: number;
	z: number;
	heading: number;
	/** Half as wide as one can come through. */
	half: number;
	/** From how far before it one is on the way to it. */
	near: number;
	/** Where on the route one goes on from: before the junction that one missed. */
	home: number;
}
/** One paved strip across the road, from `from` to `to` meters left of its middle. */
export interface Strip {
	from: number;
	to: number;
	y: number;
}
/** A side road that isn't ours. Before its end one is on the endless road. */
export interface Arm {
	/** Where it leaves the route, and which way it goes. */
	s: number;
	x: number;
	y: number;
	z: number;
	heading: number;
	long: number;
	half: number;
}

/** The motorway: two lanes each way, this far from the middle, and the hard shoulder outside of `EDGE8`. */
export const LANES = [2.75, 6.25] as const;
const EDGE8 = 8;
const SHOULDER = 0.8;
/** Below our road, where it comes out of the hill, in meters. */
export const TUNNEL = 6.8;
/** Meters from a tunnel's mouth, toward the motorway: where our lanes part, where they're down, and where they're part of it. */
const RAMP = { parts: -130, down: 180, joins: 235, straight: 320, moved: 420, gone: 470 };
export const RAMPS = RAMP;
/** A tunnel's length, half its width, and how far in one is on another road. */
export const TUBE = { long: 72, half: 9.2, out: 46 };
/** Side roads end there, and before that they've gone over into the endless one. */
const ARM = { long: 250, out: 110 };

type Mark =
	| 'street'
	| 'corner'
	| 'village'
	| 'crossing'
	| 'bus'
	| 'country'
	| 'faster'
	| 'bridge'
	| 'over'
	| 'mouth'
	| 'far-mouth'
	| 'local'
	| 'turn'
	| 'school'
	| 'yard'
	| 'end';

/** Soft from point to point. */
type Keys = [s: number, value: number][];
const between = (keys: Keys, s: number) => {
	let k = 0;
	while (k < keys.length - 2 && keys[k + 1][0] < s) k++;
	const [[a, u], [b, v]] = [keys[k], keys[k + 1]];
	return mix(u, v, smooth(a, b, s));
};
const GRID = 20;

const BRIDGE = 140;
type Marks = Record<Mark, number>;
/** How a road is bent: toward the left is positive, in degrees. */
function draft(add: (curve: number, long: number, ramp: number) => void, now: () => number): Marks {
	const marks: Partial<Marks> = {};
	const mark = (name: Mark) => void (marks[name] = now());
	const go = (long: number) => add(0, long, 0);
	const bend = (degrees: number, radius: number, ramp = 30) => {
		const long = Math.abs(degrees) * (Math.PI / 180) * radius;
		const soft = Math.min(ramp, long * 0.95);
		add(Math.sign(degrees) / radius, long - soft, soft);
	};
	go(22);
	bend(-90, 12, 4);
	mark('street');
	go(70);
	bend(22, 130);
	go(60);
	bend(-22, 130);
	go(120);
	mark('corner');
	bend(90, 15, 6);
	mark('village');
	go(150);
	bend(-14, 320);
	mark('crossing');
	go(90);
	mark('bus');
	go(110);
	bend(14, 260);
	go(70);
	mark('country');
	bend(-28, 260, 50);
	go(90);
	bend(34, 240, 50);
	go(140);
	mark('faster');
	bend(-26, 340, 60);
	go(180);
	bend(20, 380, 60);
	go(110);
	mark('bridge');
	go(BRIDGE);
	go(90);
	bend(-16, 420, 60);
	go(60);
	mark('over');
	go(-RAMP.parts);
	mark('mouth');
	go(420);
	bend(-10, 1500, 80);
	bend(10, 1500, 80);
	go(420);
	mark('far-mouth');
	go(-RAMP.parts);
	mark('local');
	bend(12, 300);
	go(120);
	mark('turn');
	bend(-90, 15, 6);
	mark('school');
	go(60);
	bend(24, 110);
	go(50);
	bend(-24, 110);
	go(50);
	mark('yard');
	go(40);
	mark('end');
	return marks as Marks;
}
/** From there on, that steep: meters up per meter ahead. Corners get rounded. */
const grades = (at: Marks): Keys => [
	[0, 0],
	[at.street + 40, -0.015],
	[at.corner - 50, 0],
	[at.village + 60, -0.012],
	[at.country - 40, 0],
	[at.country + 80, 0.056],
	[at.country + 480, 0],
	[at.faster + 20, -0.056],
	[at.faster + 430, -0.008],
	[at.bridge - 50, 0],
	[at.bridge + BRIDGE + 30, 0.035],
	[at.over - 20, 0],
	[at.mouth + 8, -TUNNEL / 148],
	[at.mouth + 156, 0],
	[at.mouth + 260, 0.015],
	[(at.mouth + at['far-mouth']) / 2, -0.015],
	[at['far-mouth'] - 260, 0],
	[at['far-mouth'] - 156, TUNNEL / 148],
	[at['far-mouth'] - 8, 0],
	[at['far-mouth'] + 70, -0.028],
	[at.turn - 50, 0],
	[at.school + 40, -0.03],
	[at.yard - 80, 0]
];

export class Route extends Road {
	/** Meters of the whole way, from the end of the driveway to the last parking spot. */
	readonly long: number;
	readonly sections: Section[];
	readonly start: Place;
	readonly goal: Place;
	readonly signs: Standing[];
	readonly arms: Arm[] = [];
	/** Where the major road runs, from side road to side road: traffic stays on it. In this leg's meters, as all that follows. */
	readonly major: { from: number; to: number };
	/** Mouths of the motorway's tunnels. */
	readonly motorway: { from: number; to: number };
	readonly bridge: { from: number; to: number; water: number };
	readonly village: { from: number; to: number; crossing: number; bus: number };
	/** Parking spots at the preschool, across from `goal`'s row. */
	readonly spots: { s: number; d: number; taken: boolean }[];
	/** Walls and fences, for hits. */
	readonly walls: Wall[] = [];
	/** Where one has to know which way to go: before and through corners and ramps, and from how far before one should see it. */
	readonly turns: { from: number; to: number; seen: number }[];
	/** All ways off the route. */
	readonly gates: Gate[] = [];
	override readonly yards: Yard[] = [];
	override readonly grows: number = -110;
	readonly #at: Marks;
	readonly #half: number[] = [];
	readonly #lane: number[] = [];
	/** The motorway's own height, below ours at its ends. */
	readonly #low: number[] = [];
	readonly #near = new Map<number, number>();
	readonly #field = new Map<number, [y: number, far: number, thin: number]>();
	readonly #known: { x: number; y: number; z: number; thin: number }[] = [];
	/** Where the land is level for a building: middle, radius, and height. */
	readonly #pads: { x: number; z: number; r: number; y: number }[] = [];

	constructor(
		seed: number,
		readonly leg: Leg = 'there'
	) {
		let at!: Marks;
		super(seed, (add, now) => (at = draft(add, now)));
		this.#at = at;
		const L = (this.long = at.end);
		const over = (from: number, to: number) =>
			leg === 'back' ? { from: L - to, to: L - from } : { from, to };
		this.#profile(at);
		this.motorway = over(at.mouth, at['far-mouth']);
		this.major = over(at.village, at.turn);
		const middle = this.ys[(at.bridge + BRIDGE / 2) / STEP];
		this.bridge = { ...over(at.bridge, at.bridge + BRIDGE), water: middle - 8 };
		this.village = {
			...over(at.village, at.country),
			crossing: over(at.crossing, 0).from,
			bus: over(at.bus, 0).from
		};
		if (leg === 'back')
			Object.assign(this.village, { crossing: L - at.crossing, bus: L - at.crossing + 60 });
		this.#sides(at);
		const parts: [SectionKind, number, number][] = [
			['driveway', 0, 30],
			['street', at.street, 30],
			['village', at.corner, 50],
			['country', at.country, 70],
			['country', at.faster, 80],
			['bridge', at.bridge, 80],
			['country', at.bridge + BRIDGE, 80],
			['ramp', at.mouth + RAMP.parts, 70],
			['motorway', at.mouth + 60, 100],
			['ramp', at['far-mouth'] - 60, 70],
			['local', at['far-mouth'] - RAMP.parts, 50],
			['school', at.turn, 30],
			['yard', at.yard, 30]
		];
		this.sections = parts.map(([kind, from, limit], k) => {
			const one = over(from, parts[k + 1]?.[1] ?? L);
			return { kind, ...one, long: one.to - one.from, limit };
		});
		if (leg === 'back') this.sections.reverse();
		const home: Place = { name: 'home', s: 4, d: 0, turn: 0, long: 5.2, wide: 2.7 };
		const school: Place = { name: 'preschool', s: L - 6, d: -1.35, turn: 0, long: 5, wide: 2.7 };
		// It stands with its nose to the road at home, and to the fence at the preschool, also when one leaves. `s` is its rear axle.
		this.start =
			leg === 'back' ? { ...school, s: L - school.s, d: -school.d, turn: Math.PI } : home;
		this.goal = leg === 'back' ? { ...home, s: L - 7 } : school;
		this.spots = [-6.75, -4.05, -1.35, 1.35, 4.05, 6.75].map((d, k) => ({
			s: leg === 'back' ? 3 : L - 3,
			d: leg === 'back' ? -d : d,
			taken: k !== 2 && k !== 3 && hash(k, 7, 3) < 0.7
		}));
		this.#build(at);
		this.signs = this.#plates();
		this.#fill(at);
		this.#leaves();
		const { from: on, to: off } = this.motorway;
		this.turns = [
			...[over(22, at.street), over(at.corner, at.village), over(at.turn, at.school)].map(
				({ from, to }) => ({ from: Math.max(from - 38, 13), to: to + 7 })
			),
			{ from: on + RAMP.parts - 40, to: on - 10 },
			{ from: off - RAMP.gone - 30, to: off - RAMP.joins + 10 },
			// Out of the lot, for whoever has to turn around there first.
			...(leg === 'back' ? [{ from: 10, to: at.end - at.yard + 8 }] : [])
		]
			.map((one) => ({ ...one, seen: clamp(this.limit(one.from) * 1.9, 80, 190) }))
			.sort((a, b) => a.from - b.from);
	}
	/** This leg's meters as those of the way there, and the other way around. */
	#own(s: number) {
		return this.leg === 'back' ? this.long - s : s;
	}
	/** That place in the way there's meters, for what has to be the same both ways. */
	own(s: number, d: number) {
		return this.leg === 'back' ? { s: this.long - s, d: -d } : { s, d };
	}
	/** Meters since one left home, there and back. */
	since(s: number) {
		return this.leg === 'back' ? this.long + s : s;
	}

	#profile(at: Marks) {
		const steep = grades(at);
		const count = this.xs.length;
		const raw = Array.from({ length: count }, (_, n) => {
			const s = n * STEP;
			return steep.findLast(([from]) => from <= s)![1];
		});
		const wide = 11;
		let y = 0;
		for (let n = 0; n < count; n++) {
			let sum = 0;
			for (let k = -wide; k <= wide; k++) sum += raw[clamp(n + k, 0, count - 1)];
			this.ys[n] = y;
			y += (sum / (2 * wide + 1)) * STEP;
		}
		const [a, b] = [at.mouth + 210, at['far-mouth'] - 210].map((s) => Math.round(s / STEP));
		const half: Keys = [
			[0, 2.4],
			[18, 2.4],
			[at.street, 3],
			[at.corner, 3],
			[at.village, 4],
			[at.bridge - 30, 4],
			[at.bridge, 4.4],
			[at.bridge + BRIDGE, 4.4],
			[at.bridge + BRIDGE + 30, 4],
			[at.turn, 4],
			[at.school, 3.2],
			[at.yard - 4, 3.2],
			[at.yard + 10, 9],
			[at.end, 9]
		];
		const lane: Keys = [
			[0, 0],
			[14, 0],
			[at.street, 1.5],
			[at.corner, 1.5],
			[at.village, LANE],
			[at.turn, LANE],
			[at.school, 1.6],
			[at.yard + 8, 1.6],
			[at.end - 8, 1.35],
			[at.end, 1.35]
		];
		for (let n = 0; n < count; n++) {
			const s = n * STEP;
			this.#low[n] = this.ys[clamp(n, a, b)];
			this.#half[n] = between(half, s);
			this.#lane[n] = between(lane, s);
			const u = this.#zone(s);
			if (u < RAMP.parts) continue;
			const { to, middle } = ramp(u);
			this.#half[n] = to;
			this.#lane[n] = middle;
		}
		// What the land around goes by.
		const thin: Keys = [
			[0, 0.15],
			[at.corner, 0.2],
			[at.village, 0.08],
			[at.country - 60, 0.1],
			[at.country + 60, 1],
			[at.turn - 120, 1],
			[at.turn, 0.5],
			[at.yard - 60, 0.6],
			[at.end, 0.3]
		];
		for (let n = 0; n < count; n += 10) {
			const s = n * STEP;
			if (s > at.bridge + 10 && s < at.bridge + BRIDGE - 10) continue;
			this.#known.push({ x: this.xs[n], y: this.ys[n], z: this.zs[n], thin: between(thin, s) });
		}
	}
	/** Meters from the nearer tunnel's mouth toward the motorway: negative on top of the tunnel. */
	#zone(own: number) {
		const { mouth, 'far-mouth': far } = this.#at;
		return own < (mouth + far) / 2 ? own - mouth : far - own;
	}
	#sides(at: Marks) {
		const side = (s: number, ahead: boolean, half: number) => {
			const n = s / STEP;
			const heading = this.headings[n] + (ahead ? 0 : Math.PI);
			const [x, y, z] = [this.xs[n], this.ys[n], this.zs[n]];
			this.arms.push({ s: this.#own(s), x, y, z, heading, long: ARM.long, half });
			for (const far of [40, 80, 120, 160, 200, 240])
				this.#known.push({
					x: x + Math.sin(heading) * far,
					y,
					z: z + Math.cos(heading) * far,
					thin: far < 100 ? 0.6 : 1
				});
		};
		side(at.street, false, 3);
		side(at.village, false, 4);
		side(at.turn, true, 4);
	}

	#leaves() {
		for (const { s, x, y, z, heading, half } of this.arms) {
			const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
			const { out } = ARM;
			this.gates.push({
				kind: 'arm',
				x: x + sin * out,
				y,
				z: z + cos * out,
				heading,
				half: half + 2,
				near: out - 14,
				home: Math.max(s - 60, 8)
			});
		}
		const { from, to } = this.motorway;
		for (const [mouth, way] of [
			[from, -1],
			[to, 1]
		]) {
			const { x, z, heading } = this.place(mouth + way * TUBE.out, 0);
			this.gates.push({
				kind: 'tunnel',
				x,
				y: this.low(mouth),
				z,
				heading: heading + (way < 0 ? Math.PI : 0),
				half: TUBE.half + 1,
				near: TUBE.out + 120,
				// Onto the ramp that one should have taken, or off the one that one came by.
				home: way > 0 ? to - RAMP.straight + 20 : from + RAMP.down
			});
		}
	}

	// ---------------------------------------------------------------- Where one is

	override reach() {}
	override at(s: number): Spot {
		const back = this.leg === 'back';
		const own = this.#own(s);
		const most = this.curves.length;
		const n = clamp(own / STEP, 0, most);
		const k = Math.min(Math.floor(n), most - 1);
		const t = n - k;
		const heading = mix(this.headings[k], this.headings[k + 1], t);
		// Beyond both ends it goes straight on.
		const past = own - n * STEP;
		return {
			x: mix(this.xs[k], this.xs[k + 1], t) + past * Math.sin(heading),
			y: mix(this.ys[k], this.ys[k + 1], t),
			z: mix(this.zs[k], this.zs[k + 1], t) + past * Math.cos(heading),
			heading: back ? heading + Math.PI : heading,
			curve: past ? 0 : back ? -this.curves[k] : this.curves[k]
		};
	}
	override find(x: number, z: number, near?: number): { s: number; d: number } {
		let s = near ?? this.#closest(x, z);
		let d = 0;
		for (let k = 0; k < 6; k++) {
			const at = this.at(s);
			const [dx, dz] = [x - at.x, z - at.z];
			const [sin, cos] = [Math.sin(at.heading), Math.cos(at.heading)];
			const along = dx * sin + dz * cos;
			d = dx * cos - dz * sin;
			// Beyond the middle of a tight corner's circle, there's nothing to gain.
			if (Math.abs(along) < 0.01 || (near === undefined && d * at.curve > 0.8)) break;
			s = clamp(s + along / Math.max(1 - d * at.curve, 0.4), -300, this.long + 300);
		}
		return { s, d };
	}
	/** The nearest known point, by looking at all of them once for each few meters of land. */
	#closest(x: number, z: number) {
		const [i, j] = [Math.floor(x / 8), Math.floor(z / 8)];
		const key = i * 65536 + j;
		let first = this.#near.get(key);
		const far = (n: number) => (this.xs[n] - x) ** 2 + (this.zs[n] - z) ** 2;
		if (first === undefined) {
			const [u, v] = [(i + 0.5) * 8, (j + 0.5) * 8];
			let least = Infinity;
			for (let n = 0; n < this.xs.length; n += 4) {
				const now = (this.xs[n] - u) ** 2 + (this.zs[n] - v) ** 2;
				if (now < least) [least, first] = [now, n];
			}
			this.#near.set(key, first!);
		}
		let best = first!;
		const last = this.xs.length - 1;
		for (let n = Math.max(first! - 8, 0); n <= Math.min(first! + 8, last); n++)
			if (far(n) < far(best)) best = n;
		return this.#own(best * STEP);
	}
	/** Where the major road goes on, straight past our corner. `off`: that's on a side road, and not on ours. */
	through(s: number, d: number) {
		const { from, to } = this.major;
		const on = clamp(s, from, to);
		const at = this.at(on);
		const [sin, cos] = [Math.sin(at.heading), Math.cos(at.heading)];
		const past = s - on;
		return {
			x: at.x + cos * d + sin * past,
			y: at.y,
			z: at.z - sin * d + cos * past,
			heading: at.heading,
			off: past !== 0
		};
	}
	/** A place on the map as `through` counts it, close to that end of the major road. */
	along(x: number, z: number, end: 'from' | 'to') {
		const s = this.major[end];
		const at = this.at(s);
		const [dx, dz] = [x - at.x, z - at.z];
		const [sin, cos] = [Math.sin(at.heading), Math.cos(at.heading)];
		return { s: s + dx * sin + dz * cos, d: dx * cos - dz * sin };
	}

	// ---------------------------------------------------------------- What's paved

	#of(list: number[], s: number) {
		const n = clamp(this.#own(s) / STEP, 0, list.length - 1);
		const k = Math.min(Math.floor(n), list.length - 2);
		return mix(list[k], list[k + 1], n - k);
	}
	override half(s: number) {
		return this.#of(this.#half, s);
	}
	override lane(s: number) {
		return this.#of(this.#lane, s);
	}
	/** The motorway's height, also in its tunnels. */
	low(s: number) {
		return this.#of(this.#low, s);
	}
	/** The paved strips across the road: on the left, in the middle, and on the right. At a place where they part, both kinds are there. */
	strips(s: number): [Strip?, Strip?, Strip?] {
		const { y } = this.at(s);
		const u = this.#zone(this.#own(s));
		const half = this.half(s);
		if (u < RAMP.parts) return [, { from: -half, to: half, y }];
		const { from, to } = ramp(u);
		const middle =
			u === RAMP.parts
				? { from: -half, to: half, y }
				: u >= 0
					? { from: -EDGE8, to: EDGE8, y: this.low(s) }
					: undefined;
		return [{ from, to, y }, middle, { from: -to, to: -from, y }];
	}
	/** How far a place in or below a tunnel's mouth has to stay below everything, for the land there. */
	sunk(s: number, d: number) {
		const u = this.#zone(this.#own(s));
		if (u < -TUBE.long - 8) return;
		const { from, to } = ramp(u);
		const far = Math.abs(d);
		if (u < 4 ? far < (u < -30 ? 16 : Math.min(from + 1, 13)) : far < to + 0.5)
			return this.low(s) - 1.2;
	}
	/** Meters from the nearer tunnel's mouth, toward the motorway. */
	mouth(s: number) {
		return this.#zone(this.#own(s));
	}
	/** Whether someone at that height is on the motorway's level, where our road is well above it. */
	below(s: number, high: number) {
		const u = this.#zone(this.#own(s));
		if (u < -TUBE.long - 6) return false;
		const [low, { y }] = [this.low(s), this.at(s)];
		return y - low > 2 && high < (y + low) / 2;
	}
	/** Steel combs at both ends of the bridge, which stand a bit higher than the rest. */
	#comb(s: number) {
		const { from, to } = this.bridge;
		const off = Math.min(Math.abs(s - from), Math.abs(s - to));
		return off < 0.3 ? 0.014 * (1 - off / 0.3) : 0;
	}
	override deck(s: number, d: number, x?: number, z?: number, high?: number): Deck {
		if (high !== undefined) {
			const u = this.#zone(this.#own(s));
			const { from, to } = this.bridge;
			// In a tunnel, all of it is tarmac.
			if (u < 0 && Math.abs(d) < TUBE.half + 1.5 && this.below(s, high))
				return {
					y: this.low(s),
					out: -1,
					lat: Math.min(...LANES.map((one) => Math.abs(Math.abs(d) - one)))
				};
			// Below the bridge, there's only the land.
			if (s > from - 2 && s < to + 2 && Math.abs(d) < 14 && high < this.at(s).y - 3)
				return { y: this.at(s).y, out: 14, lat: 14 };
		}
		const deck = this.#strip(s, d);
		if (deck.out < 0) deck.y += this.#comb(s);
		if (x === undefined || z === undefined || deck.out <= 0 || deck.island) return deck;
		for (const arm of this.arms) {
			const [dx, dz] = [x - arm.x, z - arm.z];
			if (dx * dx + dz * dz > (arm.long + 40) ** 2) continue;
			const [sin, cos] = [Math.sin(arm.heading), Math.cos(arm.heading)];
			const along = dx * sin + dz * cos;
			if (along < -1) continue;
			const side = Math.abs(dx * cos - dz * sin);
			const out = Math.max(side - arm.half, along - arm.long);
			if (out < deck.out) return { y: arm.y, out, lat: side - arm.half / 2 };
		}
		return deck;
	}
	#strip(s: number, d: number): Deck {
		const far = Math.abs(d);
		const { y } = this.at(s);
		const u = this.#zone(this.#own(s));
		if (u < RAMP.parts) {
			// The way ends behind the last spot, and in front of the garage.
			const past = Math.max(-s, s - this.long);
			return { y, out: Math.max(far - this.half(s), past), lat: far - this.lane(s) };
		}
		const { from, to, middle } = ramp(u);
		const joined = u > 0 && from <= EDGE8 + 0.01;
		if (far >= from)
			return {
				y,
				out: joined || from < 0.01 ? far - to : Math.max(far - to, from - far),
				lat: far - middle
			};
		const low = this.low(s);
		if (u >= 0 && far <= EDGE8)
			return {
				y: low,
				out: joined ? -1 : far - EDGE8,
				lat: Math.min(...LANES.map((one) => Math.abs(far - one)))
			};
		// The wall stands right beside the motorway.
		const out = u >= 0 ? Math.min(from - far, far - EDGE8) : from - far;
		return { y: u >= 0 && far < this.#wall(from) ? low : y, out, lat: 3, island: true };
	}
	/** The wall between the motorway and a ramp beside it, whose inner edge is that far from the middle. */
	#wall(from: number) {
		return Math.max(from - 0.75, EDGE8 + 0.02);
	}
	override skirt(s: number) {
		const { from, to } = this.bridge;
		return mix(0.3, 9, Math.max(smooth(from + 8, from - 6, s), smooth(to - 8, to + 6, s)));
	}
	rails(s: number): Rail[] {
		const { from, to } = this.bridge;
		if (s > from - 14 && s < to + 14) {
			const d = this.half(s) + 0.22;
			return [d, -d].map((one) => ({ kind: 'bridge', d: one }));
		}
		const u = this.#zone(this.#own(s));
		if (u < -60) return [];
		const all: Rail[] = [];
		if (u >= 4) all.push({ kind: 'wire', d: 0 });
		if (u < RAMP.down) {
			const { from: inner, to: outer } = ramp(u);
			for (const side of [1, -1]) {
				all.push({ kind: 'beam', d: side * (inner - 0.35) });
				all.push({ kind: 'beam', d: side * (outer + 0.45) });
			}
		}
		return all;
	}

	/** All that's solid along it, for one on the motorway's level (`below`) or on ours. */
	*sides(s: number, below: boolean): Generator<Rail> {
		const u = this.#zone(this.#own(s));
		if (u >= 0 || !below) yield* this.rails(s);
		let wall = 0;
		if (u < 0) wall = below ? TUBE.half : 0;
		else if (u < RAMP.down && this.at(s).y - this.low(s) > 0.25) wall = this.#wall(ramp(u).from);
		if (!wall) return;
		yield { kind: 'wall', d: wall };
		yield { kind: 'wall', d: -wall };
	}

	// ---------------------------------------------------------------- The rules

	section(s: number) {
		return this.sections.find(({ to }) => s < to) ?? this.sections.at(-1)!;
	}
	limit(s: number) {
		return this.section(s).limit;
	}
	/** Meters across to where one parks, and to where one waits for others. */
	override hard() {
		return 0.25;
	}
	override wild(s: number) {
		const { kind, from, to } = this.section(s);
		return kind === 'country' && s > from + 30 && s < to - 60 && !this.rails(s + 60).length;
	}
	/** Whether ice may lie there: the same both ways, unlike `wild`. */
	icy(s: number) {
		const { kind, from, to } = this.section(s);
		if (kind !== 'country' || s < from + 60 || s > to - 60) return false;
		return !this.rails(s + 60).length && !this.rails(s - 60).length;
	}
	/** 0 to 1: how much packed snow lies there. Salt keeps the big roads clear. */
	white(s: number) {
		const { kind } = this.section(s);
		return (
			{ street: 0.75, driveway: 0.8, school: 0.7, yard: 0.75, village: 0.35 }[kind as string] ??
			(kind === 'country' ? 0.3 : kind === 'local' ? 0.3 : 0.05)
		);
	}
	/** Air from the side, in m/s to the left of the road's way: over the water there's nothing in its way. */
	wind(s: number, time: number) {
		const { from, to } = this.bridge;
		const open = smooth(from - 25, from + 25, s) * smooth(to + 25, to - 25, s);
		if (!open) return 0;
		const gusts = 9 + 7 * noise(time, 3, 1.7, this.seed) - 2;
		return open * gusts * (this.leg === 'back' ? -1 : 1);
	}

	// ---------------------------------------------------------------- The land

	/** Height, distance from any road, and share of forest at a corner of a wide grid: soft everywhere, however the road bends. */
	#corner(i: number, j: number) {
		const key = i * 65536 + j;
		const known = this.#field.get(key);
		if (known) return known;
		const [x, z] = [i * GRID, j * GRID];
		const far = this.#known.map((one) => (one.x - x) ** 2 + (one.z - z) ** 2);
		const least = Math.min(...far);
		const wide = 2 * (24 + 0.3 * Math.sqrt(least)) ** 2;
		let [all, y, thin] = [0, 0, 0];
		this.#known.forEach((one, k) => {
			const weight = Math.exp(-(far[k] - least) / wide);
			all += weight;
			y += weight * one.y;
			thin += weight * one.thin;
		});
		const made: [number, number, number] = [y / all, Math.sqrt(least), thin / all];
		this.#field.set(key, made);
		return made;
	}
	#soft(x: number, z: number, which: 0 | 1 | 2) {
		const [u, v] = [x / GRID, z / GRID];
		const [i, j] = [Math.floor(u), Math.floor(v)];
		const [s, t] = [u - i, v - j];
		return mix(
			mix(this.#corner(i, j)[which], this.#corner(i + 1, j)[which], s),
			mix(this.#corner(i, j + 1)[which], this.#corner(i + 1, j + 1)[which], s),
			t
		);
	}
	/** Meters from the middle of the river, which winds a bit away from the bridge. */
	river(x: number, z: number) {
		const at = this.at((this.bridge.from + this.bridge.to) / 2);
		const [dx, dz] = [x - at.x, z - at.z];
		// The same from both ends.
		const way = this.leg === 'back' ? -1 : 1;
		const along = way * (dx * Math.sin(at.heading) + dz * Math.cos(at.heading));
		const across = way * (dx * Math.cos(at.heading) - dz * Math.sin(at.heading));
		return along + 22 * Math.sin(across / 75) * smooth(15, 90, Math.abs(across));
	}
	override land(x: number, z: number) {
		const far = this.#soft(x, z, 1);
		const rises = 12 * noise(x, z, 260, 1) + 5 * noise(x, z, 110, 2) - 7;
		let y = this.#soft(x, z, 0) + rises * smooth(14, 110, far) - 0.15;
		const wet = Math.abs(this.river(x, z));
		if (wet < 80) y = mix(this.bridge.water - 0.8, y, smooth(38, 74, wet));
		for (const pad of this.#pads) {
			const off = Math.hypot(x - pad.x, z - pad.z);
			if (off < pad.r + 9) y = mix(pad.y, y, smooth(pad.r, pad.r + 9, off));
		}
		return y;
	}
	override thin(x: number, z: number) {
		return this.#soft(x, z, 2);
	}
	override bare(x: number, z: number) {
		if (Math.abs(this.river(x, z)) < 58) return true;
		return this.#pads.some((pad) => Math.hypot(x - pad.x, z - pad.z) < pad.r + 1);
	}

	// ---------------------------------------------------------------- What stands there

	/** Buildings, by the way there. */
	#build(at: Marks) {
		const place = (own: number, d: number) => {
			const back = this.leg === 'back';
			return this.place(this.#own(own), back ? -d : d);
		};
		const heads = (own: number) =>
			this.at(this.#own(own)).heading - (this.leg === 'back' ? Math.PI : 0);
		const add = (
			kind: Yard['kind'],
			own: number,
			d: number,
			turn: number,
			half: Yard['half'],
			r = 0
		) => {
			const { x, y, z } = place(own, d);
			const level = y + (kind === 'villa' ? 0.25 : 0);
			this.#pads.push({ x, z, r: r || Math.max(...half) + 2, y: level });
			this.yards.push({ kind, x, y: level, z, turn: heads(own) + turn, half });
		};
		add('home', 7, 10.5, 0, [6, 3.9], 13);
		add('garage', 3, -7, 0, [3, 1.9], 6);
		for (let own = at.street + 48; own < at.corner - 40; own += 52)
			for (const side of [1, -1]) {
				if (hash(own, side, 41) < 0.2) continue;
				const d = side * (17 + 5 * hash(own, side, 42));
				add('villa', own + 14 * side, d, hash(own, side, 43) < 0.5 ? 0 : Math.PI / 2, [5.4, 3.8]);
			}
		for (let own = at.village + 40; own < at.country - 20; own += 46)
			for (const side of [1, -1]) {
				if (hash(own, side, 44) < 0.15) continue;
				// The bus stops there.
				const near = Math.min(Math.abs(own - at.bus), Math.abs(own - at.crossing + 60)) < 24;
				const d = side * (18 + (near ? 4 : 0) + 6 * hash(own, side, 45));
				add('villa', own + 9 * side, d, hash(own, side, 46) < 0.6 ? 0 : Math.PI / 2, [5.4, 3.8]);
			}
		add('shelter', at.bus, -8.6, 0, [1.6, 0.7], 3);
		add('shelter', at.crossing - 60, 8.6, Math.PI, [1.6, 0.7], 3);
		add('preschool', at.end + 21, 3, Math.PI / 2, [13, 4.6], 24);
		const wall = (
			own: number,
			d: number,
			long: number,
			wide: number,
			low = false,
			gives?: number
		) => {
			const { x, z } = place(own, d);
			this.walls.push({ x, z, heading: heads(own) + Math.PI / 2, long, wide, low, gives });
		};
		// Full on the gas out of a parking spot, where one has to go backward, doesn't end the trip.
		wall(at.end + 1.2, 0, 11, 0.15, false, 5.5);
		for (const [mouth, out] of [
			[at.mouth, -1],
			[at['far-mouth'], 1]
		]) {
			// What keeps one on top, what's beside the mouth, and what's at the tunnel's end.
			wall(mouth + out * 1.2, 0, 10.2, 0.3);
			for (const side of [1, -1])
				wall(mouth + out * 0.35, side * (TUBE.half + 1.6), 1.6, 0.35, true);
			wall(mouth + out * (TUBE.long - 1), 0, TUBE.half + 1, 0.5, true);
		}
	}
	#plates(): Standing[] {
		const all: Standing[] = [];
		const there = this.leg === 'there';
		const add = (kind: RouteSign, s: number, more = 1.5) =>
			all.push({ kind, s, d: -this.half(s) - more });
		let limit = 0;
		for (const one of this.sections) {
			// The road's own number begins where it's ours.
			if (one.limit !== limit && one.kind !== 'driveway' && one.kind !== 'yard') {
				add(`limit-${one.limit}` as RouteSign, one.from + (one.kind === 'motorway' ? 0 : 12));
				limit = one.limit;
			}
		}
		const { village, bridge, motorway, major, goal } = this;
		add('children', village.crossing - 75);
		add('crossing', village.crossing - 2.4);
		add('bus', village.bus + 9);
		add('wind', bridge.from - 110);
		add('town', village.from + (there ? 26 : -4));
		add('town-end', village.to - (there ? 0 : 40));
		add('guide-motorway', there ? bridge.to + 60 : major.from + 70, 2.4);
		add('motorway', motorway.from + RAMP.parts + 8);
		add('guide-exit', motorway.to - 640, 2.6);
		add('exit', motorway.to - 300, 2.2);
		add('motorway-end', motorway.to - 110);
		if (there) {
			add('give-way', major.from - 38);
			add('guide-village', major.from - 62, 2);
			add('guide-school', major.to - 45, 2.2);
			add('children', goal.s - 95);
		} else {
			add('give-way', major.from - 38);
			add('guide-village', major.from - 62, 2);
			add('guide-home', major.to - 45, 2.2);
		}
		return all.sort((a, b) => a.s - b.s);
	}
	/** One lay-by on the driver's own side, one power line, and no lakes. */
	#fill(at: Marks) {
		const own = this.leg === 'back' ? at.faster + 300 : at.faster - 75;
		const s = this.#own(own);
		const pick = hash(this.seed, 3, 71);
		const spot: Pocket = {
			s,
			side: -1,
			holds: pick < 0.55 ? 'police' : pick < 0.8 ? 'car' : 'nothing'
		};
		for (let k = 0; k < 6; k++) {
			this.pockets.set(k, k === Math.floor(s / 1500) ? spot : null);
			this.sites.set(k, null);
		}
		const line = this.#own(at.country + 330);
		const site: Site = { kind: 'line', s: line, slant: 0.25 };
		this.sites.set(Math.floor(line / 1300), site);
	}
}
/** One side's own strip, that far from its tunnel's mouth: from where to where it reaches, away from the middle, and where one drives on it. */
export function ramp(u: number) {
	const { parts, joins, straight, moved, gone } = RAMP;
	const wide = mix(2.15, 2.75, smooth(parts, -60, u));
	const middle = mix(mix(LANE, 14, smooth(parts, -8, u)), EDGE8 + 1.75, smooth(150, joins, u));
	const to = mix(middle + wide, EDGE8 + SHOULDER, smooth(moved - 20, gone, u));
	const from = Math.max(middle - wide, u > 0 ? EDGE8 : 0);
	return { from, to, middle: mix(middle, LANES[1], smooth(straight, moved, u)) };
}
