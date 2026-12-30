/**
 * One loop of the car, live: in which order it fills, and what a missing hose lets out. It runs on the rooms that the project's leak test found
 * (blender/leaks.mjs), cube by cube.
 *
 * What runs out follows from heights alone: a cube of fluid leaves when it stands higher than all that lies on its way to the hole. It leaves out:
 * the pump, how narrow the ways are, a closed cap that holds fluid back, and siphons.
 */
import type { LoopPack } from './types';

const G = 9.81;
/** What of a hole's area a free jet uses. */
const JET = 0.6;

export interface Room {
	pack: LoopPack;
	/** The grid's numbers of all cubes, in order. */
	cells: Int32Array;
	/** The part around each, as in `pack.parts`. */
	part: Uint16Array;
	/** Six neighbors for each cube, -1 where there's none. */
	next: Int32Array;
	row: Int16Array;
	/** Liters in a cube. */
	liters: number;
}

export function room(pack: LoopPack, runs: Uint32Array): Room {
	let count = 0;
	for (let k = 1; k < runs.length; k += 3) count += runs[k];
	const cells = new Int32Array(count);
	const part = new Uint16Array(count);
	for (let k = 0, at = 0, i = 0; k < runs.length; k += 3) {
		i += runs[k];
		for (let j = 0; j < runs[k + 1]; j++, at++, i++) {
			cells[at] = i;
			part[at] = runs[k + 2];
		}
	}
	const [nx, ny] = pack.n;
	const sz = nx * ny;
	// Where each cube is, by a table with room to spare.
	let bits = 16;
	while (1 << bits < count * 2.2) bits++;
	const size = 1 << bits;
	const table = new Int32Array(size).fill(-1);
	const spot = (i: number) => Math.imul(i, 0x9e3779b1) >>> (32 - bits);
	cells.forEach((i, k) => {
		let at = spot(i);
		while (table[at] >= 0) at = (at + 1) & (size - 1);
		table[at] = k;
	});
	const find = (i: number) => {
		for (let at = spot(i); table[at] >= 0; at = (at + 1) & (size - 1))
			if (cells[table[at]] === i) return table[at];
		return -1;
	};
	const next = new Int32Array(count * 6);
	const row = new Int16Array(count);
	for (let k = 0; k < count; k++) {
		const i = cells[k];
		const x = i % nx;
		const y = ((i / nx) | 0) % ny;
		row[k] = y;
		next[k * 6] = x ? find(i - 1) : -1;
		next[k * 6 + 1] = x < nx - 1 ? find(i + 1) : -1;
		next[k * 6 + 2] = y ? find(i - nx) : -1;
		next[k * 6 + 3] = y < ny - 1 ? find(i + nx) : -1;
		next[k * 6 + 4] = find(i - sz);
		next[k * 6 + 5] = find(i + sz);
	}
	return { pack, cells, part, next, row, liters: pack.h ** 3 / 1e6 };
}

/** Which cubes belong to these parts. */
export const within = ({ part, cells }: Room, parts: ReadonlySet<number>) =>
	Uint8Array.from({ length: cells.length }, (_, k) => +parts.has(part[k]));

/**
 * In which order a pump fills it, or whoever pours: `share` is how much is full by then, from 0 to 1, and 2 for what's never reached. `away`: how far
 * it has come, in meters. As `flowing` in blender/leaks.mjs: gates stay shut, and the late ones open at last. `shut`: cubes that nothing passes.
 */
export function fill(
	{ pack, cells, next, row }: Room,
	{ from = pack.from, shut, gates = pack.gates }: { from?: ArrayLike<number>; shut?: Uint8Array; gates?: LoopPack['gates'] } = {}
) {
	const { length } = cells;
	const away = new Float32Array(length).fill(-1);
	const share = new Float32Array(length).fill(2);
	const order = new Int32Array(length);
	const gate = new Int8Array(length).fill(-1);
	gates.forEach(({ cubes, late }, n) => {
		for (const k of cubes) gate[k] = late ? n : 127;
	});
	let count = 0;
	const put = (k: number, far: number) => {
		if (away[k] >= 0 || shut?.[k]) return;
		away[k] = far;
		order[count++] = k;
	};
	for (const k of Array.from(from)) put(k, 0);
	let at = 0;
	const step = pack.h / 1000;
	const around = (k: number) => {
		for (let s = 0; s < 6; s++) {
			const to = next[k * 6 + s];
			if (to >= 0 && gate[to] < 0) put(to, away[k] + step);
		}
	};
	const run = () => {
		for (; at < count; at++) around(order[at]);
	};
	run();
	gates.forEach(({ late }, n) => {
		if (!late) return;
		for (let k = 0; k < length; k++) if (gate[k] === n) gate[k] = -1;
		for (let k = 0, all = count; k < all; k++) around(order[k]);
		run();
	});
	// Poured in, it stands level and rises.
	if (!pack.pumped) order.subarray(0, count).sort((a, b) => row[a] - row[b]);
	for (let k = 0; k < count; k++) share[order[k]] = k / count;
	return { share, away, count };
}

