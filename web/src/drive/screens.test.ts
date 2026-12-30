/** What the car's own displays show, as far as numbers go. */
import { expect, test } from 'vitest';
import { ARROWS, Energy, WORDS, type EnergyState } from './energy';
import { Hybrid } from './power';
import { REAL } from './real';
import { barsOf, reach } from './view/display';
import { bars, fuelBars } from './view/screens';

test('the display rounds, hides leading zeros, and stays at three digits', () => {
	expect(bars(0)).toEqual([0, 0, 0x3f]);
	expect(bars(67.4)).toEqual([0, 0x7d, 0x07]);
	expect(bars(100)).toEqual([0x06, 0x3f, 0x3f]);
	expect(bars(-0.4)).toEqual(bars(0));
	expect(bars(500)).toEqual(bars(199));
});
test('the fuel gauge sinks, and never to nothing', () => {
	expect(fuelBars(0)).toBe(9);
	expect(fuelBars(22)).toBeLessThan(6);
	expect(fuelBars(39.9)).toBe(2);
	expect(fuelBars(40.1)).toBe(9);
});
test('the indicator goes from CHG over ECO to PWR', () => {
	const all = [-30, -10, -1, 0, 5, 20, 40, 60, 80, 100].map(reach);
	expect(all).toEqual([...all].sort((a, b) => a - b));
	expect([reach(-25), reach(0), reach(20), reach(100)]).toEqual([0, 0.17, 0.5, 1]);
	expect([barsOf(0.2), barsOf(0.6), barsOf(0.8)]).toEqual([1, 4, 8]);
});
test('the arrows and the words follow what the drive does', () => {
	const after = (kmh: number, want: number, slow = 0, set: Partial<Hybrid> = {}): EnergyState => {
		const drive = Object.assign(new Hybrid(), set);
		const energy = new Energy();
		for (let t = 0; t < 3; t += 0.01) energy.step(0.01, kmh, drive.step(0.01, kmh, want, slow));
		return energy.state;
	};
	expect(after(0, 0)).toBe('standing');
	expect(after(40, 8)).toBe('electric');
	expect(after(60, 88)).toBe('both');
	expect(after(80, 12, 0, { charge: 0.59 })).toMatch(/^engine/);
	expect(after(80, 12, 0, { charge: 0.45 })).toBe('engine-charging');
	expect(after(60, 0, 15)).toBe('braking');
	expect(after(60, 0)).toBe('coasting');
	expect(after(0, 0, 0, { warm: REAL.starts })).toMatch(/warming-up|standing-charging/);
	for (const state of Object.keys(WORDS) as EnergyState[]) {
		// Nothing flows out of a part that gets nothing, or into the battery and out of it at once.
		const shown = ARROWS[state];
		expect(shown.includes('battery-motor') && shown.includes('motor-battery')).toBe(false);
		if (shown.includes('motor-battery'))
			expect(shown.some((one) => one.endsWith('-motor'))).toBe(true);
	}
});
