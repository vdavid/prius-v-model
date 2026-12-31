/**
 * The look around the car: whose turn the camera is (the drive's, the player's, or its own after a crash), where it may go, and how it gets there.
 * No picture in here, so `orbit.test.ts` can hold it to its rules. Angles are in radians, lengths in meters.
 */
import type { Hit } from './hits';
import { clamp, mix, smooth } from './random';
import { dot, plus, unit, type Turn, type V, axes } from './space';

/** Up to that many km/h one can look around, and from that many on the usual view comes back. */
export const SLOW = { on: 5, off: 6.5 };
export const slow = (was: boolean, kmh: number) => kmh <= (was ? SLOW.off : SLOW.on);

/** Where a camera is, seen from the car's middle, and what it looks at. */
export interface Pose {
	/** Which way from there, on the map: 0 is toward +z, and π/2 toward +x. */
	around: number;
	/** How far up. */
	up: number;
	far: number;
	/** What it looks at, from the car's middle. */
	at: V;
	/** From the picture's top to its bottom, in degrees. */
	view: number;
}
const DEG = Math.PI / 180;
export const LIMITS = {
	near: 0.5,
	far: 15,
	low: -20 * DEG,
	high: 86 * DEG,
	aside: 2.4,
	under: 0.7,
	over: 1.5
};

export const way = ({ around, up }: Pick<Pose, 'around' | 'up'>): V => [
	Math.sin(around) * Math.cos(up),
	Math.sin(up),
	Math.cos(around) * Math.cos(up)
];
export const eyeOf = (pose: Pose): V => plus(pose.at, way(pose), pose.far);
/** Around by less than half a turn. */
export const turnTo = (from: number, to: number) => {
	const off = to - from;
	return Math.atan2(Math.sin(off), Math.cos(off));
};
/** The camera there, as a pose around what it looks at. */
export function poseOf(eye: V, at: V, view: number): Pose {
	const off = plus(eye, at, -1);
	const far = Math.hypot(...off);
	return { around: Math.atan2(off[0], off[2]), up: Math.asin(off[1] / (far || 1)), far, at, view };
}
/** Between two of them, around the car and never through it. `turn`: how far around, if not the short way. */
export function between(a: Pose, b: Pose, t: number, turn = turnTo(a.around, b.around)): Pose {
	return {
		around: a.around + turn * t,
		up: mix(a.up, b.up, t),
		far: mix(a.far, b.far, t),
		at: plus(a.at, plus(b.at, a.at, -1), t),
		view: mix(a.view, b.view, t)
	};
}

// -------------------------------------------------------------------- The car's own skin

/** The car from the side, roughly: how high its skin is at that `z`, from its nose to its tail. */
const TOP: [z: number, y: number][] = [
	[2.35, 0.72],
	[2.05, 0.95],
	[1.25, 1.1],
	[0.3, 1.58],
	[-1.5, 1.6],
	[-2.35, 1.1]
];
/** Whether a place in the car's own meters is in the car, or closer to it than that. */
export function inCar([x, y, z]: V, air = 0.13): boolean {
	if (Math.abs(z) > 2.35 + air || y < 0.1 - air) return false;
	const at = clamp(z, -2.35, 2.35);
	const next = Math.max(
		TOP.findIndex(([a]) => a <= at),
		1
	);
	const [[a, high], [b, low]] = [TOP[next - 1], TOP[next]];
	if (y > mix(high, low, (a - at) / (a - b)) + air) return false;
	const half = y < 0.95 ? 0.9 : mix(0.9, 0.62, clamp((y - 0.95) / 0.65, 0, 1));
	return Math.abs(x) < half + air;
}

