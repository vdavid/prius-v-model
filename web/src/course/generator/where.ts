/** Where the gears of the lesson sit: the whole transaxle, then without its case, then with the set itself lit up. */
import type { Look } from '../../lab/stage';
import type { Model } from '../types';

const FAR: Look = { from: [-0.55, 0.85, 2.75], at: [0.27, 0.42, 1.52] };
const NEAR: Look = { from: [-0.35, 0.75, 2.4], at: [0.25, 0.43, 1.55] };
const CASE = /^transaxle-|bolt|parking|cable-cap|seal|filler|drain|plug/;
const STILL = new RegExp(`${CASE.source}|stator|damper|oil-pump-cover`);

export const where = (label: string, shots: [string, string][]): Model => ({
	label,
	files: ['transaxle'],
	shots: [
		{ name: shots[0][0], says: shots[0][1], look: FAR },
		{ name: shots[1][0], says: shots[1][1], look: NEAR, off: CASE },
		{
			name: shots[2][0],
			says: shots[2][1],
			look: NEAR,
			off: STILL,
			mark: 'ring-gear'
		}
	]
});
