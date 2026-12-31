/** What people and luggage do to the car, and how the tailgate moves by itself. Weights and forces come from the project's balance test. */
import type { BalanceFound, SpringFound } from './types';

const G = 9.81;
/** Half of the way between the axles, in meters: frame/points.json. */
export const AXLE = 1.39;

export interface Load {
	kg: number;
	/** The middle of its weight in meters: left, up, front. */
	at: [number, number, number];
}
export interface Stand {
	kg: number;
	/** On each axle, in kg. */
	front: number;
	rear: number;
	middle: [number, number, number];
	/** How far the body sinks at each axle, in mm. */
	sinks: { front: number; rear: number };
	/** Whatever carries more than it may, and by how many kg. */
	over: Partial<Record<'car' | 'front' | 'rear', number>>;
}

/** How far a wheel moves when its axle carries `kg` more. Two springs share it. */
const sink = ({ rate: [soft, stiff], lever }: SpringFound, kg: number) =>
	((kg / 2) * G * lever * lever) / ((soft + stiff) / 2);

export function stand(car: BalanceFound, loads: Load[]): Stand {
	const curb = (car.curb[0] + car.curb[1]) / 2;
	const share = (car.front[0] + car.front[1]) / 2;
	const all: Load[] = [
		{ kg: curb, at: [0, car.high / 1000, (2 * share - 1) * AXLE] },
		...loads.filter(({ kg }) => kg > 0)
	];
	const kg = all.reduce((sum, one) => sum + one.kg, 0);
	const middle = [0, 1, 2].map(
		(k) => all.reduce((sum, one) => sum + one.kg * one.at[k], 0) / kg
	) as Stand['middle'];
	const front = (kg * (middle[2] + AXLE)) / (2 * AXLE);
	const rear = kg - front;
	const over: Stand['over'] = {};
	if (kg > car.most) over.car = Math.round(kg - car.most);
	for (const [name, on] of [
		['front', front],
		['rear', rear]
	] as const)
		if (on > car.axle) over[name] = Math.round(on - car.axle);
	return {
		kg,
		front,
		rear,
		middle,
		sinks: {
			front: sink(car.springs.front, front - curb * share),
			rear: sink(car.springs.rear, rear - curb * (1 - share))
		},
		over
	};
}

/** What it needs to stay up, and what its two struts give, in Nm, at `angle` degrees. */
export function gate(
	{ steps }: BalanceFound['gate'],
	angle: number
): { needs: number; gives: number } {
	const k = Math.min(
		Math.max(
			steps.findIndex(([at]) => at >= angle),
			1
		),
		steps.length - 1
	);
	const [a, b] = [steps[k - 1], steps[k]];
	const t = Math.min(Math.max((angle - a[0]) / (b[0] - a[0]), 0), 1);
	return { needs: a[1] + (b[1] - a[1]) * t, gives: a[2] + (b[2] - a[2]) * t };
}
/** One step of a tailgate that nobody holds. `speed` in degrees per second. A strut's oil slows it down, which is a guess. */
export function swing(
	car: BalanceFound['gate'],
	{ angle, speed }: { angle: number; speed: number },
	seconds: number
) {
	const top = car.steps.at(-1)![0];
	const { needs, gives } = gate(car, angle);
	// As a plate of a meter that hangs on its edge.
	const heavy = (car.kg * 1) / 3;
	const brake = 14 * ((speed * Math.PI) / 180);
	const next = speed + (((gives - needs - brake) / heavy) * 180 * seconds) / Math.PI;
	const to = angle + next * seconds;
	return to <= 0
		? { angle: 0, speed: 0 }
		: to >= top
			? { angle: top, speed: 0 }
			: { angle: to, speed: next };
}
