/** Back to the three narrow places, cut open, with soot in them. The words are in `hu.ts` and `en.ts`. */
import { join, type Said } from '../journey/join';
import type { Journey } from '../types';
import { DIRT, engine, PLACES, SIDE, STREAMS } from './places';

const CUT = { at: 0.131, of: ['egr-cooler', 'egr-valve', 'egr-valve-plunger'] };
const OPEN = { 'egr-cooler': 'solid', 'egr-valve': 'solid', 'egr-valve-plunger': 'solid' } as const;

export const clogs = (label: string, said: Said[]): Journey => ({
	map: 'egr',
	label,
	streams: STREAMS,
	dirt: DIRT,
	stops: join(
		[
			{
				look: SIDE,
				tall: { from: [1.75, 1.15, 1.6], at: [0.02, 0.66, 1.47] },
				show: engine({ ...OPEN, 'egr-pipe': 'solid', 'intake-manifold': 'ghost' }),
				dirt: true,
				tags: [
					{ at: PLACES.cooler, side: 'up', kind: 'this' },
					{ at: PLACES.valve, side: 'up', kind: 'this' },
					{ at: PLACES.small, side: 'down', kind: 'this' }
				]
			},
			{
				look: { from: [0.62, 0.92, 1.3], at: [0.12, 0.725, 1.36] },
				show: engine({ ...OPEN, 'exhaust-manifold': 'faint' }),
				cut: CUT,
				dirt: true,
				tags: [{ at: [0.131, 0.735, 1.36], side: 'up', kind: 'this' }]
			},
			{
				look: { from: [0.5, 0.86, 1.52], at: [0.125, 0.755, 1.5] },
				show: engine({ ...OPEN, 'egr-pipe': 'solid' }),
				cut: CUT,
				dirt: true,
				tags: [{ at: [0.131, 0.766, 1.487], side: 'up', kind: 'this' }]
			},
			{
				look: { from: [0.12, 1.1, 2.4], at: [-0.12, 0.68, 1.65] },
				show: engine({ 'egr-pipe': 'solid', 'intake-manifold': 'ghost' }),
				dirt: true,
				tags: [{ at: PLACES.small, side: 'up', kind: 'this' }]
			}
		],
		said
	)
});