export interface Leak {
	/** When each cube is empty, in seconds. Infinity for what stays. */
	gone: Float32Array;
	/** Liters that ran out by each of `SLICES + 1` moments, evenly over `seconds`. */
	out: Float32Array;
	seconds: number;
	leaked: number;
	left: number;
	/** The cubes at the hole, and its middle in mm. */
	mouth: Int32Array;
	at: [number, number, number][];
}
export const SLICES = 60;

/** Takes parts away from a loop that's full, and lets what's in it run out. */
export function pull(one: Room, parts: ReadonlySet<number>): Leak {
	const { cells, next, row, pack, liters } = one;
	const { length } = cells;
	const off = within(one, parts);
	const mouth: number[] = [];
	for (let k = 0; k < length; k++) {
		if (off[k]) continue;
		for (let s = 0; s < 6; s++) {
			const to = next[k * 6 + s];
			if (to < 0 || !off[to]) continue;
			mouth.push(k);
			break;
		}
	}
	// How high the fluid has to stand to get out: from the hole inward, the lowest way first.
	const rim = new Int16Array(length).fill(-1);
	const lanes: number[][] = Array.from({ length: pack.n[1] }, () => []);
	for (const k of mouth) lanes[row[k]].push(k);
	for (let level = 0; level < lanes.length; level++)
		for (let at = 0; at < lanes[level].length; at++) {
			const k = lanes[level][at];
			if (rim[k] >= 0) continue;
			rim[k] = level;
			for (let s = 0; s < 6; s++) {
				const to = next[k * 6 + s];
				if (to >= 0 && !off[to] && rim[to] < 0) lanes[Math.max(level, row[to])].push(to);
			}
		}
	const gone = new Float32Array(length).fill(Infinity);
	let inHose = 0;
	const byRow = new Int32Array(pack.n[1]);
	for (let k = 0; k < length; k++) {
		if (off[k]) {
			gone[k] = 0;
			inHose++;
		} else if (rim[k] >= 0 && row[k] >= rim[k]) byRow[row[k]]++;
	}
	// The surface sinks row by row, through a hole as wide as the hose was, and slower as it gets closer to it.
	const size = (mouth.length * (pack.h / 1000) ** 2) / 2;
	const low = mouth.reduce((least, k) => Math.min(least, row[k]), Infinity);
	const start = new Float32Array(byRow.length);
	const times: [number, number][] = [[0, inHose * liters]];
	let time = 0;
	let leaked = inHose * liters;
	for (let y = byRow.length - 1; y >= 0; y--) {
		start[y] = time;
		if (!byRow[y]) continue;
		const head = (Math.max(y - low, 0.5) * pack.h) / 1000;
		time += (byRow[y] * liters) / 1000 / (JET * Math.max(size, 1e-6) * Math.sqrt(2 * G * head));
		leaked += byRow[y] * liters;
		times.push([time, leaked]);
	}
	for (let k = 0; k < length; k++)
		if (!off[k] && rim[k] >= 0 && row[k] >= rim[k]) gone[k] = start[row[k]] + 1e-3;
	const seconds = Math.max(time, 0.8);
	const out = new Float32Array(SLICES + 1);
	for (let s = 0, k = 0; s <= SLICES; s++) {
		const now = (s / SLICES) * seconds;
		while (k < times.length - 1 && times[k + 1][0] <= now) k++;
		const [a, b] = [times[k], times[k + 1]];
		out[s] = b ? a[1] + ((b[1] - a[1]) * (now - a[0])) / (b[0] - a[0]) : a[1];
	}
	out[SLICES] = leaked;
	return {
		gone,
		out,
		seconds,
		leaked,
		left: length * liters - leaked,
		mouth: Int32Array.from(mouth),
		at: middles(one, mouth)
	};
}

/** Holes that lie apart, one middle each, in mm. The lowest first, since it all comes out there. */
function middles({ pack, cells }: Room, mouth: number[]): [number, number, number][] {
	const groups: { sum: number[]; count: number }[] = [];
	for (const k of mouth) {
		const p = place(pack, cells[k]);
		const near = groups.find(({ sum, count }) => Math.hypot(...p.map((v, j) => v - sum[j] / count)) < 45);
		if (near) (p.forEach((v, j) => (near.sum[j] += v)), near.count++);
		else groups.push({ sum: p, count: 1 });
	}
	return groups
		.sort((a, b) => b.count - a.count)
		.slice(0, 4)
		.map(({ sum, count }) => sum.map((v) => v / count) as [number, number, number])
		.sort((a, b) => a[1] - b[1]);
}
export function place({ n: [nx, ny], low, h }: LoopPack, i: number): [number, number, number] {
	return [
		low[0] + ((i % nx) + 0.5) * h,
		low[1] + ((((i / nx) | 0) % ny) + 0.5) * h,
		low[2] + (((i / (nx * ny)) | 0) + 0.5) * h
	];
}

