/** The same road from the same seed, for tests. */
export function random(seed: number) {
	let a = seed >>> 0;
	return () => {
		a = (a + 0x6d2b79f5) | 0;
		let t = Math.imul(a ^ (a >>> 15), 1 | a);
		t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
}
/** A number from 0 to 1 for a place, always the same one. */
export function hash(x: number, z: number, seed = 0) {
	let h = Math.imul(x | 0, 374761393) + Math.imul(z | 0, 668265263) + Math.imul(seed | 0, 974711);
	h = Math.imul(h ^ (h >>> 13), 1274126177);
	return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
/** Soft hills between 0 and 1, `wide` meters each. */
export function noise(x: number, z: number, wide: number, seed = 0) {
	const [u, v] = [x / wide, z / wide];
	const [i, j] = [Math.floor(u), Math.floor(v)];
	const [s, t] = [smooth(0, 1, u - i), smooth(0, 1, v - j)];
	return mix(
		mix(hash(i, j, seed), hash(i + 1, j, seed), s),
		mix(hash(i, j + 1, seed), hash(i + 1, j + 1, seed), s),
		t
	);
}
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp = (value: number, low: number, high: number) =>
	Math.min(Math.max(value, low), high);
export function smooth(from: number, to: number, value: number) {
	const t = clamp((value - from) / (to - from), 0, 1);
	return t * t * (3 - 2 * t);
}
/** Goes toward a goal, at most by `most`. */
export const toward = (now: number, goal: number, most: number) =>
	now + clamp(goal - now, -most, most);
