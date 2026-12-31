/** What comes off for the three jobs, in the order of taking it apart: what one sees. The words are in `cleaning-hu.ts` and `cleaning-en.ts`. */
import type { At, Look } from '../../lab/stage';
import { join, type Said } from '../journey/join';
import type { Journey, Show } from '../types';
import { PLACES } from './places';

/** The bay as it stands, without the hood. */
const BAY: Record<string, Show> = { hood: 'off', glass: 'ghost' };
const look: Look = { from: [0.1, 1.75, 3.1], at: [-0.03, 0.74, 1.66] };
const tall: Look = { from: [0.1, 2.05, 3.3], at: [-0.03, 0.74, 1.64] };
const away: Record<string, At> = { 'engine-cover': [0, 0.35, 0], 'air-box': [0, 0.4, 0.25] };
const OPEN: Record<string, Show> = { ...BAY, 'engine-cover': 'off', 'air-box': 'off' };

/** The intake manifold: the wipers stay. */
export const manifold = (label: string, said: Said[]): Journey => ({
	map: 'egr',
	label,
	stops: join(
		[
			{
				look,
				tall,
				rest: 'solid',
				show: { ...BAY, 'engine-cover': 'this', 'air-box': 'this' },
				tags: [
					{ at: PLACES.cover, side: 'up', kind: 'this' },
					{ at: PLACES.airBox, side: 'down', kind: 'this' }
				]
			},
			{
				look: { from: [-0.25, 1.35, 2.95], at: [-0.12, 0.64, 1.7] },
				rest: 'solid',
				show: { ...OPEN, skin: 'ghost', bay: 'ghost', throttle: 'this' },
				move: away,
				tags: [{ at: [-0.165, 0.56, 1.8], side: 'down', kind: 'this' }]
			},
			{
				look: { from: [0.75, 1.35, 2.45], at: [0.08, 0.69, 1.6] },
				rest: 'solid',
				show: { ...OPEN, skin: 'ghost', inverter: 'ghost', 'egr-pipe': 'this', throttle: 'off' },
				move: { ...away, throttle: [-0.15, 0.05, 0.15] },
				tags: [
					{ at: [0.154, 0.672, 1.556], side: 'right', kind: 'this' },
					{ at: PLACES.manifold, side: 'left' }
				]
			},
			{
				look: { from: [-0.05, 1.55, 3.05], at: [-0.08, 0.74, 1.7] },
				rest: 'solid',
				show: {
					...OPEN,
					skin: 'ghost',
					bay: 'ghost',
					'intake-manifold': 'this',
					'egr-pipe': 'this',
					throttle: 'off'
				},
				move: {
					...away,
					throttle: [-0.15, 0.05, 0.15],
					'intake-manifold': [0, 0.16, 0.16],
					'egr-pipe': [0, 0.16, 0.16]
				},
				tags: [
					{ at: [-0.13, 0.89, 1.92], side: 'up', kind: 'this' },
					{ at: [0.11, 0.84, 1.8], side: 'right', kind: 'this' }
				]
			}
		],
		said
	)
});

const TOP = { cowl: 'off', wipers: 'off', 'cowl-tray': 'off' } as const;
const lifted: Record<string, At> = {
	...away,
	cowl: [0, 0.3, 0],
	wipers: [0, 0.4, 0],
	'cowl-tray': [0, 0.2, 0]
};
const DEEP: Record<string, Show> = {
	...OPEN,
	...TOP,
	skin: 'ghost',
	throttle: 'off',
	'intake-manifold': 'off',
	'egr-pipe': 'off'
};
/** The valve and the cooler: the wipers and what's below them come off too. */
export const cooler = (label: string, said: Said[]): Journey => ({
	map: 'egr',
	label,
	stops: join(
		[
			{
				look: { from: [0.35, 2.1, 2.9], at: [0.03, 0.88, 1.4] },
				rest: 'solid',
				show: { ...OPEN, wipers: 'this', cowl: 'this', 'cowl-tray': 'this' },
				move: away,
				tags: [
					{ at: [-0.1, 0.96, 1.3], side: 'up', kind: 'this' },
					{ at: [0.32, 0.93, 1.45], side: 'down' }
				]
			},
			{
				look: { from: [0.55, 1.75, 2.3], at: [0.12, 0.76, 1.45] },
				rest: 'solid',
				show: { ...DEEP, 'egr-valve': 'this', 'egr-valve-plunger': 'this' },
				move: lifted,
				tags: [
					{ at: PLACES.valve, side: 'left', kind: 'this' },
					{ at: PLACES.cooler, side: 'up' },
					{ at: [0.272, 0.836, 1.52], side: 'right', kind: 'out' }
				]
			},
			{
				look: { from: [0.02, 1.75, 3.0], at: [-0.08, 0.74, 1.66] },
				tall: { from: [-0.05, 2.35, 3.5], at: [-0.08, 0.72, 1.64] },
				rest: 'solid',
				show: { ...DEEP, bay: 'ghost', 'engine-tank': 'solid' },
				move: lifted,
				tags: [
					{ at: [-0.6, 0.8, 1.6], side: 'up', kind: 'this' },
					{ at: [0.347, 0.9, 1.541], side: 'up', kind: 'out' }
				]
			},
			{
				look: { from: [0.75, 1.75, 2.35], at: [0.1, 0.72, 1.42] },
				rest: 'solid',
				show: { ...DEEP, 'egr-cooler': 'this', 'egr-valve': 'off', 'egr-valve-plunger': 'off' },
				move: lifted,
				tags: [
					{ at: PLACES.cooler, side: 'left', kind: 'this' },
					{ at: [0.272, 0.836, 1.52], side: 'right', kind: 'out' }
				]
			},
			{
				look: { from: [0.85, 1.45, 1.05], at: [0.11, 0.72, 1.37] },
				show: {
					block: 'ghost',
					skin: 'faint',
					'exhaust-manifold': 'solid',
					'egr-cooler': 'this',
					inverter: 'solid'
				},
				tags: [
					{ at: [0.124, 0.705, 1.24], side: 'down' },
					{ at: PLACES.cooler, side: 'up', kind: 'this' },
					{ at: [0.272, 0.836, 1.52], side: 'up', kind: 'out' }
				]
			},
			{
				look: { from: [0.65, 1.95, 2.4], at: [0.1, 0.86, 1.42] },
				rest: 'solid',
				show: { ...DEEP, 'egr-cooler': 'this', 'egr-valve': 'off', 'egr-valve-plunger': 'off' },
				move: { ...lifted, 'egr-cooler': [0, 0.24, 0] },
				tags: [{ at: [0.13, 1.0, 1.36], side: 'up', kind: 'this' }]
			}
		],
		said
	)
});
