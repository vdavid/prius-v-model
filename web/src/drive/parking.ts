/** The spot where a leg of the trip ends, and what a car still misses to stand in it. Generous: which way it points, and half a step off, don't matter. */
import type { Game } from './game';
import { REAL } from './real';
import type { Place, Route } from './route';

/** Half its size in meters: a car with some room around it. */
export const SPOT = { long: 2.65, wide: 1.2 };
/** How far off the car's middle may be, along and across, and how far it may be turned, in radians. */
const FITS = { along: 1.7, across: 1.2, turned: 0.75 };
/** Within that many meters, it says what misses. */
const CLOSE = 13;

/** Up to there, in meters from the lot's end, the car's nose is still between the others. */
const BETWEEN = 9.6;

/** What gets one out of the lot: `back` out of the row first, and then `turn` around. Nothing once it points along the way. */
export function leaving({ car, s, route }: Game): 'back' | 'turn' | undefined {
	if (route?.leg !== 'back' || s > 45) return;
	if (Math.cos(car.heading - route.at(s).heading) > 0.7) return;
	return s < BETWEEN ? 'back' : 'turn';
}

/** The spot's own middle, on the road's terms. */
export const middleOf = ({ s, d }: Place) => ({
	s: s + REAL.length / 2 - REAL.rearOverhang,
	d
});
export interface Parking {
	/** Meters from the car's middle to the spot's. */
	away: number;
	inside: boolean;
	/** For a car that stands close by, or almost. */
	misses?: 'further' | 'back' | 'left' | 'right' | 'straighter';
}
export function parking({ box, car, s: near }: Game, route: Route): Parking {
	const spot = middleOf(route.goal);
	const { s, d } = route.find(box.x, box.z, near);
	const [along, across] = [spot.s - s, spot.d - d];
	const away = Math.hypot(along, across);
	const turned = Math.abs(Math.sin(car.heading - route.at(spot.s).heading));
	const [far, wide, askew] = [
		Math.abs(along) > FITS.along,
		Math.abs(across) > FITS.across,
		turned > Math.sin(FITS.turned)
	];
	const inside = !far && !wide && !askew;
	if (inside || away > CLOSE || car.pace > 0.6) return { away, inside };
	const misses = far
		? along > 0
			? 'further'
			: 'back'
		: wide
			? across > 0
				? 'left'
				: 'right'
			: 'straighter';
	return { away, inside, misses };
}
