/** The wipers, for the lab and the drive: how they go around, and where their blades are on the glass. */
import { Matrix4, Vector3 } from 'three';
import type { Swipe } from './spray';
import type { Blade } from './washers';

export type Side = 'front' | 'rear';
/**
 * Seconds for one sweep there and back. The slow front one, 45 a minute, and the rear one are by eye. The fast one is a guess: rules for cars in
 * Europe want two speeds that are at least 15 sweeps a minute apart.
 */
export const ROUND = { slow: 60 / 45, fast: 60 / 65, rear: 1.7 };
/** So many sweeps come after the water. The manuals say "a couple of times". */
export const AFTER = 3;
/** They start that many seconds after the water. */
export const LATE = 0.5;
/** A tap on a washer's button lets it spray that long, in seconds, also when the hose has to fill first. */
export const TAP = 1.6;
/** It stops by itself then: the owner's manual says not to run the pump for long without water. */
export const MOST = 20;
/** How far the rear arm swings, in degrees. */
const SWINGS = 140;

/** The joint that moves a wiper, and by how much, at a place of its round from 0 to 1. */
export function turnOf(side: Side, at: number): Record<string, number> {
	const round = at % 1;
	if (!round) return {};
	return side === 'front'
		? { 'wiper-crank-turn': round * 360 }
		: { 'rear-wiper-turn': (SWINGS / 2) * (1 - Math.cos(2 * Math.PI * round)) };
}

/** Whoever knows how a node of the car stands. */
export interface Stands {
	matrixOf(name: string, to: Matrix4): boolean;
}
interface Half {
	nodes: string[];
	ends: [Vector3, Vector3];
	rest?: Matrix4;
	last?: Swipe['now'];
}
/** Where the car's blades are now, on the glass. */
export class Blades {
	readonly #halves: Half[];
	constructor(blades: Blade[]) {
		this.#halves = blades.flatMap(({ halves }) =>
			halves.map(({ node, ends }) => ({
				nodes: [node, `look-${node}`],
				ends: ends.map((p) => new Vector3(...p).multiplyScalar(0.001)) as [Vector3, Vector3]
			}))
		);
	}
	get count() {
		return this.#halves.length;
	}
	/** `rests`: they lie where the model has them, so that's what they're compared with later. `at` gets each half's ends, in meters. */
	swipes(
		car: Stands | undefined,
		rests: boolean,
		at?: (half: number, a: Vector3, b: Vector3) => void
	): Swipe[] {
		const now = new Matrix4();
		return this.#halves.flatMap((half, k) => {
			if (!half.nodes.some((node) => car?.matrixOf(node, now))) return [];
			if (rests) half.rest = now.clone().invert();
			if (!half.rest) return [];
			const turn = now.multiply(half.rest);
			const [a, b] = half.ends.map((p) => p.clone().applyMatrix4(turn));
			at?.(k, a, b);
			const line: Swipe['now'] = [a.x * 1000, a.z * 1000, b.x * 1000, b.z * 1000];
			const before = half.last ?? line;
			half.last = line;
			return [{ before, now: line }];
		});
	}
}
