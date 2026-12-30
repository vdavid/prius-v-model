/** The live loops: nothing is lost, and what stays is what heights say. */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { expect, test } from 'vitest';
import labJson from '../generated/lab.json';
import { fill, gap, pull, pullable, room, surface, type Room } from './loop';
import { LOOPS } from './loops';
import type { Lab, LoopPack } from './types';
import { unpack } from './unpack';

const lab = labJson as unknown as Lab;

/** A U of cubes of 10 mm: two legs of 20 up, joined at the bottom by part 2, and the right leg is part 3. */
function u(): Room {
	const n: [number, number, number] = [12, 24, 3];
	const cells: number[] = [];
	const parts: number[] = [];
	const put = (x: number, y: number, part: number) => (cells.push(x + n[0] * (y + n[1])), parts.push(part));
	for (let y = 1; y <= 20; y++) {
		if (y <= 2) for (let x = 2; x <= 8; x++) put(x, y, 2);
		else (put(2, y, 1), put(8, y, y > 10 ? 4 : 3));
	}
	const runs = cells.flatMap((i, k) => [i - (k ? cells[k - 1] + 1 : 0), 1, parts[k]]);
	return room(
		{ n, low: [0, 0, 0], h: 10, id: 'u', name: 'U', pumped: true, from: [cells.length - 2], gates: [], parts: ['', 'left', 'low-hose', 'right', 'top'], places: [] },
		Uint32Array.from(runs)
	);
}
const holds = (one: Room) => one.cells.length * one.liters;

test('a U fills from one end to the other', () => {
	const one = u();
	const { share, away, count } = fill(one);
	expect(count).toBe(one.cells.length);
	expect(share.indexOf(0)).toBe(one.cells.length - 2);
	expect(Math.max(...away)).toBeGreaterThan(0.4);
});
test('without its bottom, a U runs dry, and without its top, the other leg sinks to the hole', () => {
	const one = u();
	const dry = pull(one, new Set([2]));
	expect(dry.left).toBeCloseTo(0);
	expect(dry.leaked).toBeCloseTo(holds(one));
	const half = pull(one, new Set([4]));
	expect(half.leaked + half.left).toBeCloseTo(holds(one));
	// Rows 11 to 20 of both legs, and the one row at the hole.
	expect(half.leaked / one.liters).toBeCloseTo(22);
	expect(half.out.every((v, k) => !k || v >= half.out[k - 1])).toBe(true);
	expect(half.out.at(-1)).toBeCloseTo(half.leaked);
});
for (const { id, gas, mover, off } of LOOPS) {
	const file = join(import.meta.dirname, '../../public', lab.packs[`fluid-${id}`]?.url ?? '/none');
	test.skipIf(!existsSync(file))(`${id}: every cube is filled, stays, or runs out`, () => {
		const { buffer, byteOffset, byteLength } = gunzipSync(readFileSync(file));
		const { head, arrays } = unpack<LoopPack>(buffer.slice(byteOffset, byteOffset + byteLength) as ArrayBuffer);
		const one = room(head, arrays.runs as Uint32Array);
		const full = fill(one);
		expect(full.count / one.cells.length).toBeGreaterThan(0.98);
		const parts = pullable(one, off);
		expect(parts.length).toBeGreaterThan(0);
		for (const { id: part } of parts) {
			if (gas) {
				const { share, off: gone } = gap(one, new Set([part]), full, mover === 'last' ? 1 : 0);
				expect(share.some((v, k) => gone[k] && v < 2)).toBe(false);
				continue;
			}
			const leak = pull(one, new Set([part]));
			expect(leak.leaked + leak.left).toBeCloseTo(holds(one), 4);
			let wrong = 0;
			// What's still there next to a hole can't stand above it.
			for (const k of leak.mouth) if (leak.gone[k] === Infinity) wrong++;
			expect(wrong).toBe(0);
		}
		const { points, index, owner } = surface(one);
		expect(points.every(Number.isFinite)).toBe(true);
		expect(Math.max(...index.subarray(0, 60000))).toBeLessThan(owner.length);
	});
}
