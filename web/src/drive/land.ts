/** What's beside the road: how high the ground is, and what stands on it. Always the same for the same place. */
import { hash, mix, noise, smooth } from './random';
import { EDGE, HALF, type Road } from './road';

export { EDGE };

/** The land comes in squares of that many meters. */
export const TILE = 80;

/** Each kind has forms, by age and shape, and each form a trunk: half as thick as it's wide, in meters at its usual size. 0 gives way. */
export const FORMS = {
	/** Old and slender, half grown, old and broad, young, and a small one. */
	spruce: [0.19, 0.14, 0.23, 0.05, 0],
	/** Old, old and bent, half grown, and young. */
	pine: [0.2, 0.2, 0.13, 0.04],
	/** Old with hanging twigs, in two trunks, slender, and young. */
	birch: [0.15, 0.17, 0.09, 0.03],
	aspen: [0.15],
	alder: [0.16],
	juniper: [0],
	/** A gray snag, and a dead spruce. */
	dead: [0.15, 0.13],
	stump: [0.2],
	rock: [0.75, 0.55],
	log: [0],
	shrub: [0],
	grass: [0],
	reed: [0]
} as const satisfies Record<string, readonly number[]>;
export type TreeKind = keyof typeof FORMS;
export interface Tree {
	kind: TreeKind;
	form: number;
	x: number;
	y: number;
	z: number;
	size: number;
	/** How wide it is against its height. */
	wide: number;
	turn: number;
	/** Half as thick as its trunk is, in meters. */
	stout: number;
}
/** The first three stand in fields anywhere, and the rest only where a route has them. */
export type YardKind =
	'house' | 'barn' | 'bales' | 'home' | 'garage' | 'villa' | 'shelter' | 'preschool';
