import { expect, test } from 'vitest';
import { Clock } from './clock';

const drive = (clock: Clock, frames: number, ms: number, cost = 0) => {
	let all = 0;
	for (let k = 0; k < frames; k++) {
		const counts = clock.take(ms);
		all += counts;
		clock.worked((counts / 1000) * cost, counts / 1000);
	}
	return all;
};

test('at three pictures a second, the drive still goes on in real time', () => {
	const real = 30 * 333;
	expect(drive(new Clock(), 30, 333, 40) / real).toBeGreaterThan(0.95);
	expect(drive(new Clock(), 600, 16.7) / (600 * 16.7)).toBeCloseTo(1);
});
test('after a pause, the car doesn’t jump', () => {
	const clock = new Clock();
	drive(clock, 5, 16.7);
	expect(clock.take(60_000)).toBe(100);
	expect(clock.take(16.7)).toBe(16.7);
	expect(clock.take(400)).toBe(100);
});
test('no frame ever has more to work out than half a second, or than it can', () => {
	const clock = new Clock();
	expect(drive(clock, 10, 5000)).toBeLessThanOrEqual(5000);
	// A second of the game takes half a second to work out: a frame takes 0.2 s of it.
	drive(clock, 3, 333, 500);
	expect(clock.take(333)).toBeCloseTo(200);
	// And if it takes longer than real time, it's no more than after a pause.
	drive(clock, 3, 333, 3000);
	expect(clock.take(333)).toBe(100);
});