/** What a camera has to keep off. All places are in the world. */
export interface Room {
	middle: V;
	turn: Turn;
	/** The car's own origin, around which it's turned. */
	origin: V;
	ground(x: number, z: number): number;
	at(place: V): 'solid' | 'twigs' | undefined;
	between(from: V, to: V, skip?: number): number;
}
const OVER = 0.28;
/** Where the camera may be for a pose: above the ground, out of the car, and in nothing else. */
export function keepOff(pose: Pose, room: Room): { eye: V; far: number } {
	const [left, up, ahead] = axes(room.turn);
	const to = plus(room.middle, pose.at);
	const goes = way(pose);
	const place = (far: number): V => {
		const [x, y, z] = plus(to, goes, far);
		const ground = Math.max(
			...[0, 0.3, -0.3].flatMap((a) => [room.ground(x + a, z), room.ground(x, z + a)])
		);
		return [x, Math.max(y, ground + OVER), z];
	};
	const inside = (spot: V) => {
		const off = plus(spot, room.origin, -1);
		return inCar([dot(off, left), dot(off, up), dot(off, ahead)]);
	};
	let { far } = pose;
	let eye = place(far);
	// Into something else: closer to the car, unless that's where the thing is as well.
	if (room.at(eye))
		for (let nearer = far - 0.1; nearer > 0.9; nearer -= 0.1) {
			const spot = place(nearer);
			if (room.at(spot) || inside(spot)) continue;
			[far, eye] = [nearer, spot];
			break;
		}
	for (let k = 0; k < 140 && inside(eye); k++) eye = place((far += 0.04));
	return { eye, far };
}

// -------------------------------------------------------------------- What the player does

export const turned = (pose: Pose, dx: number, dy: number): Pose => ({
	...pose,
	around: pose.around - dx,
	up: clamp(pose.up + dy, LIMITS.low, LIMITS.high)
});
/** Meters to the picture's right and up. */
export function moved(pose: Pose, right: number, up: number): Pose {
	const [sin, cos] = [Math.sin(pose.around), Math.cos(pose.around)];
	const [lean, flat] = [Math.sin(pose.up), Math.cos(pose.up)];
	let [x, y, z] = plus(plus(pose.at, [cos, 0, -sin], right), [-sin * lean, flat, -cos * lean], up);
	const off = Math.hypot(x, z);
	const held = Math.min(1, LIMITS.aside / (off || 1));
	return { ...pose, at: [x * held, clamp(y, -LIMITS.under, LIMITS.over), z * held] };
}
/** `by` below 1 goes closer. `right` and `up`: what stays where it is in the picture, in meters from its middle. */
export function zoomed(pose: Pose, by: number, right = 0, up = 0): Pose {
	const far = clamp(pose.far * by, LIMITS.near, LIMITS.far);
	const goes = 1 - far / pose.far;
	return { ...moved(pose, right * goes, up * goes), far };
}

// -------------------------------------------------------------------- After a crash

export interface Shot {
	name: 'side' | 'bags' | 'around';
	pose: Pose;
	/** For how long, and how far it turns meanwhile, back and forth if it has to. */
	lasts: number;
	turns: number;
	/** All the way around, and on. */
	whole?: boolean;
}
export interface Wreck {
	room: Room;
	/** Its heading on the map. */
	heading: number;
	/** The hit that counts. */
	hit?: Hit;
	/** Whether airbags are open: in front, or on which side. */
	bags?: 'front' | 'left' | 'right';
	/** The picture's width through its height. */
	aspect: number;
	/** How much of its height has nothing lying over it, from 0 to 1. */
	free?: number;
}
const VIEW = 44;
/** From where one sees all of the car, in a picture of that shape, of whose height only a part is free. */
export function fits(aspect: number, free = 1, view = VIEW) {
	const high = Math.tan((view / 2) * DEG);
	return clamp(Math.max(2.75 / (high * aspect), 1.65 / (high * free)) + 0.6, 4.6, LIMITS.far);
}
/** More than that between the camera and the car, and it isn't a good place. */
const CLEAR = 0.5;