export interface Yard {
	kind: YardKind;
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

/** The road's cross-section beyond its edge: what the plow left, then the ditch, whose far side is steep enough to trip a car. */
function verge(out: number) {
	if (out <= 0) return 0;
	const bank = 0.26 * smooth(0, 0.5, out) * (1 - smooth(0.9, 2.2, out));
	const ditch = -0.75 * smooth(0.9, 2.6, out) * (1 - smooth(3.1, 5.2, out));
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
/** `high` is how high the one who asks is: in a tunnel, the ground isn't the road above it. */
export function height(road: Road, x: number, z: number, at = road.find(x, z), high?: number) {
	const flat = pocket(road, at.s, at.d);
	if (flat) return mix(land(road, x, z, at), road.at(at.s).y - 0.01, flat);
	return land(road, x, z, at, high);
}
function land(road: Road, x: number, z: number, at: { s: number; d: number }, high?: number) {
	const { y, out, island } = road.deck(at.s, at.d, x, z, high);
	if (island || out <= 0) return y;
	const skirt = road.skirt(at.s);
	const free = smooth(0, skirt, out);
	if (free === 1) return ground(road, x, z, at);
	return mix(y, ground(road, x, z, at), free) + (skirt > 5 ? verge(out) : 0);
}

/** Each stretch of that length may have a lake or a power line. */
export const SITES = 1300;
export type Site =
	| { kind: 'lake'; s: number; side: 1 | -1; long: number; wide: number; level: number }
	| { kind: 'line'; s: number; slant: number };
export function siteAt(road: Road, k: number): Site | undefined {
	if (k < 0) return;
	const known = road.sites.get(k);
	if (known !== undefined) return known ?? undefined;
	const of = (n: number) => hash(k, road.seed, n);
	let made: Site | undefined;
	if (of(80) < 0.42) {
		// Where the road is straightest, since a lake lies along it.
		let best = { s: 0, bends: 1 / 260 };
		for (let part = 0.2; part <= 0.8; part += 0.05) {
			const s = (k + part) * SITES;
			let bends = 0;
			for (let on = -110; on <= 110; on += 20)
				bends = Math.max(bends, Math.abs(road.at(s + on).curve));
			if (bends < best.bends) best = { s, bends };
		}
		const { s } = best;
		if (s) {
			let level = Infinity;
			for (let on = -100; on <= 100; on += 20) level = Math.min(level, road.at(s + on).y);
			made = {
				kind: 'lake',
				s,
				side: of(81) < 0.5 ? 1 : -1,
				long: mix(70, 105, of(82)),
				wide: mix(30, 40, of(83)),
				level: level - 1.7
			};
		}
	} else if (of(80) < 0.68)
		made = {
			kind: 'line',
			s: (k + mix(0.25, 0.75, of(81))) * SITES,
			slant: mix(-0.45, 0.45, of(82))
		};
	road.sites.set(k, made ?? null);
	return made;
}
/** Where a place is against the lake beside it: below 1 is on the ice. */
export function shore(road: Road, { s, d }: { s: number; d: number }) {
	const site = siteAt(road, Math.floor(s / SITES));
	if (site?.kind !== 'lake') return Infinity;
	const across = (d * site.side - 24 - site.wide) / site.wide;
	const along = (s - site.s) / site.long;
	const far = Math.hypot(across, along);
	// A shore isn't an ellipse.
	return (
		far * (1 + 0.16 * Math.sin(Math.atan2(across, along) * 3 + site.s) * smooth(0.2, 0.8, far))
	);
}
const lakeSide = (road: Road, s: number) => {
	const site = siteAt(road, Math.floor(s / SITES));
	return site?.kind === 'lake' ? site.side : 0;
};
/** 1 under a power line, 0 outside of its lane. */
export function lane(road: Road, { s, d }: { s: number; d: number }) {
	const site = siteAt(road, Math.floor(s / SITES));
	if (site?.kind !== 'line') return 0;
	return smooth(17, 13, Math.abs(s - site.s - site.slant * d));
}
/** The land away from the road: hills, and lakes lying flat in them. */
export function ground(road: Road, x: number, z: number, at = road.find(x, z)) {
	const free = road.land(x, z);
	const site = siteAt(road, Math.floor(at.s / SITES));
	if (site?.kind !== 'lake') return free;
	const far = shore(road, at);
	if (far > 2.3) return free;
	// Between the road and the lake, nothing rises above the road, so that one sees the ice.
	const low = Math.min(free, road.at(at.s).y - 0.5);
	const open = Math.abs(at.d) < 24 + site.wide ? smooth(2.3, 1.5, far) : 0;
	return mix(mix(free, low, open), site.level, smooth(1.45, 1, far));
}
/** 0 is open field, 1 is deep forest. */
export const forest = (x: number, z: number) =>
	smooth(0.4, 0.58, 0.65 * noise(x, z, 210, 5) + 0.35 * noise(x, z, 70, 6));

/** 1 where the forest was cut some years ago. */
export const clearing = (x: number, z: number) => smooth(0.66, 0.72, noise(x, z, 190, 9));

const CELL = 4;
type Pick = [kind: TreeKind, form: number, low?: number, high?: number];
/** What grows there. `at` is where it is by the road. */
function grows(
	road: Road,
	a: number,
	b: number,
	x: number,
	z: number,
	far: number,
	at: { s: number; d: number }
): Pick | undefined {
	const [chance, pick, which] = [hash(a, b, 32), hash(a, b, 34), hash(a, b, 37)];
	const water = shore(road, at);
	if (water < 1.02) return;
	if (water < 1.16) return chance < 0.75 && far < 60 ? ['reed', 0, 0.8, 1.25] : undefined;
	// Only a few stand between the road and the ice.
	if (water < 1.9 && far < 26 && at.d * lakeSide(road, at.s) > 0) {
		if (chance < 0.05) return pick < 0.5 ? ['birch', 2] : ['alder', 0];
		return chance < 0.25 ? ['grass', 0] : chance < 0.3 ? ['rock', 1] : undefined;
	}
	const wood = forest(x, z) * road.thin(x, z);
	if (lane(road, at) > 0.5) {
		if (chance < 0.12) return ['spruce', 4];
		if (chance < 0.22) return ['birch', 3, 0.5, 0.8];
		if (chance < 0.3) return ['juniper', 0];
		return chance < 0.6 ? ['shrub', 0] : undefined;
	}
	if (wood > 0.3 && clearing(x, z) > 0.5) {
		// Stumps, a few pines left for their seeds, and what comes after.
		if (chance < 0.2) return ['stump', 0, 0.8, 1.4];
		if (chance < 0.29) return ['spruce', pick < 0.3 ? 3 : 4, 0.6, 1.2];
		if (chance < 0.36) return ['birch', 3, 0.5, 1.1];
		if (chance < 0.385) return pick < 0.5 ? ['rock', 1] : ['log', 0];
		if (chance < 0.4) return pick < 0.7 ? ['pine', 0, 0.9, 1.1] : ['dead', 0];
		return chance < 0.7 ? ['grass', 0] : undefined;
	}
	const cover = wood < 0.1 ? 0.014 : wood * 0.7;
	if (chance > cover) {
		// Low things in between, only where one can see them.
		if (far > 40) return;
		const low = hash(a, b, 38);
		if (low < 0.025) return ['rock', which < 0.4 ? 0 : 1, 0.4, 1.2];
		if (wood > 0.3)
			return low < 0.34
				? ['shrub', 0]
				: low < 0.36
					? ['log', 0]
					: low < 0.38
						? ['stump', 0]
						: undefined;
		return low < 0.2 ? ['grass', 0] : undefined;
	}
	if (wood < 0.1)
		return pick < 0.35
			? ['birch', which < 0.6 ? 0 : 1]
			: pick < 0.5
				? ['aspen', 0]
				: pick < 0.7
					? ['juniper', 0, 0.8, 1.4]
					: pick < 0.85
						? ['rock', 0]
						: ['spruce', 2];
	// Young ones and those that like light stand at the edge.
	const edge = far < 12 || wood < 0.55;
	if (edge) {
		if (pick < 0.16) return ['birch', which < 0.5 ? 2 : 3];
		if (pick < 0.22) return ['aspen', 0, 0.6, 1];
		if (pick < 0.3) return ['juniper', 0];
		if (pick < 0.52) return ['spruce', which < 0.6 ? 3 : 4];
		if (pick < 0.6) return ['pine', 3];
	}
	// By the water, alder and birch.
	if (water < 1.6) return pick < 0.5 ? ['alder', 0] : ['birch', which < 0.5 ? 1 : 0];
	if (pick > 0.975) return ['dead', which < 0.5 ? 0 : 1];
	const dry = noise(x, z, 300, 42) + 0.3 * (noise(x, z, 50, 7) - 0.5);
	const leaves = noise(x, z, 90, 43);
	if (leaves > 0.76)
		return which < 0.7
			? ['birch', which < 0.25 ? 0 : which < 0.4 ? 1 : 2]
			: which < 0.85
				? ['aspen', 0]
				: ['spruce', 1];
	if (dry + 0.25 * (pick - 0.5) > 0.52)
		return which < 0.45
			? ['pine', 0]
			: which < 0.62
				? ['pine', 1]
				: which < 0.85
					? ['pine', 2]
					: which < 0.93
						? ['pine', 3]
						: ['spruce', 3];
	return which < 0.38
		? ['spruce', 0]
		: which < 0.62
			? ['spruce', 1]
			: which < 0.76
				? ['spruce', 2]
				: which < 0.9
					? ['spruce', 3]
					: which < 0.95
						? ['birch', 2]
						: ['pine', 0];
}
export function plot(road: Road, i: number, j: number): Plot {
	const trees: Tree[] = [];
	const yards: Yard[] = [];
	const [left, back] = [i * TILE, j * TILE];
	for (const one of road.yards)
		if (Math.floor(one.x / TILE) === i && Math.floor(one.z / TILE) === j) yards.push(one);
	if (hash(i, j, 20) < 0.5) {
		const [x, z] = [left + mix(15, 65, hash(i, j, 21)), back + mix(15, 65, hash(i, j, 22))];
		const { s, d } = road.find(x, z);
		const far = Math.abs(d);
		const open =
			shore(road, { s, d }) > 1.7 &&
			!lane(road, { s, d: d * 1.0 }) &&
			!lane(road, { s: s - 14, d }) &&
			!lane(road, { s: s + 14, d }) &&
			road.wild(s) &&
			!road.bare(x, z) &&
			road.deck(s, d, x, z).out > 14;
		if (s > 60 && far > 20 && far < 62 && forest(x, z) < 0.35 && open) {
			const kind = hash(i, j, 23) < 0.5 ? 'house' : hash(i, j, 23) < 0.72 ? 'barn' : 'bales';
			const turn = road.at(s).heading + (hash(i, j, 24) < 0.5 ? 0 : Math.PI / 2);
			const half: Yard['half'] = kind === 'house' ? [5.6, 3.8] : kind === 'barn' ? [9, 5] : [4, 2];
			yards.push({ kind, x, y: road.land(x, z), z, turn, half });
		}
	}
	for (let u = 0; u < TILE / CELL; u++)
		for (let v = 0; v < TILE / CELL; v++) {
			const [a, b] = [left / CELL + u, back / CELL + v];
			const x = left + (u + hash(a, b, 30)) * CELL;
			const z = back + (v + hash(a, b, 31)) * CELL;
			const at = road.find(x, z);
			const deck = road.deck(at.s, at.d, x, z);
			// From the nearest road, which may be a side road far from the route.
			const far = Math.min(Math.abs(at.d), Math.max(deck.out, 0) + HALF);
			if (far > 135 || at.s < road.grows || road.bare(x, z)) continue;
			// Behind a lake, there are woods to look at.
			const deep = far > 95;
			if (deep && shore(road, at) > 4) continue;
			if (yards.some((yard) => Math.hypot(yard.x - x, yard.z - z) < yard.half[0] + 5)) continue;
			const chosen = grows(road, a, b, x, z, far, at);
			if (deck.island) continue;
			const near = deck.out + HALF;
			if (!chosen) continue;
			const [kind, form, low = 0.8, high = 1.15] = chosen;
			const soft = !FORMS[kind][form];
			if (near < (soft ? 6.2 : 8.5) || pocket(road, at.s, at.d) > 0) continue;
			// Room for whoever stops in a lay-by.
			if (!soft && far < 11 && pocket(road, at.s, 6 * Math.sign(at.d)) > 0) continue;
			if (far > 45 && !soft && hash(a, b, 33) < 0.35) continue;
			const size =
				mix(low, high, hash(a, b, 35)) * (near < 11 && !soft && kind !== 'rock' ? 0.8 : 1);
			trees.push({
				kind,
				form,
				x,
				y: height(road, x, z, at) - 0.06,
				z,
				size,
				wide: mix(0.86, 1.16, hash(a, b, 39)),
				turn: hash(a, b, 36) * 6.28,
				stout: FORMS[kind][form] * size
			});
		}
	return { trees, yards };
}
