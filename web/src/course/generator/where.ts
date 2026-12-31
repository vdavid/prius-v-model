/** From the whole car to the set of gears that the lesson turns: what one sees. What one reads is in `hu.ts` and `en.ts`. */
import { join, type Said, type Seen } from '../journey/join';
import type { Journey, Show } from '../types';

const AROUND: Record<string, Show> = {
	block: 'ghost',
	skin: 'faint',
	hood: 'faint',
	wheels: 'faint',
	glass: 'faint'
};
const SEEN: Seen[] = [
	{
		look: { from: [3.0, 2.2, 4.9], at: [0, 0.62, 0.55] },
		tall: { from: [2.9, 2.3, 4.9], at: [0, 0.6, 0.75] },
		show: {
			skin: 'ghost',
			hood: 'ghost',
			glass: 'ghost',
			wheels: 'solid',
			block: 'solid',
			'intake-manifold': 'solid',
			transaxle: 'this'
		},
		tags: [{ at: [0.28, 0.5, 1.6], side: 'right', kind: 'this' }]
	},
	{
		look: { from: [0.3, 1.25, 3.7], at: [0.05, 0.55, 1.5] },
		tall: { from: [0.45, 1.5, 5.1], at: [0.16, 0.52, 1.5] },
		show: {
			...AROUND,
			skin: 'ghost',
			wheels: 'solid',
			block: 'solid',
			'intake-manifold': 'solid',
			transaxle: 'this',
			inverter: 'ghost'
		},
		tags: [
			{ at: [-0.2, 0.84, 1.6], side: 'up' },
			{ at: [0.28, 0.5, 1.7], side: 'down', kind: 'this' },
			{ at: [0.78, 0.4, 1.6], side: 'up' }
		]
	},
	{
		look: { from: [0.05, 0.85, 2.55], at: [0.24, 0.42, 1.56] },
		show: {
			...AROUND,
			transaxle: 'ghost',
			generator: 'solid',
			motor: 'solid',
			'gear-sun': 'solid',
			'gear-ring': 'this',
			'gear-carrier': 'this'
		},
		tags: [
			{ at: [0.151, 0.53, 1.62], side: 'left' },
			{ at: [0.253, 0.49, 1.64], side: 'up', kind: 'this' },
			{ at: [0.35, 0.53, 1.62], side: 'right' },
			{ at: [0.07, 0.42, 1.57], side: 'down' }
		]
	},
	{
		look: { from: [-0.22, 0.66, 2.0], at: [0.225, 0.42, 1.57] },
		show: { 'gear-ring': 'solid', 'gear-sun': 'solid', 'gear-carrier': 'this' },
		tags: [
			{ at: [0.13, 0.485, 1.6], side: 'up' },
			{ at: [0.085, 0.42, 1.57], side: 'down', kind: 'this' },
			{ at: [0.27, 0.5, 1.6], side: 'right' }
		]
	}
];
export const where = (label: string, said: Said[]): Journey => ({
	map: 'transaxle',
	poster: 'generator',
	label,
	stops: join(SEEN, said)
});
