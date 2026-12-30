/**
 * Soft bodies, as animals have them: rounded limbs that melt into each other, turned into one smooth skin. Each limb hangs on a bone, so the skin
 * bends with it.
 */
import { BufferAttribute, BufferGeometry, type Color } from 'three';

type Point = readonly [x: number, y: number, z: number];
/** From a to b, with a radius at each end. */
export interface Limb {
	bone: number;
	a: Point;
	b: Point;
	from: number;
	to: number;
	/** How wide it is against its height: below 1 is slim. */
	slim?: number;
	/** How softly it melts into the rest, in meters. */
	soft?: number;
}

/** How far a point is from a limb: negative inside. */
function away({ a, b, from, to, slim = 1 }: Limb, x: number, y: number, z: number) {
	// Slim ones are measured in a stretched room.
	const middle = (a[0] + b[0]) / 2;
	const px = (x - middle) / slim - (a[0] - middle);
	const [py, pz] = [y - a[1], z - a[2]];
	const [bx, by, bz] = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
	const long = bx * bx + by * by + bz * bz;
	const t = long ? Math.min(Math.max((px * bx + py * by + pz * bz) / long, 0), 1) : 0;
	const [dx, dy, dz] = [px - bx * t, py - by * t, pz - bz * t];
	return (Math.sqrt(dx * dx + dy * dy + dz * dz) - from - (to - from) * t) * Math.min(slim, 1);
}
function field(limbs: Limb[], x: number, y: number, z: number) {
	let all = 9;
	for (const limb of limbs) {
		const one = away(limb, x, y, z);
		const soft = limb.soft ?? 0.06;
		const near = Math.max(soft - Math.abs(all - one), 0) / soft;
		all = Math.min(all, one) - (near * near * soft) / 4;
	}
	return all;
}

export interface Skin {
	at: number[];
	normal: number[];
	index: number[];
}
/** The surface, from small cubes of that size. */
export function skin(limbs: Limb[], size: number): Skin {
	const low = [9, 9, 9];
	const high = [-9, -9, -9];
	for (const { a, b, from, to } of limbs)
		for (const [end, r] of [
			[a, from],
			[b, to]
		] as const)
			for (let k = 0; k < 3; k++) {
				low[k] = Math.min(low[k], end[k] - r - 3 * size);
				high[k] = Math.max(high[k], end[k] + r + 3 * size);
			}
	const [nx, ny, nz] = low.map((from, k) => Math.ceil((high[k] - from) / size) + 1);
	const values = new Float32Array(nx * ny * nz).fill(1);
	const id = (i: number, j: number, k: number) => (k * ny + j) * nx + i;
	const place = (i: number, j: number, k: number) =>
		[low[0] + i * size, low[1] + j * size, low[2] + k * size] as const;
	// Most of the room is far from the surface, so whole blocks go at once.
	const BLOCK = 6;
	const near = new Map<number, Limb[]>();
	const reach = BLOCK * size * 0.87 + 0.05;
	for (let k = 0; k < nz; k += BLOCK)
		for (let j = 0; j < ny; j += BLOCK)
			for (let i = 0; i < nx; i += BLOCK) {
				const half = BLOCK / 2;
				const heart = place(i + half, j + half, k + half);
				const middle = field(limbs, ...heart);
				const far = Math.abs(middle) > reach;
				// Only limbs near enough to matter anywhere in the block.
				const here = far
					? []
					: limbs.filter((one) => away(one, ...heart) < middle + 2 * reach + (one.soft ?? 0.06));
				near.set(id(i / BLOCK, j / BLOCK, k / BLOCK), here);
				for (let c = k; c < Math.min(k + BLOCK, nz); c++)
					for (let b = j; b < Math.min(j + BLOCK, ny); b++)
						for (let a = i; a < Math.min(i + BLOCK, nx); a++)
							values[id(a, b, c)] = far ? middle : field(here, ...place(a, b, c));
			}
	const made: Skin = { at: [], normal: [], index: [] };
	const spots = new Int32Array(values.length).fill(-1);
	const corners = [0, 1, 2, 3, 4, 5, 6, 7].map((n) => [n & 1, (n >> 1) & 1, n >> 2]);
	const edges = corners.flatMap((from, n) =>
		[1, 2, 4].filter((bit) => !(n & bit)).map((bit) => [from, corners[n | bit]])
	);
	for (let k = 0; k < nz - 1; k++)
		for (let j = 0; j < ny - 1; j++)
			for (let i = 0; i < nx - 1; i++) {
				let [x, y, z, count] = [0, 0, 0, 0];
				for (const [p, q] of edges) {
					const a = values[id(i + p[0], j + p[1], k + p[2])];
					const b = values[id(i + q[0], j + q[1], k + q[2])];
					if (a < 0 === b < 0) continue;
					const t = a / (a - b);
					x += p[0] + (q[0] - p[0]) * t;
					y += p[1] + (q[1] - p[1]) * t;
					z += p[2] + (q[2] - p[2]) * t;
					count++;
				}
				if (!count) continue;
				spots[id(i, j, k)] = made.at.length / 3;
				let [px, py, pz] = place(i + x / count, j + y / count, k + z / count);
				const e = size * 0.4;
				const block = id(Math.floor(i / BLOCK), Math.floor(j / BLOCK), Math.floor(k / BLOCK));
				const here = near.get(block)?.length ? near.get(block)! : limbs;
				const away = field(here, px, py, pz);
				const [gx, gy, gz] = [
					field(here, px + e, py, pz) - field(here, px - e, py, pz),
					field(here, px, py + e, pz) - field(here, px, py - e, pz),
					field(here, px, py, pz + e) - field(here, px, py, pz - e)
				];
				const long = Math.hypot(gx, gy, gz) || 1;
				[px, py, pz] = [px - (gx / long) * away, py - (gy / long) * away, pz - (gz / long) * away];
				made.at.push(px, py, pz);
				made.normal.push(gx / long, gy / long, gz / long);
			}
	const quad = (a: number, b: number, c: number, d: number, out: boolean) =>
		out ? made.index.push(a, b, c, a, c, d) : made.index.push(a, c, b, a, d, c);
	for (let k = 1; k < nz - 1; k++)
		for (let j = 1; j < ny - 1; j++)
			for (let i = 1; i < nx - 1; i++) {
				const inside = values[id(i, j, k)] < 0;
				const at = (a: number, b: number, c: number) => spots[id(i - a, j - b, k - c)];
				if (inside !== values[id(i + 1, j, k)] < 0)
					quad(at(0, 1, 1), at(0, 0, 1), at(0, 0, 0), at(0, 1, 0), inside);
				if (inside !== values[id(i, j + 1, k)] < 0)
					quad(at(1, 0, 1), at(1, 0, 0), at(0, 0, 0), at(0, 0, 1), inside);
				if (inside !== values[id(i, j, k + 1)] < 0)
					quad(at(1, 1, 0), at(0, 1, 0), at(0, 0, 0), at(1, 0, 0), inside);
			}
	return made;
}

