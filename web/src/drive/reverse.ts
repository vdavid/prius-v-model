/**
 * What the reversing camera sees, and where on its picture the guide lines go: the lens, without any picture. All places are in the car's own meters:
 * its left is +x, y is up, and the ground is y = 0.
 *
 * **What's from where**: this car has the camera (docs/this-car.md, 86790-47060), and its place is the model's (`rear_camera` in
 * assemblies/sensors/build.py, by the drawing, ± 4 cm). The lines are Toyota's fixed ones, by the owner's manual of a Sienna: the car's path, a bit
 * wider than the car, its middle, and 0.5 m (red) and 1 m (blue) from the bumper's edge. **Guessed**: how wide the lens sees, how far down it looks
 * (the model has 33 degrees), how much wider that path is, how far back it's drawn, and how thick.
 */
import { REAL } from './real';
import { cross, dot, plus, unit, type V } from './space';

const DEG = Math.PI / 180;
/** Meters behind the car's middle, where its bumper ends. */
export const BUMPER = REAL.wheelbase / 2 + REAL.rearOverhang;
export const EYE: V = [0.098, 0.958, -2.178];
/** How far down it looks, and how far it sees to each side and up and down from there, in degrees. */
export const LENS = { down: 31, side: 64, high: 36 };
/** The screen's width through its height: labels/screen-radio.svg. */
export const SHAPE = 142 / 67;

/** Where it looks, and what's right and up for it. */
export const AHEAD: V = [0, -Math.sin(LENS.down * DEG), -Math.cos(LENS.down * DEG)];
export const RIGHT: V = unit(cross(AHEAD, [0, 1, 0]));
export const UP: V = cross(RIGHT, AHEAD);

/**
 * The lens bends lines like a real one: a place's way from the middle of the picture is its angle, and not that angle's tangent. Mirrored left to right,
 * as in a mirror: what's behind on the left is on the left. Both from −1 to 1, to the right and up. Nothing for what's behind it.
 */
export function seenAt(place: V): [x: number, y: number] | undefined {
	const way = plus(place, EYE, -1);
	const deep = dot(way, AHEAD);
	const [u, v] = [dot(way, RIGHT), dot(way, UP)];
	const angle = Math.atan2(Math.hypot(u, v), deep);
	if (angle > 85 * DEG) return;
	const by = angle / (Math.hypot(u, v) || 1) / DEG;
	return [(-u * by) / LENS.side, (v * by) / LENS.high];
}
/** How far to each side and up a flat picture has to reach, as tangents, so that the bent one can be taken out of it. */
export const REACH = (() => {
	const angle = Math.hypot(LENS.side, LENS.high);
	const far = Math.tan(angle * DEG) / angle;
	return { side: far * LENS.side, high: far * LENS.high };
})();

export interface Line {
	kind: 'path' | 'middle' | 'near' | 'far';
	/** On the ground. */
	points: V[];
}
/** How much wider than the car its path is drawn, on each side, and how far it goes, in meters from the bumper. */
const PATH = { wider: 0.1, from: 0.25, to: 3 };
/** Toyota's fixed lines. */
export function lines(): Line[] {
	const half = REAL.width / 2 + PATH.wider;
	const between = (a: V, b: V): V[] =>
		Array.from({ length: 25 }, (_, k) => plus(a, plus(b, a, -1), k / 24));
	const at = (x: number, back: number): V => [x, 0, -BUMPER - back];
	const along = (x: number, from: number, to: number) => between(at(x, from), at(x, to));
	return [
		{ kind: 'path', points: along(half, PATH.from, PATH.to) },
		{ kind: 'path', points: along(-half, PATH.from, PATH.to) },
		// Only a bit of the middle, at each distance.
		{ kind: 'middle', points: along(0, 0.42, 0.58) },
		{ kind: 'middle', points: along(0, 0.9, 1.1) },
		{ kind: 'near', points: between(at(half, 0.5), at(-half, 0.5)) },
		{ kind: 'far', points: between(at(half, 1), at(-half, 1)) }
	];
}
