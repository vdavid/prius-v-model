/** What stands around the car, as a camera needs to know it: what it may not be inside of, and what would be between it and the car. */
import type { Game, Kind } from './game';
import { TILE, type Tree } from './land';
import { TUBE } from './route';
import { plus, type V } from './space';

/** How high they are, in meters. */
const HIGH: Partial<Record<Kind, number>> = {
	lorry: 3.9,
	truck: 3.7,
	tractor: 2.8,
	digger: 3.2,
	elk: 2.2,
	board: 1.1
};
const LOW: Record<string, number> = { bales: 1.4, shelter: 2.6 };
/** Each tree's twigs, by kind and form: how far they reach, from which height, and up to which, at its usual size (`SHAPES` in view/trees.ts). */
const TWIGS: Partial<Record<Tree['kind'], [out: number, from: number, to: number][]>> = {
	spruce: [
		[2.5, 1.2, 19],
		[2.25, 0.4, 12],
		[3.5, 0.8, 16],
		[1.35, 0.1, 4.6],
		[0.62, 0, 1.7]
	],
	pine: [
		[2.9, 10.8, 18],
		[3.5, 7.4, 15],
		[2.1, 4.2, 10.5],
		[1.15, 0.5, 3.6]
	],
	birch: [
		[3, 3.5, 15],
		[3, 3.5, 12],
		[2, 4.2, 11],
		[0.8, 0.6, 4]
	],
	juniper: [[0.8, 0, 2]],
	shrub: [[0.9, 0, 1.6]]
};
/** A camera needs that much air around it. */
const AIR = 0.35;

interface Post {
	x: number;
	z: number;
	/** At its foot, and how it gets thinner to its top. */
	r: number;
	from: number;
	to: number;
	/** Twigs: they only hide a part of what's behind. */
	soft: boolean;
}
interface Block {
	x: number;
	z: number;
	sin: number;
	cos: number;
	long: number;
	wide: number;
	top: number;
}

export class Around {
	readonly #game: Game;
	readonly #posts: Post[] = [];
	readonly #blocks: Block[] = [];

	/** All within so many meters of the car. */
	constructor(game: Game, reach = 18) {
		this.#game = game;
		const { car } = game;
		const near = (x: number, z: number, more = 0) =>
			Math.hypot(x - car.x, z - car.z) < reach + more;
		const block = (
			{ x, z, heading, long, wide }: Omit<Block, 'sin' | 'cos' | 'top'> & { heading: number },
			high: number
		) => {
			if (!near(x, z, long)) return;
			const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
			this.#blocks.push({ x, z, sin, cos, long, wide, top: game.height(x, z) + high });
		};
		for (const { box, kind } of game.things) block(box, HIGH[kind] ?? 1.6);
		for (const wall of game.route?.walls ?? [])
			if (wall.low === game.below) block(wall, wall.low ? 6 : 1.3);
		const [i, j] = [Math.floor(car.x / TILE), Math.floor(car.z / TILE)];
		for (let u = i - 1; u <= i + 1; u++)
			for (let v = j - 1; v <= j + 1; v++) {
				const { trees, yards } = game.here.plot(u, v);
				for (const { x, z, turn, half, kind } of yards)
					block({ x, z, heading: turn, long: half[0], wide: half[1] }, LOW[kind] ?? 7);
				for (const { kind, form, x, y, z, stout, size, wide } of trees) {
					if (!near(x, z)) continue;
					const post = (r: number, from: number, to: number, soft: boolean) =>
						this.#posts.push({ x, z, r, from: y + from * size, to: y + to * size, soft });
					if (stout) post(stout, 0, kind === 'rock' || kind === 'stump' ? 1.2 : 12, false);
					const twigs = TWIGS[kind]?.[form];
					if (twigs) post(twigs[0] * size * wide, twigs[1], twigs[2], true);
				}
			}
	}
	ground(x: number, z: number) {
		return this.#game.height(x, z);
	}
	/** What's at that place: something solid, or twigs. */
	at([x, y, z]: V, air = AIR): 'solid' | 'twigs' | undefined {
		const { below, road, s } = this.#game;
		if (below) {
			const { d } = road.find(x, z, s);
			if (Math.abs(d) > TUBE.half - 0.8 || y > this.ground(x, z) + 4.4) return 'solid';
		}
		for (const one of this.#blocks) {
			if (y > one.top + air) continue;
			const [dx, dz] = [x - one.x, z - one.z];
			if (
				Math.abs(dx * one.sin + dz * one.cos) < one.long + air &&
				Math.abs(dx * one.cos - dz * one.sin) < one.wide + air
			)
				return 'solid';
		}
		let twigs = false;
		for (const { x: px, z: pz, r, from, to, soft } of this.#posts) {
			if (y < from - air || y > to + air) continue;
			const wide = soft ? (r * (to - y)) / (to - from) : r;
			if (Math.hypot(x - px, z - pz) > wide + air) continue;
			if (!soft) return 'solid';
			twigs = true;
		}
		return twigs ? 'twigs' : undefined;
	}
	/** How much is between the two, from 0 for nothing. What's within `skip` meters of `to` belongs to what one looks at. */
	between(from: V, to: V, skip = 1) {
		const way = plus(to, from, -1);
		const far = Math.hypot(...way);
		let sum = 0;
		for (let on = 0; on < far - skip; on += 0.3) {
			const spot = plus(from, way, on / far);
			if (spot[1] < this.ground(spot[0], spot[2]) + 0.12) sum += 1;
			const what = this.at(spot, on ? 0.12 : AIR);
			if (what) sum += what === 'solid' ? 2 : 0.6;
		}
		return sum;
	}
}
