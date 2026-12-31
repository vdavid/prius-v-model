/** The reversing camera's lens and its guide lines: they lie where the car's real width and distances put them. */
import { expect, test } from 'vitest';
import { REAL } from './real';
import { BUMPER, lines, REACH, seenAt } from './reverse';

const of = (kind: string) => lines().filter((one) => one.kind === kind);

test('left behind is on the left, as in a mirror', () => {
	expect(seenAt([2, 0, -5])![0]).toBeLessThan(0);
	expect(seenAt([-2, 0, -5])![0]).toBeGreaterThan(0);
});

test('what’s further away is higher up, and the horizon is in the picture', () => {
	const high = [0.4, 0.5, 1, 3, 10, 1000].map((far) => seenAt([0, 0, -BUMPER - far])![1]);
	for (let k = 1; k < high.length; k++) expect(high[k]).toBeGreaterThan(high[k - 1]);
	expect(high.at(-1)).toBeGreaterThan(0.7);
	expect(high.at(-1)).toBeLessThan(1);
});

test('it doesn’t see what’s before it', () => {
	expect(seenAt([0, 1, 3])).toBeUndefined();
});

test('the lines lie half a meter and a meter from the bumper', () => {
	for (const [kind, far] of [
		['near', 0.5],
		['far', 1]
	] as const)
		for (const [, y, z] of of(kind)[0].points) {
			expect(y).toBe(0);
			expect(-z - REAL.wheelbase / 2 - REAL.rearOverhang).toBeCloseTo(far, 9);
		}
});

test('the path is a bit wider than the car, on both sides alike', () => {
	const [left, right] = of('path').map(({ points }) => points[0][0]);
	expect(left).toBeCloseTo(-right, 9);
	expect(left - right).toBeGreaterThan(REAL.width);
	expect(left - right).toBeLessThan(REAL.width + 0.4);
});

test('both distances are all in the picture, and the path narrows toward the horizon', () => {
	for (const { points } of [...of('near'), ...of('far')])
		for (const point of points) {
			const [x, y] = seenAt(point)!;
			expect(Math.abs(x)).toBeLessThan(1);
			expect(Math.abs(y)).toBeLessThan(1);
		}
	const [left, right] = of('path').map(({ points }) => points.map((one) => seenAt(one)![0]));
	expect(left.at(-1)!).toBeGreaterThan(left[8]);
	expect(right.at(-1)!).toBeLessThan(right[8]);
});

test('the flat picture has all that the bent one needs', () => {
	expect(REACH.side).toBeGreaterThan(2);
	expect(REACH.side).toBeLessThan(5);
});