/**
 * Air with a part missing. Up to the mover (a fan, or the engine) it's sucked, so past the hole it comes in there, and what lies before the hole gets
 * none. Past the mover it's pushed, so it leaves by the hole. `share` is as in `fill`, 2 where none flows. `strange`: 1 where it came in by the hole.
 */
export function gap(one: Room, parts: ReadonlySet<number>, before: { share: Float32Array }, mover: number) {
	const off = within(one, parts);
	const { next, cells } = one;
	const { length } = cells;
	const near: number[] = [];
	const far: number[] = [];
	let sum = 0;
	let count = 0;
	for (let k = 0; k < length; k++) if (off[k] && before.share[k] < 2) (sum += before.share[k]), count++;
	const middle = count ? sum / count : 0;
	for (let k = 0; k < length; k++) {
		if (off[k]) continue;
		for (let s = 0; s < 6; s++) {
			const to = next[k * 6 + s];
			if (to >= 0 && off[to]) {
				(before.share[k] > middle ? far : near).push(k);
				break;
			}
		}
	}
	const sucked = middle < mover;
	const share = new Float32Array(length).fill(2);
	const strange = new Uint8Array(length);
	if (sucked) {
		const { share: got } = fill(one, { from: far, shut: off });
		share.set(got);
		strange.forEach((_, k) => (strange[k] = +(got[k] < 2)));
	} else share.set(fill(one, { shut: off }).share);
	return { share, strange, sucked, at: middles(one, sucked ? far : near), off };
}

/** The skin of all cubes, smoothed, in meters. `owner`: the cube that each corner belongs to. As `skin` in blender/voxels.mjs, but quick. */
export function surface({ pack, cells, next }: Room) {
	const [nx, ny] = pack.n;
	const sx = 1;
	const sy = nx + 1;
	const sz = (nx + 1) * (ny + 1);
	const FACES = [
		[0, sz, sz + sy, sy],
		[sx, sx + sy, sx + sy + sz, sx + sz],
		[0, sx, sx + sz, sz],
		[sy, sy + sz, sy + sz + sx, sy + sx],
		[0, sy, sy + sx, sx],
		[sz, sz + sx, sz + sx + sy, sz + sy]
	];
	let faces = 0;
	for (let k = 0; k < next.length; k++) if (next[k] < 0) faces++;
	const index = new Uint32Array(faces * 6);
	const ids = new Map<number, number>();
	const points: number[] = [];
	const owner: number[] = [];
	let at = 0;
	for (let k = 0; k < cells.length; k++) {
		const i = cells[k];
		const x = i % nx;
		const y = ((i / nx) | 0) % ny;
		const z = (i / (nx * ny)) | 0;
		const base = x + sy * y + sz * z;
		for (let s = 0; s < 6; s++) {
			if (next[k * 6 + s] >= 0) continue;
			const q = FACES[s].map((more) => {
				const corner = base + more;
				let id = ids.get(corner);
				if (id === undefined) {
					id = owner.length;
					ids.set(corner, id);
					points.push(corner % sy, ((corner / sy) | 0) % (ny + 1), (corner / sz) | 0);
					owner.push(k);
				}
				return id;
			});
			index.set([q[0], q[1], q[2], q[0], q[2], q[3]], at);
			at += 6;
		}
	}
	let now = Float32Array.from(points);
	const sum = new Float32Array(now.length);
	const many = new Uint16Array(owner.length);
	for (let round = 0; round < 3; round++) {
		sum.fill(0);
		many.fill(0);
		for (let f = 0; f < index.length; f += 6)
			for (const [a, b] of [
				[index[f], index[f + 1]],
				[index[f + 1], index[f + 2]],
				[index[f + 2], index[f + 5]],
				[index[f + 5], index[f]]
			]) {
				for (let j = 0; j < 3; j++) {
					sum[a * 3 + j] += now[b * 3 + j];
					sum[b * 3 + j] += now[a * 3 + j];
				}
				many[a]++;
				many[b]++;
			}
		now = now.map((v, k) => v * 0.4 + (sum[k] / many[(k / 3) | 0]) * 0.6);
	}
	for (let k = 0; k < now.length; k++) now[k] = (pack.low[k % 3] + now[k] * pack.h) / 1000;
	return { points: now, index, owner: Uint32Array.from(owner) };
}

/** The parts that one can take off: hoses, pipes, and ducts with a good share of it, the biggest first. */
export function pullable({ pack, part }: Room, off = /hose|pipe|tube|duct/): { id: number; node: string; share: number }[] {
	const many = new Map<number, number>();
	for (const id of part) many.set(id, (many.get(id) ?? 0) + 1);
	return [...many]
		.map(([id, count]) => ({ id, node: pack.parts[id], share: count / part.length }))
		.filter(({ node, share }) => share > 0.0004 && off.test(node))
		.sort((a, b) => b.share - a.share)
		.slice(0, 9);
}
