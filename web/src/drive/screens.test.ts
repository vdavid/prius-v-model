/** What the car's own displays show, as far as numbers go. */
import { expect, test } from 'vitest';
import { ARROWS, Energy, TONES, type EnergyState } from './energy';
import { Hybrid, type Flow } from './power';
import { REAL } from './real';
import { AREAS, EcoScore, PARTS, reach } from './eco';
import { barsOf } from './view/display';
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
	expect([reach(-25), reach(0), reach(11), reach(100)]).toEqual([0, AREAS.charge, 0.5, 1]);
	expect([barsOf(0.2), barsOf(0.5), barsOf(REAL.battery.aim), barsOf(0.8)]).toEqual([1, 4, 6, 8]);
});
test('the arrows and the words follow what the drive does', () => {
	const after = (
		kmh: number,
		want: number,
		slow = 0,
		set: Partial<Hybrid> = {},
		eases = 0
	): EnergyState => {
		const drive = Object.assign(new Hybrid(), set);
		const energy = new Energy();
		for (let t = 0; t < 3; t += 0.01)
			energy.step(0.01, kmh, drive.step(0.01, kmh, want, slow, eases));
		return energy.state;
	};
	expect(after(0, 0)).toBe('standing');
	expect(after(40, 3)).toBe('electric');
	expect(after(60, 88)).toBe('both');
	expect(after(80, 12, 0, { charge: 0.58 })).toMatch(/^engine/);
	expect(after(80, 12, 0, { charge: 0.45 })).toBe('engine-charging');
	expect(after(60, 0, 15)).toBe('braking');
	expect(after(60, 0)).toBe('coasting');
	expect(after(60, 0, 0, {}, 4.2)).toBe('coasting-charging');
	expect(after(0, 0, 0, { water: 20 })).toMatch(/warming-up|standing-charging/);
	for (const state of Object.keys(TONES) as EnergyState[]) {
		// Nothing flows out of a part that gets nothing, or into the battery and out of it at once.
		const shown = ARROWS[state];
		expect(shown.includes('battery-motor') && shown.includes('motor-battery')).toBe(false);
		if (shown.includes('motor-battery'))
			expect(shown.some((one) => one.endsWith('-motor'))).toBe(true);
	}
});
const flow = (set: Partial<Flow>): Flow => ({
	mode: 'electric',
	engine: 0,
	battery: 0,
	wheels: 0,
	discs: 0,
	slows: 0,
	returns: 0,
	eases: 0,
	regains: 0,
	low: false,
	turns: false,
	rpm: 0,
	petrol: 0,
	...set
});
/** So many seconds from one speed to another, 100 steps each. */
function go(eco: EcoScore, seconds: number, from: number, to: number, set: Partial<Flow>) {
	for (let k = 0; k < seconds * 100; k++)
		eco.step(0.01, from + ((to - from) * k) / (seconds * 100), flow(set));
}
test('the eco score rates only what happened, and calm driving gets more', () => {
	const [calm, hasty] = [new EcoScore(), new EcoScore()];
	expect([calm.total, ...PARTS.map((part) => calm.bars(part))]).toEqual([undefined, 0, 0, 0]);
	go(calm, 14, 0, 50, { wheels: 14 });
	expect(PARTS.map((part) => calm.bars(part))).toEqual([5, 0, 0]);
	expect(calm.total).toBe(100);
	go(calm, 20, 50, 50, { wheels: 6 });
	go(calm, 12, 50, 5, { battery: -12, mode: 'braking' });
	go(hasty, 5, 0, 90, { wheels: 90 });
	go(hasty, 20, 90, 90, { wheels: 45 });
	go(hasty, 5, 90, 5, { battery: -20, discs: 80, mode: 'braking' });
	expect(calm.total).toBeGreaterThan(85);
	expect(hasty.total).toBeLessThan(35);
	for (const part of PARTS) expect(hasty.bars(part)).toBeGreaterThanOrEqual(1);
	// Standing keeps it, and going again begins a new one.
	go(calm, 4, 0, 0, {});
	expect(calm.total).toBeGreaterThan(85);
	go(calm, 0.5, 2, 4, { wheels: 5 });
	expect(calm.total).toBe(undefined);
});
