/** The lesson's three figures for both languages, each with one slider and one idea. How much gas gets through: blender/gas-way.mjs. */
import { gasOf, MOST } from '../../../../blender/gas-way.mjs';
import type { Figure } from '../types';

/** An engine that works hard and is warm, the best case for the EGR. */
const HARD = { load: 90, temp: 90 };
export const clogged = (soot: number) => gasOf({ ...HARD, soot });
export type Clog = 'free' | 'hidden' | 'less' | 'shut';
export function clogOf(soot: number): Clog {
	const { share } = clogged(soot);
	if (soot < 5) return 'free';
	if (share > MOST * 0.93) return 'hidden';
	return share > MOST * 0.4 ? 'less' : 'shut';
}
interface Words {
	slider: string;
	/** What it says without gas, with some, and with as much as there ever is. */
	says: [string, string, string];
	note?: string;
}
const stage = (gas: number) => (gas < 2 ? 0 : gas < 11 ? 1 : 2);
const share = (name: string) => ({
	id: 'gas',
	name,
	min: 0,
	max: MOST,
	step: 1,
	start: 0,
	unit: '%',
	color: '#ff8a4c'
});
/** Same petrol, more gas: the burn is cooler. */
export const heat = ({ slider, says, note }: Words): Figure => ({
	sliders: [share(slider)],
	draw: () => import('./Heat.svelte'),
	shows: true,
	read: ({ gas }) => ({ says: says[stage(gas)] }),
	note
});
/** Same air, more gas: the throttle opens farther. */
export const straw = ({ slider, says, note }: Words): Figure => ({
	sliders: [share(slider)],
	draw: () => import('./Straw.svelte'),
	shows: true,
	read: ({ gas }) => ({ says: says[stage(gas)] }),
	note
});
/** Soot, and how long the valve can make up for it. */
export const soot = (words: {
	slider: string;
	unit: string;
	says: Record<Clog, string>;
	note: string;
}): Figure => ({
	sliders: [{ id: 'soot', name: words.slider, min: 0, max: 100, step: 5, start: 0, unit: '%' }],
	draw: () => import('./Soot.svelte'),
	read: ({ soot }) => ({
		value: clogged(soot).share,
		unit: words.unit,
		says: words.says[clogOf(soot)]
	}),
	moves: true,
	shows: true,
	note: words.note
});
