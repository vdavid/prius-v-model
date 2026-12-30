import type { Driving } from './driving';
import { REAL } from './real';
import { dot, plus, type V } from './space';
import { TUNE } from './tune';

/** Boxes on the map, turned any way: whether two of them touch, and what happens then. */
export interface Box {
	x: number;
	z: number;
	/** Radians to the left of +z. */
	heading: number;
	/** Half its length and half its width. */
	long: number;
	wide: number;
}
export function touch(a: Box, b: Box): boolean {
	const [dx, dz] = [b.x - a.x, b.z - a.z];
	const reach = Math.hypot(a.long, a.wide) + Math.hypot(b.long, b.wide);
	if (dx * dx + dz * dz > reach * reach) return false;
	// Two boxes are apart if there's a line between them along a side of one.
	for (const one of [a, b])
		for (const turn of [0, Math.PI / 2]) {
			const [ux, uz] = [Math.sin(one.heading + turn), Math.cos(one.heading + turn)];
			const half = ({ heading, long, wide }: Box) =>
				long * Math.abs(Math.sin(heading) * ux + Math.cos(heading) * uz) +
				wide * Math.abs(Math.cos(heading) * ux - Math.sin(heading) * uz);
			if (Math.abs(dx * ux + dz * uz) > half(a) + half(b)) return false;
		}
	return true;
}

/** A hit, as the car feels it. Everything that reacts to one, such as airbags, needs only this. */
export interface Hit {
	/** `roll` is the ground, once the car lies on its side or its roof. */
	what: string;
	/** Seconds since the start of the run. */
	time: number;
	/** How fast the car and the other came together, in m/s. */
	speed: number;
	/** How much speed it takes from the car, in m/s. This is what people in it feel. */
	change: number;
	/** Where it comes from, seen from the driver's seat, in radians to the left: 0 is right ahead, π behind. */
	from: number;
	side: 'front' | 'left' | 'right' | 'rear';
	/** 0 to 1. Real airbags open in front from a change of some 5 to 7 m/s on, which is 0.3 to 0.4 here. */
	hard: number;
	/** Where it touches, in meters ahead of the rear axle. */
	along?: number;
}
/** How something that was hit moves over the map: m/s, and radians per second to the left. */
export interface Shove {
	x: number;
	z: number;
	turns: number;
}
export interface Contact {
	/** From the first to the second. */
	nx: number;
	nz: number;
	deep: number;
	x: number;
	z: number;
}
const corners = ({ x, z, heading, long, wide }: Box) => {
	const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
	return [
		[1, 1],
		[1, -1],
		[-1, 1],
		[-1, -1]
	].map(([a, b]): [number, number] => [
		x + sin * long * a + cos * wide * b,
		z + cos * long * a - sin * wide * b
	]);
};
const inside = ([x, z]: [number, number], box: Box) => {
	const [dx, dz] = [x - box.x, z - box.z];
	const [sin, cos] = [Math.sin(box.heading), Math.cos(box.heading)];
	return (
		Math.abs(dx * sin + dz * cos) <= box.long + 0.01 &&
		Math.abs(dx * cos - dz * sin) <= box.wide + 0.01
	);
};
/** Where and which way two boxes touch: along the side where they overlap least. */
export function meet(a: Box, b: Box): Contact | undefined {
	const [dx, dz] = [b.x - a.x, b.z - a.z];
	let best: Contact | undefined;
	for (const one of [a, b])
		for (const turn of [0, Math.PI / 2]) {
			const [ux, uz] = [Math.sin(one.heading + turn), Math.cos(one.heading + turn)];
			const half = ({ heading, long, wide }: Box) =>
				long * Math.abs(Math.sin(heading) * ux + Math.cos(heading) * uz) +
				wide * Math.abs(Math.cos(heading) * ux - Math.sin(heading) * uz);
			const off = dx * ux + dz * uz;
			const deep = half(a) + half(b) - Math.abs(off);
			if (deep < 0) return;
			const way = off < 0 ? -1 : 1;
			if (!best || deep < best.deep) best = { nx: ux * way, nz: uz * way, deep, x: 0, z: 0 };
		}
	const shared = [
		...corners(a).filter((one) => inside(one, b)),
		...corners(b).filter((one) => inside(one, a))
	];
	if (!best) return;
	if (!shared.length) shared.push([(a.x + b.x) / 2, (a.z + b.z) / 2]);
	best.x = shared.reduce((sum, [x]) => sum + x, 0) / shared.length;
	best.z = shared.reduce((sum, [, z]) => sum + z, 0) / shared.length;
	return best;
}
/** Pushes the car and what it touches apart, over a short moment, as crumpling metal would. Tells how hard that is. */
export function bump(
	car: Driving,
	at: Contact & { y: number },
	mass: number,
	other: Shove | undefined,
	box: Box,
	dt: number,
	what: string,
	time: number
): Hit {
	const place: V = [at.x, at.y, at.z];
	const way: V = [at.nx, 0, at.nz];
	const theirs: V = other
		? [other.x + other.turns * (at.z - box.z), 0, other.z - other.turns * (at.x - box.x)]
		: [0, 0, 0];
	const moves = plus(car.speedAt(place), theirs, -1);
	const closes = dot(moves, way);
	const gives = car.yields(place, way) + 1 / mass;
	// Once they lie in each other, they part slowly.
	const goal = -Math.min(at.deep * 1.2, 0.5);
	const push = Math.max((closes - goal) / gives, 0) * (1 - Math.exp(-dt * TUNE.soft));
	const slides = plus(moves, way, -closes);
	const quick = Math.hypot(slides[0], slides[2]);
	const rubs: V = quick > 0.05 ? [slides[0] / quick, 0, slides[2] / quick] : [0, 0, 0];
	const held = Math.min(0.35 * push, (quick * dt * TUNE.soft) / gives);
	const by = plus(way.map((one) => -one * push) as V, rubs, -held);
	car.hit(place, by);
	if (other && mass < Infinity) {
		other.x -= by[0] / mass;
		other.z -= by[2] / mass;
		const around = (mass * (box.long ** 2 + box.wide ** 2)) / 3;
		other.turns -= ((at.z - box.z) * by[0] - (at.x - box.x) * by[2]) / around;
	}
	const speed = Math.max(closes, 0);
	const change = speed / gives / REAL.mass;
	const from = Math.atan2(
		Math.sin(Math.atan2(at.nx, at.nz) - car.heading),
		Math.cos(Math.atan2(at.nx, at.nz) - car.heading)
	);
	const turn = Math.abs(from);
	return {
		what,
		time,
		speed,
		change,
		from,
		side: turn < 0.8 ? 'front' : turn > 2.35 ? 'rear' : from > 0 ? 'left' : 'right',
		hard: Math.min(change / 17, 1),
		along: (at.x - car.x) * Math.sin(car.heading) + (at.z - car.z) * Math.cos(car.heading)
	};
}
