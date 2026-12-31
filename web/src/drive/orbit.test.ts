/** The look around the car: when one may, where the camera may be, and what it shows of a wreck by itself. */
import { expect, test } from 'vitest';
import { Around } from './around';
import { Game } from './game';
import type { Hit } from './hits';
import {
	between,
	eyeOf,
	inCar,
	keepOff,
	LIMITS,
	moved,
	plan,
	poseOf,
	slow,
	Tour,
	turned,
	zoomed,
	type Pose,
	type Room,
	type Wreck
} from './orbit';
import { axes, plus, turned as spun, type Turn, type V } from './space';

const DEG = Math.PI / 180;
const pose = (more: Partial<Pose> = {}): Pose => ({
	around: 0.4,
	up: 0.3,
	far: 6,
	at: [0, 0, 0],
	view: 50,
	...more
});
/** A flat place, with a car on it that's turned like that, and with something solid where `solid` says. */
function room(
	turn: Turn = [0, 0, 0, 1],
	solid: (place: V) => boolean = () => false,
	high = 0
): Room {
	const origin: V = [0, high, 0];
	const at = (place: V) => (solid(place) ? ('solid' as const) : undefined);
	return {
		origin,
		turn,
		middle: plus(origin, axes(turn)[1], 0.75),
		ground: () => 0,
		at,
		between(from, to, skip = 1.6) {
			const way = plus(to, from, -1);
			const far = Math.hypot(...way);
			let sum = 0;
			for (let on = 0; on < far - skip; on += 0.2) sum += at(plus(from, way, on / far)) ? 2 : 0;
			return sum;
		}
	};
}
const hit = (from: number): Hit => ({
	what: 'tree',
	time: 1,
	speed: 12,
	change: 12,
	from,
	side: 'front',
	hard: 0.8
});

test('one may look around up to 5 km/h, and it doesn’t flicker around that', () => {
	expect(slow(false, 5)).toBe(true);
	expect(slow(false, 5.5)).toBe(false);
	expect(slow(true, 5.5)).toBe(true);
	expect(slow(true, 7)).toBe(false);
	let [on, changes] = [true, 0];
	for (let k = 0; k < 200; k++) {
		const next = slow(on, 5 + 0.6 * Math.sin(k));
		if (next !== on) changes++;
		on = next;
	}
	expect(changes).toBe(0);
});

test('a camera becomes a pose and comes back', () => {
	const eye: V = [3, 2, -5];
	const back = eyeOf(poseOf(eye, [0.2, 0.1, 0], 50));
	back.forEach((one, k) => expect(one).toBeCloseTo(eye[k], 9));
});

test('drags, zooms, and moves stay within their limits', () => {
	let now = pose();
	for (let k = 0; k < 100; k++) now = zoomed(moved(turned(now, 0.3, 0.3), 1, 1), 1.2, 1, 1);
	expect(now.up).toBeLessThanOrEqual(LIMITS.high);
	expect(now.far).toBe(LIMITS.far);
	expect(Math.hypot(now.at[0], now.at[2])).toBeLessThanOrEqual(LIMITS.aside + 1e-9);
	expect(now.at[1]).toBeLessThanOrEqual(LIMITS.over);
	for (let k = 0; k < 100; k++) now = zoomed(turned(now, 0, -0.3), 0.8);
	expect(now.up).toBe(LIMITS.low);
	expect(now.far).toBe(LIMITS.near);
});

test('from the front back to behind, it goes around the car and not through it', () => {
	const [front, behind] = [pose({ around: 0.1 }), pose({ around: 3.1 })];
	for (let t = 0; t <= 1; t += 0.05)
		expect(Math.hypot(...eyeOf(between(front, behind, t)))).toBeGreaterThan(5.9);
});

test('the camera never gets below the ground or into the car, however the car lies', () => {
	const lying: [Turn, number][] = [
		[[0, 0, 0, 1], 0],
		[spun([0, 0, 0, 1], [0, 0, Math.PI / 2]), 0.9],
		[[0, 0, 1, 0], 1.6]
	];
	for (const [turn, high] of lying) {
		const place = room(turn, undefined, high);
		const [left, up, ahead] = axes(turn);
		for (let around = 0; around < 6.3; around += 0.3)
			for (const low of [-20, 0, 15, 60, 85])
				for (const far of [0.5, 2, 6]) {
					const { eye } = keepOff(pose({ around, up: low * DEG, far }), place);
					expect(eye[1]).toBeGreaterThan(0.2);
					const off = plus(eye, place.origin, -1);
					const own = [left, up, ahead].map((one) =>
						one.reduce((sum, v, k) => sum + v * off[k], 0)
					) as V;
					expect(inCar(own), `${own}`).toBe(false);
				}
	}
});

