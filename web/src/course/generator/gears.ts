/** The power split's rule, for both languages. A test holds it against the car's own gears. */
import { COLORS } from '../../car/shaft-colors';
import { WHEEL_RPM } from '../../car/rpm';
import type { Figure, Values } from '../types';

/** Teeth of sun and ring, and turns of the ring for one of the wheels. */
export const [SUN, RING, ROAD] = [30, 78, 3.7037];
export const speedOf = ({ kmh, rpm }: Values) =>
	((SUN + RING) * rpm - RING * ROAD * WHEEL_RPM * kmh) / SUN;

interface Words {
	unit: string;
	still: string;
	backward: string;
	forward: string;
	held: string;
	road: string;
	engine: string;
	rpm: string;
	cases: [string, string, string, string];
	note: string;
}
export const figure = (words: Words): Figure => ({
	sliders: [
		{
			id: 'kmh',
			name: words.road,
			min: 0,
			max: 120,
			step: 5,
			start: 0,
			unit: 'km/h',
			color: COLORS.wheels
		},
		{
			id: 'rpm',
			name: words.engine,
			min: 0,
			max: 3000,
			step: 50,
			start: 1000,
			unit: words.rpm,
			color: COLORS.engine
		}
	],
	cases: [
		{ name: words.cases[0], values: { kmh: 50, rpm: 0 } },
		{ name: words.cases[1], values: { kmh: 0, rpm: 1000 } },
		{ name: words.cases[2], values: { kmh: 50, rpm: 1100 } },
		{ name: words.cases[3], values: { kmh: 90, rpm: 1800 } }
	],
	draw: () => import('./Gears.svelte'),
	read: (values) => {
		const value = speedOf(values);
		return {
			value,
			unit: words.unit,
			says:
				Math.abs(value) < 60
					? words.still
					: value < 0
						? words.backward
						: values.kmh
							? words.forward
							: words.held
		};
	},
	moves: true,
	note: words.note
});
