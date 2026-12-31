/** The lesson's figure for both languages. When gas flows, and where: blender/gas-way.mjs, which the film uses too. */
import { gasOf } from '../../../../blender/gas-way.mjs';
import type { Figure, Values } from '../types';

export const COLORS = { hot: '#ff8a4c', cool: '#8fc7ff', air: '#dfe7ee', soot: '#17130f' };
/** What's off, so that one sees the way of the gas. */
export const AWAY =
	/^(look-)?(air-|crankcase-|front-pipe|tail-pipe|heat-recovery|exhaust-hanger|exhaust-manifold-(shield|stay))/;

interface Words {
	unit: string;
	sliders: [string, string, string];
	cases: [string, string, string, string, string];
	cold: string;
	idle: string;
	light: string;
	hard: string;
	some: string;
	clogged: string;
	note: string;
}
export type Case = 'cold' | 'idle' | 'light' | 'hard' | 'some' | 'clogged';
export function caseOf(values: Values): Case {
	const { load, temp, soot } = values as { load: number; temp: number; soot: number };
	const { share, wanted } = gasOf({ load, temp, soot });
	if (temp <= 60) return 'cold';
	if (load <= 6) return 'idle';
	if (share < wanted * 7.5) return 'clogged';
	if (share < wanted * 13) return 'some';
	return load < 60 ? 'light' : 'hard';
}
export const figure = (words: Words): Figure => ({
	sliders: [
		{ id: 'load', min: 0, max: 100, step: 5, start: 0, unit: '%' },
		{ id: 'temp', min: 0, max: 90, step: 5, start: 90, unit: '°C' },
		{ id: 'soot', min: 0, max: 100, step: 5, start: 0, unit: '%' }
	].map((one, k) => ({ ...one, name: words.sliders[k] })),
	cases: [
		{ load: 10, temp: 5, soot: 0 },
		{ load: 0, temp: 90, soot: 0 },
		{ load: 40, temp: 90, soot: 0 },
		{ load: 90, temp: 90, soot: 0 },
		{ load: 90, temp: 90, soot: 90 }
	].map((values, k) => ({ name: words.cases[k], values })),
	draw: () => import('./Flow.svelte'),
	read: (values) => ({
		value: gasOf(values as { load: number; temp: number; soot: number }).share,
		unit: words.unit,
		says: words[caseOf(values)]
	}),
	moves: true,
	note: words.note
});