test('one gets close enough to a door’s window to look at an airbag', () => {
	const at: V = [0.3, 0.45, 0.2];
	const { eye } = keepOff(pose({ around: Math.PI / 2, up: 0.1, far: 0.5, at }), room());
	expect(eye[0]).toBeLessThan(1.1);
});

test('something in the way brings it closer', () => {
	const place = room(undefined, ([, , z]) => z > 4);
	const { eye, far } = keepOff(pose({ around: 0, up: 0.2 }), place);
	expect(eye[2]).toBeLessThanOrEqual(4);
	expect(far).toBeGreaterThan(3);
});

test('after a crash, nothing stands between the camera and the car', () => {
	// A wall right ahead of the car, and one along its left.
	const wall = ([x, y, z]: V) => y < 5 && ((z > 2.4 && z < 8) || (x > 2 && x < 3 && z > -2));
	const place = room(undefined, wall);
	const wreck: Wreck = { room: place, heading: 0, hit: hit(0), bags: 'front', aspect: 1.6 };
	const shots = plan(wreck);
	expect(shots.map(({ name }) => name)).toEqual(['side', 'bags', 'around']);
	const tour = new Tour(wreck, pose({ around: Math.PI }), false);
	const seen = new Set<string>();
	for (let t = 0; t < 90; t += 0.1) {
		const now = tour.step(0.1);
		seen.add(tour.name);
		// On its way from one to the next, it may pass something.
		if (t % 14 > 3 || t > 20)
			expect(
				place.between(plus(place.middle, eyeOf(now)), plus(place.middle, now.at)),
				`${tour.name} after ${t.toFixed(1)} s`
			).toBeLessThan(0.5);
	}
	expect(seen.size).toBe(3);
});

test('without anything around, it goes all the way around, slowly', () => {
	const wreck: Wreck = { room: room(), heading: 0, hit: hit(1.5), aspect: 1.6 };
	const tour = new Tour(wreck, pose(), false);
	let before = tour.step(0);
	let [most, all] = [0, 0];
	for (let t = 0; t < 70; t += 0.05) {
		const now = tour.step(0.05);
		const turn = Math.abs(now.around - before.around);
		most = Math.max(most, Math.min(turn, Math.abs(turn - 2 * Math.PI)) / 0.05);
		all += now.around - before.around;
		before = now;
	}
	expect(tour.name).toBe('around');
	expect(most).toBeLessThan(2.2);
	expect(Math.abs(all)).toBeGreaterThan(2 * Math.PI);
});

test('with reduced motion, it’s one view that stands still', () => {
	const wreck: Wreck = { room: room(), heading: 0, hit: hit(0), bags: 'left', aspect: 1.6 };
	const tour = new Tour(wreck, pose(), true);
	const first = tour.step(0.1);
	for (let k = 0; k < 100; k++) expect(tour.step(0.5)).toEqual(first);
	expect(tour.name).toBe('bags');
});

test('on its side, the camera looks at the roof’s side first', () => {
	const turn = spun([0, 0, 0, 1], [0, 0, Math.PI / 2 - 0.05]);
	const wreck: Wreck = { room: room(turn, undefined, 0.9), heading: 0, hit: hit(1.5), aspect: 1.6 };
	const [{ pose: first }] = plan(wreck);
	const up = axes(turn)[1];
	expect(Math.sin(first.around) * up[0] + Math.cos(first.around) * up[2]).toBeGreaterThan(0.4);
});

test('it knows the truck that the car hit, and trees beside the road', () => {
	const game = new Game(5);
	const { x, z } = game.car;
	const truck = game.add('truck', game.s + 14, game.d);
	const around = new Around(game, 60);
	const { box } = truck;
	expect(around.at([box.x, game.height(box.x, box.z) + 1, box.z])).toBe('solid');
	expect(around.at([box.x, game.height(box.x, box.z) + 6, box.z])).toBeUndefined();
	expect(around.at([x, game.height(x, z) + 2, z])).toBeUndefined();
	const y = game.height(x, z) + 1;
	expect(around.between([box.x, y, box.z], [x, y, z])).toBeGreaterThan(1);
});
