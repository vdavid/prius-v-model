/**
 * What gets onto the windows while one drives in a Swedish winter: a gray film of salt and dirt from the wet road, mist that others whirl up, and snow.
 * It's a matter of minutes, and faster close behind somebody. All rates are made up, so that a trip has one or two washes in it.
 */
import type { Weather } from '../washing/wash';
import type { Game, Thing } from './game';
import { clamp, smooth } from './random';

/** Who whirls up how much, compared with a car. */
const WHIRLS: Partial<Record<Thing['kind'], number>> = {
	car: 1,
	police: 1,
	lorry: 1.9,
	tractor: 1
};

export function weatherOf({ car, things, s, d, snowing }: Game): Weather {
	const fast = smooth(2, 16, car.pace);
	const mean = (of: (one: (typeof car.corners)[number]) => number) =>
		car.corners.reduce((sum, one) => sum + of(one) / 4, 0);
	// Salt keeps bare tarmac wet, and packed snow stays where it is. What's loose flies.
	const wet = clamp(
		1 - 0.8 * mean(({ under }) => under.white) + 0.5 * mean(({ under }) => under.loose),
		0,
		1
	);
	let [ahead, meets] = [0, 0];
	for (const one of things) {
		const whirls = WHIRLS[one.kind];
		if (!whirls || one.below || Math.abs(one.speed) < 3) continue;
		const gap = one.s - s;
		if (one.speed > 0 && gap > 3 && gap < 45 && Math.abs(one.d - d) < 2.6)
			ahead = Math.max(ahead, whirls * (1 - gap / 45) * smooth(3, 16, one.speed));
		else if (one.speed < 0 && Math.abs(gap) < 9 && Math.abs(one.d - d) < 7)
			meets = Math.max(meets, whirls);
	}
	return {
		front: {
			film: wet * (0.0026 * fast + 0.016 * ahead + 0.06 * meets),
			wet: wet * (0.012 * ahead + 0.05 * meets) + snowing * (0.012 + 0.04 * fast)
		},
		// The car's own spray whirls up behind a steep rear end.
		rear: { film: wet * (0.0044 * fast + 0.01 * meets), wet: 0.006 * snowing + 0.002 * wet * fast }
	};
}
