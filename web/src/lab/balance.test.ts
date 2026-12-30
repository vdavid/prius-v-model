import { expect, test } from 'vitest';
import { balanceFound, loopsFound, rainFound } from '../../prepare/lab.ts';
import type { BalanceFound } from './types';
import { AXLE, gate, stand, swing } from './balance';

/** Close to what docs/balance.md says, but fixed, so that a better model never fails these. */
const car: BalanceFound = {
	curb: [1495, 1565],
	front: [0.59, 0.6],
	most: 2115,
	axle: 1110,
	high: 581,
	springs: {
		front: { lever: 1.01, rate: [17.6, 22.7], length: [139, 190], free: 363, solid: 58 },
		rear: { lever: 1.09, rate: [32.1, 38.1], length: [237, 251], free: 325, solid: 83 }
	},
	gate: {
		kg: 30,
		steps: [
			[0, 93, 69],
			[20, 123, 120],
			[30, 132, 136],
			[60, 135, 144],
			[96, 92, 105]
		]
	},
	hood: { kg: 8, edge: 40, rod: 5 }
};

// Other sentences in the docs only leave a view without its numbers, with a warning in the build. What is read has to make sense.
test('what the lab reads from the docs makes sense', () => {
	const read = balanceFound();
	if (read) {
		expect(read.gate.steps.length).toBeGreaterThan(5);
		expect(read.gate.steps.flat().every(Number.isFinite)).toBe(true);
		expect(read.most).toBeGreaterThan(read.curb[1]);
	}
	for (const { into, stands } of Object.values(rainFound()))
		for (const { at } of [...into, ...stands]) expect(at.every(Number.isFinite)).toBe(true);
	for (const { leaks } of Object.values(loopsFound()))
		for (const { at } of leaks) expect(at.every(Number.isFinite)).toBe(true);
});
test('an empty car stands as it was weighed', () => {
	const { front, kg, sinks, over } = stand(car, []);
	expect(front / kg).toBeCloseTo((car.front[0] + car.front[1]) / 2);
	expect(sinks.front).toBeCloseTo(0);
	expect(sinks.rear).toBeCloseTo(0);
	expect(over).toEqual([]);
});
test('weight over an axle is carried by it alone, and nothing is lost', () => {
	const empty = stand(car, []);
	const loaded = stand(car, [{ kg: 200, at: [0, 0.8, -AXLE] }]);
	expect(loaded.front).toBeCloseTo(empty.front);
	expect(loaded.rear - empty.rear).toBeCloseTo(200);
	expect(loaded.front + loaded.rear).toBeCloseTo(loaded.kg);
	expect(loaded.sinks.rear).toBeGreaterThan(10);
	expect(stand(car, [{ kg: 900, at: [0, 0.8, 0] }]).over.length).toBeGreaterThan(0);
});
test('the tailgate falls shut from low down, and rises by itself from high up', () => {
	const settle = (angle: number) => {
		let now = { angle, speed: 0 };
		for (let k = 0; k < 6000; k++) now = swing(car.gate, now, 1 / 120);
		return now.angle;
	};
	const turns = car.gate.steps.find(([, needs, gives]) => gives >= needs)![0];
	expect(settle(5)).toBe(0);
	expect(settle(turns + 15)).toBe(car.gate.steps.at(-1)![0]);
	expect(gate(car.gate, 0).needs).toBe(car.gate.steps[0][1]);
});
