/** What there is to hear of a car, for its voice. */
import type { Driving } from '../driving';
import { FINAL, REDUCTION } from '../machines';
import { clamp } from '../random';
import type { Heard } from './voice';

/** What there is to hear, by what the drivetrain, the tires, and the brakes do. */
export function heardOf({ hybrid, corners, discs, pace }: Driving, inside: boolean): Heard {
	const { speeds, torques, lit } = hybrid;
	const round = 2 * Math.PI;
	const rolls = corners.reduce((sum, { load }) => sum + (load ? 0.25 : 0), 0);
	const mean = (what: (corner: Driving['corners'][number]) => number) =>
		corners.reduce((sum, one) => sum + (one.load ? what(one) : 0), 0) / 4;
	return {
		engine: speeds.engine / round,
		generator: speeds.generator / round,
		motor: (speeds.ring * REDUCTION) / round,
		wheels: speeds.ring / FINAL / round,
		load: clamp(torques.engine / 142, -1, 1),
		generates: clamp(Math.abs(torques.generator) / 40, 0, 1),
		drives: clamp(Math.abs(torques.motor) / 120, 0, 1),
		burns: lit ? 1 : 0,
		speed: rolls ? pace : pace * 0.4,
		snow: mean(({ under }) => under.white),
		loose: mean(({ under }) => under.loose),
		pads: Math.max(...discs.map(({ pressure }) => clamp(pressure / 1.5, 0, 1))),
		inside: inside ? 1 : 0
	};
}