/** Which bones pull at a point, and how much. */
function holds(limbs: Limb[], bones: number, x: number, y: number, z: number) {
	const far = new Array<number>(bones).fill(9);
	for (const limb of limbs) far[limb.bone] = Math.min(far[limb.bone], away(limb, x, y, z));
	const near = Math.min(...far);
	const all = far
		.map((one, bone) => ({ bone, pull: Math.max(0, 1 - (one - near) / 0.11) ** 2 }))
		.sort((a, b) => b.pull - a.pull)
		.slice(0, 4);
	const sum = all.reduce((so, { pull }) => so + pull, 0);
	return { bones: all.map(({ bone }) => bone), pulls: all.map(({ pull }) => pull / sum) };
}

/** Collects skins and loose triangles into one shape with bones and colors. */
export class Flesh {
	readonly #at: number[] = [];
	readonly #normal: number[] = [];
	readonly #color: number[] = [];
	readonly #bone: number[] = [];
	readonly #pull: number[] = [];
	readonly #index: number[] = [];

	corner(
		at: ArrayLike<number>,
		normal: ArrayLike<number>,
		color: Color,
		bones: number[],
		pulls: number[]
	) {
		this.#at.push(at[0], at[1], at[2]);
		this.#normal.push(normal[0], normal[1], normal[2]);
		this.#color.push(color.r, color.g, color.b);
		for (let k = 0; k < 4; k++) {
			this.#bone.push(bones[k] ?? 0);
			this.#pull.push(pulls[k] ?? 0);
		}
		return this.#at.length / 3 - 1;
	}
	face(...corners: number[]) {
		this.#index.push(...corners);
	}
	/** A skin whose bones come from its limbs. `also` gets each of its corners, for what grows there. */
	add(
		limbs: Limb[],
		bones: number,
		size: number,
		color: (at: number[], normal: number[]) => Color,
		also?: (at: number[], normal: number[], color: Color, bones: number[], pulls: number[]) => void
	) {
		const { at, normal, index } = skin(limbs, size);
		const first = this.#at.length / 3;
		// What grows on it comes after it, so that its corners stay in one row.
		const grown: (() => void)[] = [];
		for (let k = 0; k < at.length; k += 3) {
			const [p, n] = [at.slice(k, k + 3), normal.slice(k, k + 3)];
			const held = holds(limbs, bones, p[0], p[1], p[2]);
			const tone = color(p, n);
			this.corner(p, n, tone, held.bones, held.pulls);
			if (also) grown.push(() => also(p, n, tone, held.bones, held.pulls));
		}
		for (const one of index) this.#index.push(first + one);
		for (const grow of grown) grow();
	}
	done(): BufferGeometry {
		const geometry = new BufferGeometry();
		const set = (name: string, from: number[], each: number) =>
			geometry.setAttribute(name, new BufferAttribute(new Float32Array(from), each));
		set('position', this.#at, 3);
		set('normal', this.#normal, 3);
		set('color', this.#color, 3);
		set('skinWeight', this.#pull, 4);
		geometry.setAttribute('skinIndex', new BufferAttribute(new Uint8Array(this.#bone), 4));
		geometry.setIndex(this.#index);
		return geometry;
	}
}
