/** The live rain: no drop is lost, none passes a wall, and it follows the project's own rules. */
import { expect, test } from 'vitest';
import { rims } from '../../../blender/flow.mjs';
import type { Spot } from './types';
import { INSIDE, Water, waysOut } from './water';

/** A box of cubes of 10 mm, with walls where `wall` says so. */
function box(n: Spot, wall: (x: number, y: number, z: number) => boolean) {
	const kind = new Uint8Array(n[0] * n[1] * n[2]);
	for (let z = 0, i = 0; z < n[2]; z++)
		for (let y = 0; y < n[1]; y++) for (let x = 0; x < n[0]; x++, i++) kind[i] = +wall(x, y, z);
	return { frame: { n, low: [0, 0, 0] as Spot, h: 10 }, kind };
}
const sums = (water: Water) => water.on + water.gone + water.missed;
/** A closed room, from 8 to 22 along each axis. */
const shell = (a: number) => a >= 8 && a <= 22;
const room = (x: number, y: number, z: number) =>
	shell(x) && shell(y) && shell(z) && [x, y, z].some((v) => v === 8 || v === 22);
const ROOM = [
	{
		box: [
			[95, 95, 95],
			[215, 215, 215]
		] as [Spot, Spot]
	}
];

test('its hollows are those of blender/flow.mjs', () => {
	let seed = 7;
	const { frame, kind } = box([24, 24, 24], (_x, y) => {
		seed = (seed * 48271) % 2147483647;
		return y > 0 && seed % 100 < 38;
	});
	const { n } = frame;
	const grid = { n, step: [1, n[0], n[0] * n[1]], size: kind.length, kind };
	const rim = rims(grid) as Int16Array;
	const way = waysOut(frame, kind);
	let wrong = 0;
	for (let i = 0; i < kind.length; i++) {
		if (kind[i]) continue;
		const row = ((i / n[0]) | 0) % n[1];
		if (!!way[i] !== rim[i] >= 0 || (rim[i] >= 0 && !!(way[i] & 8) !== rim[i] > row)) wrong++;
	}
	expect(wrong).toBe(0);
});
test('no water is lost, with wind, a hollow, and walls that change', () => {
	const cup = (x: number, y: number, z: number) =>
		x > 5 &&
		x < 25 &&
		z > 5 &&
		z < 25 &&
		(y === 5 || (y > 5 && y < 9 && (x === 6 || x === 24 || z === 6 || z === 24)));
	const { frame, kind } = box([30, 30, 30], cup);
	const water = new Water(frame, kind, { most: 20000 });
	for (let k = 0; k < 1500; k++) {
		water.pour({ mm: 9000, wind: [k % 400 > 200 ? 9 : -9, 4] });
		water.step();
		if (k % 50 === 0) expect(sums(water)).toBe(water.poured);
	}
	expect(water.poured).toBeGreaterThan(3000);
	water.setWalls(box([30, 30, 30], (x, y, z) => cup(x, y, z) || (y === 7 && x < 15)).kind);
	expect(sums(water)).toBe(water.poured);
	for (let k = 0; k < 500; k++) water.step();
	expect(sums(water)).toBe(water.poured);
	expect(water.on).toBeGreaterThan(500);
});
test('a cup fills to its rim, and what’s more runs off', () => {
	const cup = (x: number, y: number, z: number) =>
		x >= 8 &&
		x <= 16 &&
		z >= 8 &&
		z <= 16 &&
		(y === 4 || (y > 4 && y < 8 && (x === 8 || x === 16 || z === 8 || z === 16)));
	const { frame, kind } = box([25, 25, 25], cup);
	const water = new Water(frame, kind);
	for (let k = 0; k < 4000; k++) {
		if (k < 3000) water.pour({ hose: { at: [125, 200, 125], liters: 0.05, wide: 40 } });
		water.step();
	}
	// 7 by 7 cubes inside, three rows high: 147 ml.
	expect(water.on * water.ml).toBeGreaterThan(140);
	expect(water.on * water.ml).toBeLessThanOrEqual(147);
	expect(water.gone).toBeGreaterThan(1000);
});
test('nothing passes a closed wall, and an open one lets it in', () => {
	const { frame, kind } = box([32, 32, 32], room);
	const water = new Water(frame, kind, { dry: ROOM });
	const rain = () => {
		for (let k = 0; k < 1200; k++) {
			water.pour({ mm: 20000, wind: [12, -7] });
			water.step();
		}
	};
	rain();
	expect(water.inside[0]).toBe(0);
	let within = 0;
	for (let k = 0; k < water.high; k++) if (water.cube[k] >= 0) within += kind[water.cube[k]];
	expect(within).toBe(0);
	water.setWalls(
		box([32, 32, 32], (x, y, z) => room(x, y, z) && !(y === 22 && x > 12 && x < 18)).kind
	);
	rain();
	expect(water.inside[0]).toBeGreaterThan(100);
	expect(water.what.some((one, k) => water.cube[k] >= 0 && !!(one & INSIDE))).toBe(true);
	expect(sums(water)).toBe(water.poured);
});
