/** Back to the three narrow places, cut open, with soot in them. The words are in `hu.ts` and `en.ts`. */
import { join, type Said } from '../journey/join';
import type { Journey } from '../types';
import { DIRT, engine, PLACES, SIDE, STREAMS } from './places';

const CUT = { at: 0.131, of: ['egr-cooler', 'egr-valve', 'egr-valve-plunger'] };
/** Light, so that one sees into them, and the valve's moving part in violet. */
const OPEN = { 'egr-cooler': 'plain', 'egr-valve': 'plain', 'egr-valve-plunger': 'this' } as const;
/** Close up, the engine behind it would only be in the way. */
const ALONE = { block: 'faint', pistons: 'off' } as const;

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
				look: { from: [0.6, 0.88, 1.32], at: [0.12, 0.73, 1.37] },
				show: engine({ ...ALONE, ...OPEN, 'exhaust-manifold': 'faint' }),
				cut: CUT,
				dirt: true,
				tags: [{ at: [0.131, 0.735, 1.36], side: 'up', kind: 'this' }]
			},
			{
				look: { from: [0.45, 0.82, 1.53], at: [0.125, 0.768, 1.505] },
				show: engine({ ...ALONE, ...OPEN, 'egr-pipe': 'plain' }),
				cut: CUT,
				dirt: true,
				tags: [{ at: [0.131, 0.766, 1.487], side: 'right', kind: 'this' }]
			},
			{
				look: { from: [0.05, 0.95, 2.3], at: [-0.12, 0.67, 1.68] },
				show: engine({ ...ALONE, 'egr-pipe': 'plain', 'intake-manifold': 'plain' }),
				dirt: true,
				tags: [{ at: PLACES.small, side: 'up', kind: 'this' }]
			}
		],
		said
	)
});
