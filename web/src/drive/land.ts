/** What's beside the road: how high the ground is, and what stands on it. Always the same for the same place. */
import { hash, mix, noise, smooth } from './random';
import { HALF, hills, type Road } from './road';

/** The land comes in squares of that many meters. */
export const TILE = 80;
/** From there on out, the land doesn't know about the road any more. */
export const EDGE = 13;

export type TreeKind = 'spruce' | 'pine' | 'birch';
export interface Tree {
	kind: TreeKind;
	x: number;
	y: number;
	z: number;
	size: number;
	turn: number;
}
export interface Yard {
	kind: 'house' | 'barn' | 'bales';
	x: number;
	y: number;
	z: number;
	turn: number;
	/** Half its length and width, for hits. */
	half: [number, number];
}
export interface Plot {
	trees: Tree[];
	yards: Yard[];
}

/** The road's cross-section beyond its edge: what the plow left, then the ditch. */
function verge(d: number) {
	const out = Math.abs(d) - HALF;
	if (out <= 0) return 0;
	const bank = 0.2 * smooth(0, 0.5, out) * (1 - smooth(1, 2.4, out));
	const ditch = -0.45 * smooth(0.9, 2.8, out) * (1 - smooth(4.4, EDGE - HALF, out));
	return bank + ditch;
}
/** Each stretch of that length may have one lay-by. */
export const POCKETS = 1500;
export interface Pocket {
	s: number;
	side: 1 | -1;
	holds: 'police' | 'car' | 'nothing';
}
/** Where one can stop beside the road: a plowed strip, on straight parts only. */
export function pocketAt(road: Road, k: number): Pocket | undefined {
	if (k < 0) return;
	const known = road.pockets.get(k);
	if (known !== undefined) return known ?? undefined;
	const of = (n: number) => hash(k, road.seed, n);
	const s = (k + 0.35 + 0.5 * of(70)) * POCKETS;
	let straight = true;
	for (let on = -60; on <= 60; on += 10)
		if (Math.abs(road.at(s + on).curve) > 1 / 500) straight = false;
	const what = of(71);
	const holds = what < 0.5 ? 'police' : what < 0.75 ? 'car' : 'nothing';
	const made: Pocket | undefined = straight
		? { s, side: of(72) < 0.72 ? -1 : 1, holds }
		: undefined;
	road.pockets.set(k, made ?? null);
	return made;
}
/** 1 in a lay-by, 0 outside of it. */
export function pocket(road: Road, s: number, d: number) {
	if (Math.abs(d) > HALF + 5.5 || s < 0) return 0;
	const one = pocketAt(road, Math.floor(s / POCKETS));
	if (!one || d * one.side < 0) return 0;
	const long = smooth(26, 14, Math.abs(s - one.s));
	return long * smooth(HALF + 5.2, HALF + 3.6, Math.abs(d));
}
export function height(road: Road, x: number, z: number, at = road.find(x, z)) {
	const flat = pocket(road, at.s, at.d);
	if (flat) return mix(land(road, x, z, at), road.at(at.s).y - 0.01, flat);
	return land(road, x, z, at);
}
function land(road: Road, x: number, z: number, at: { s: number; d: number }) {
	const free = smooth(HALF, EDGE, Math.abs(at.d));
	if (free === 1) return hills(x, z);
	return mix(road.at(at.s).y, hills(x, z), free) + verge(at.d);
}
/** 0 is open field, 1 is deep forest. */
export const forest = (x: number, z: number) =>
	smooth(0.4, 0.58, 0.65 * noise(x, z, 210, 5) + 0.35 * noise(x, z, 70, 6));

const CELL = 4;
export function plot(road: Road, i: number, j: number): Plot {
	const trees: Tree[] = [];
	const yards: Yard[] = [];
	const [left, back] = [i * TILE, j * TILE];
	if (hash(i, j, 20) < 0.5) {
		const [x, z] = [left + mix(15, 65, hash(i, j, 21)), back + mix(15, 65, hash(i, j, 22))];
		const { s, d } = road.find(x, z);
		const far = Math.abs(d);
		if (s > 60 && far > 20 && far < 62 && forest(x, z) < 0.35) {
			const kind = hash(i, j, 23) < 0.5 ? 'house' : hash(i, j, 23) < 0.72 ? 'barn' : 'bales';
			const turn = road.at(s).heading + (hash(i, j, 24) < 0.5 ? 0 : Math.PI / 2);
			const half: Yard['half'] = kind === 'house' ? [5.6, 3.8] : kind === 'barn' ? [9, 5] : [4, 2];
			yards.push({ kind, x, y: hills(x, z), z, turn, half });
		}
	}
	for (let u = 0; u < TILE / CELL; u++)
		for (let v = 0; v < TILE / CELL; v++) {
			const [a, b] = [left / CELL + u, back / CELL + v];
			const x = left + (u + hash(a, b, 30)) * CELL;
			const z = back + (v + hash(a, b, 31)) * CELL;
			const cover = forest(x, z);
			// A few stand alone in the fields.
			if (hash(a, b, 32) > (cover < 0.1 ? 0.012 : cover * 0.72)) continue;
			const at = road.find(x, z);
			const far = Math.abs(at.d);
			if (far < 8.5 || far > 95 || (far > 45 && hash(a, b, 33) < 0.5)) continue;
			if (yards.some((yard) => Math.hypot(yard.x - x, yard.z - z) < yard.half[0] + 5)) continue;
			const type = noise(x, z, 60, 7) + 0.35 * hash(a, b, 34);
			const kind = type > 0.95 ? 'birch' : type > 0.68 ? 'pine' : 'spruce';
			// Young ones stand at the edge.
			const size = mix(0.55, 1.15, hash(a, b, 35)) * (far < 11 ? 0.62 : 1);
			trees.push({
				kind,
				x,
				y: height(road, x, z, at) - 0.1,
				z,
				size,
				turn: hash(a, b, 36) * 6.28
			});
		}
	return { trees, yards };
}
