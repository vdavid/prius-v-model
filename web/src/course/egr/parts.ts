/** The 3D part of the lesson, with its words from outside. */
import type { Model } from '../types';
import { AWAY } from './gas';

interface Words {
	label: string;
	names: [string, string, string, string];
	says: [string, string, string, string];
	move: string;
	ends: [string, string];
}
const and = (more: string) => new RegExp(`${AWAY.source}|^(look-)?(${more})`);
const CUT = and('intake-manifold|throttle|egr-pipe|egr-valve-bolt|egr-inlet');
const cut = { axis: 'x', at: 0.131, side: 1 } as const;
export const model = ({ label, names, says, move, ends }: Words): Model => ({
	label,
	files: ['intake', 'exhaust'],
	shots: [
		{
			name: names[0],
			says: says[0],
			look: { from: [1.22, 1.16, 2.12], at: [0.01, 0.67, 1.47] },
			off: AWAY
		},
		{
			name: names[1],
			says: says[1],
			look: { from: [0.62, 0.94, 1.36], at: [0.128, 0.735, 1.36] },
			off: CUT,
			cut
		},
		{
			name: names[2],
			says: says[2],
			look: { from: [0.5, 0.86, 1.44], at: [0.128, 0.765, 1.5] },
			off: CUT,
			cut
		},
		{
			name: names[3],
			says: says[3],
			look: { from: [0.18, 1.02, 0.98], at: [-0.13, 0.7, 1.65] },
			off: and('exhaust-manifold')
		}
	],
	move: { name: move, ends, from: 0, to: 360, joints: ['egr-valve-rotor-turn'] }
});