/** What to show of a wreck, in order: the side that was hit, the airbags through the glass, and then all around, as far as nothing is in the way. */
export function plan({ room, heading, hit, bags, aspect, free = 1 }: Wreck): Shot[] {
	const [left, up, ahead] = axes(room.turn);
	const lies = up[1] < 0.6;
	const view = aspect < 1 ? 58 : VIEW;
	const far = fits(aspect, free, view);
	/** How bad it is: what's between, and how far it had to go from what one wants. */
	const costs = (pose: Pose) => {
		const eye = plus(room.middle, eyeOf(pose));
		const lost = Math.max(room.ground(eye[0], eye[2]) + OVER - eye[1], 0);
		const to = plus(room.middle, pose.at);
		// All of the car, and not only its middle.
		const ends = [-1.6, 0, 1.6].map((on) =>
			room.between(eye, plus(to, plus(ahead, [0, ahead[1], 0], -1), on), 1)
		);
		return Math.max(...ends) + lost * 3 + (room.at(eye) ? 5 : 0);
	};
	/** The best one, with some room to turn to one of its sides. */
	const best = (all: { pose: Pose; off: number }[], by: number) => {
		const rated = all.map(({ pose, off }) => {
			const [a, b] = [by, -by].map((turn) => costs({ ...pose, around: pose.around + turn }));
			return { pose, cost: costs(pose) + Math.min(a, b) + off, turns: a <= b ? by : -by };
		});
		return rated.reduce((a, b) => (b.cost < a.cost ? b : a));
	};
	const shots: Shot[] = [];

	// On its side, its roof tells more than its belly.
	const roof = Math.atan2(up[0], up[2]);
	const goal = lies && Math.abs(up[1]) < 0.8 ? roof : heading + (hit?.from ?? 0);
	const beside: { pose: Pose; off: number }[] = [];
	for (const off of [40, 60, 25, 80, 100, 125, 150, 180])
		for (const side of [1, -1])
			for (const high of [13, 24, 38, 55])
				beside.push({
					pose: { around: goal + off * side * DEG, up: high * DEG, far, at: [0, 0, 0], view },
					off: Math.abs(off - 40) / 90 + (high - 13) / 60
				});
	const { pose: first, turns } = best(beside, 14 * DEG);
	shots.push({ name: 'side', pose: first, lasts: 5, turns });

	if (bags) {
		// Ways into the cabin, in the car: through the front window, the corner of the windshield, and the windshield.
		const side = bags === 'right' ? -1 : 1;
		const ways: V[] = [
			[0.9, 0.3, 0.62],
			[0.6, 0.36, 0.95],
			[0, 0.4, 1],
			[-0.6, 0.36, 0.95],
			[-0.9, 0.3, 0.62]
		];
		const spot = bags === 'front' ? [0.12, 1.08, 0.45] : [0.3, 1.12, 0.2];
		const inCars = (one: number[], from: V): V =>
			plus(plus(plus(from, left, one[0]), up, one[1]), ahead, one[2]);
		const at = plus(inCars([spot[0] * side, spot[1], spot[2]], room.origin), room.middle, -1);
		const looks = ways.map((one, k) => {
			const [x, y, z] = unit(inCars([one[0] * side, one[1], one[2]], [0, 0, 0]));
			const high = Math.asin(y);
			const into = { around: Math.atan2(x, z), up: clamp(high, 6 * DEG, 60 * DEG) };
			const bent = Math.abs(high - into.up);
			return {
				pose: { ...into, far: aspect < 1 ? 3.3 : 2.7, at, view },
				// Beside the bags at a door, or before those in front.
				off: k * 0.25 + bent * 4
			};
		});
		const { pose, cost, turns } = best(looks, 16 * DEG);
		if (cost < 4) shots.push({ name: 'bags', pose, lasts: 7, turns });
	}

	// The widest part of the circle that's free, as low as that goes.
	const STEPS = 48;
	const step = (2 * Math.PI) / STEPS;
	let widest = { from: 0, long: 0, up: 0, rates: -1 };
	for (const high of [16, 27, 42, 58, 74]) {
		const pose = { up: high * DEG, far, at: [0, 0, 0] as V, view };
		const all = Array.from({ length: STEPS }, (_, k) => costs({ ...pose, around: k * step }));
		// Under a tree, twigs are everywhere.
		const open = all.map((one) => one < Math.max(CLEAR, Math.min(Math.min(...all) * 1.3, 3)));
		if (high < 45 && open.every(Boolean)) {
			widest = { from: 0, long: STEPS, up: high, rates: 1 };
			break;
		}
		for (let from = 0; from < STEPS; from++) {
			if (!open[from] || open[(from + STEPS - 1) % STEPS]) continue;
			let long = 0;
			while (open[(from + long) % STEPS]) long++;
			// From up high, there's little to see.
			const rates = (long / STEPS) * (1 - high / 80) ** 2;
			if (rates > widest.rates) widest = { from, long, up: high, rates };
		}
		// Much of the circle from down here is better than all of it from above.
		if (widest.long > STEPS * 0.4) break;
	}
	const whole = widest.long === STEPS;
	const last = shots.at(-1)!.pose;
	if (widest.long > 3) {
		const room = (widest.long - 1) * step;
		shots.push({
			name: 'around',
			pose: {
				around: whole ? last.around : widest.from * step + room / 2,
				up: widest.up * DEG,
				far,
				at: [0, 0, 0],
				view
			},
			lasts: Infinity,
			turns: whole ? 0 : room / 2,
			whole
		});
	}
	return shots;
}

