import { expect, test } from 'vitest';
import { Pace } from './pace';

/** Runs for so many seconds at so many ms a frame. */
function run(pace: Pace, seconds: number, ms: number) {
	for (let t = 0; t < seconds * 1000; t += ms) pace.step(ms);
}

test('a hiccup lowers the picture for a while only', () => {
	const pace = new Pace(6);
	run(pace, 2, 40);
	expect(pace.level).toBeGreaterThan(1);
	run(pace, 40, 16.7);
	expect(pace.level).toBe(0);
});

test('one late frame, or one long pause, changes nothing', () => {
	const pace = new Pace(6);
	run(pace, 5, 16.7);
	pace.step(40);
	pace.step(2000);
	run(pace, 5, 16.7);
	expect(pace.level).toBe(0);
});

test('a device that only copes with less stays there, and tries again ever more rarely', () => {
	const pace = new Pace(6);
	let changes = 0;
	for (let t = 0; t < 300_000;) {
		const ms = pace.level < 2 ? 30 : 16.7;
		if (pace.step(ms)) changes++;
		t += ms;
	}
	expect(pace.level).toBeGreaterThan(0);
	expect(changes).toBeLessThan(22);
});

test('it never goes below the last level', () => {
	const pace = new Pace(3);
	run(pace, 30, 50);
	expect(pace.level).toBe(3);
});