/** How fast it goes around, in radians per second, and how long it takes from one shot to the next. */
const PACE = { around: 8 * DEG, goes: 2.4 };
/** Goes from shot to shot, and stays at the last one. */
export class Tour {
	readonly shots: Shot[];
	#nth = 0;
	#since = 0;
	#from: Pose;
	#turn = 0;
	readonly #still: boolean;
	readonly #costs: (pose: Pose) => number;

	/** `from`: where the camera is now, if it goes from there. `still`: one good view, and nothing moves. */
	constructor(wreck: Wreck, from: Pose | undefined, still: boolean) {
		const { room } = wreck;
		this.#still = still;
		this.#costs = (pose) => room.between(plus(room.middle, eyeOf(pose)), room.middle, 1);
		this.shots = plan(wreck);
		if (still)
			this.shots = [this.shots.find(({ name }) => name === 'bags') ?? this.shots[0]].map((one) => ({
				...one,
				// Further off, so that the one picture has more of the car.
				pose: { ...one.pose, far: one.pose.far * (one.name === 'bags' ? 1.25 : 1) }
			}));
		this.#from = from ?? this.shots[0].pose;
		this.#turn = from ? this.#best(from, this.#now(0)) : 0;
	}
	get name() {
		return this.shots[this.#nth].name;
	}
	/** Which way around has less in it. */
	#best(from: Pose, to: Pose) {
		const short = turnTo(from.around, to.around);
		const long = short - Math.sign(short || 1) * 2 * Math.PI;
		const rate = (turn: number) => {
			let sum = Math.abs(turn) * 0.6;
			for (let t = 0.1; t < 1; t += 0.1) sum += this.#costs(between(from, to, t, turn));
			return sum;
		};
		return rate(long) < rate(short) ? long : short;
	}
	/** Where the shot has the camera after so many seconds. */
	#now(seconds: number): Pose {
		const { pose, turns, lasts, whole } = this.shots[this.#nth];
		if (this.#still) return pose;
		if (whole) return { ...pose, around: pose.around + PACE.around * seconds };
		const round = lasts < Infinity ? lasts * 2 : Math.max((turns * Math.PI) / PACE.around, 8);
		return {
			...pose,
			around:
				pose.around + turns * Math.sin((seconds / round) * Math.PI * (lasts < Infinity ? 1 : 2))
		};
	}
	step(seconds: number): Pose {
		if (this.#still) return this.#now(0);
		this.#since += seconds;
		const { lasts } = this.shots[this.#nth];
		if (this.#since > lasts + PACE.goes && this.#nth < this.shots.length - 1) {
			this.#from = this.#pose();
			this.#nth++;
			this.#since = seconds;
			this.#turn = this.#best(this.#from, this.#now(0));
		}
		return this.#pose();
	}
	#pose() {
		const to = this.#now(this.#since);
		const t = smooth(0, 1, this.#since / PACE.goes);
		if (t >= 1) return to;
		const drift = to.around - this.#now(0).around;
		return between(this.#from, to, t, this.#turn + drift);
	}
}
