/**
 * A car let loose: from many places on both ways and on the endless road, in all directions, and at several speeds, for a minute each. Whatever it
 * drives into, it stays on the ground, and comes to rest at some point. `WILD=400 pnpm vitest run src/drive/wild` takes more of them.
 */
import { expect, test } from 'vitest';
import { Game, type Phase } from './game';
import { hash, mix } from './random';
import { Route, type Leg } from './route';

const STEP = 1 / 120;
const MANY = Number(process.env.WILD) || (process.env.CI ? 6 : 24);
const LEGS: (Leg | undefined)[] = ['there', 'back', undefined];

interface Start {
	leg?: Leg;
	s: number;
	d: number;
	/** m/s, and radians to the left of the road's way. */
	speed: number;
	turned: number;
	steer: number;
	/** On the motorway's level, where our road is above it. */
	low?: boolean;
}
/** Says what went wrong, or nothing. */
export function loose({ leg, s, d, speed, turned, steer, low }: Start, seconds = 60) {
	const game = new Game(1, leg);
	const { car } = game;
	const wide = Math.min(game.road.half(s) - 1, 4);
	if (Math.abs(d) < 5) d = Math.max(Math.min(d, wide), -wide);
	const { x, z, heading } = game.road.place(s, d);
	game.phase = 'driving';
	[game.s, game.d] = [s, d];
	const y = low ? game.route!.low(s) : game.under(x, z).y;
	car.place(x, y, z, heading + turned, speed);
	let [flies, spins, sunk] = [0, 0, 0];
	for (let t = 0; t < seconds; t += STEP) {
		if ((game.phase as Phase) === 'over') return;
		game.step(STEP, { gas: car.speed < speed ? 0.5 : 0, brake: 0, steer });
		const at = `after ${t.toFixed(1)} s at ${game.s.toFixed(0)}, ${game.d.toFixed(1)}`;
		if (![car.x, car.y, car.z, car.speed, car.heading, car.turns].every(Number.isFinite))
			return `NaN ${at}`;
		// Its middle, since an end of it goes up higher when it tips over. At 120 km/h into a ditch or a tree it may jump, as real ones do.
		const { pose } = car;
		const up = pose.y - game.under(pose.x, pose.z).y;
		flies = up > (car.upright > 0.5 ? 1 : 2.2) ? flies + STEP : 0;
		sunk = up < -1 && car.upright > 0.5 ? sunk + STEP : 0;
		spins = Math.abs(car.turns) > 3 ? spins + STEP : 0;
		if (flies > 1.6 || up > 5) return `flies ${up.toFixed(1)} m high ${at}`;
		if (sunk > 0.3 || up < -3) return `is ${(-up).toFixed(1)} m below the ground ${at}`;
		if (spins > 3) return `spins ${at}`;
		if (car.pace > Math.max(speed, 5) + 9) return `goes ${car.pace.toFixed(0)} m/s ${at}`;
	}
}
const check = (starts: Start[]) =>
	expect(
		starts.flatMap((one) => {
			const what = loose(one);
			return what ? [`${JSON.stringify(one)}: ${what}`] : [];
		})
	).toEqual([]);

test('a car let loose anywhere stays on the ground', { timeout: 6e6 }, () => {
	const roads = LEGS.map((leg) => (leg ? new Route(1, leg).long : 3000));
	check(
		Array.from({ length: MANY }, (_, k): Start => {
			const of = (n: number) => hash(k, n, 77);
			const which = k % 3;
			return {
				leg: LEGS[which],
				s: Math.round(mix(5, roads[which] - 5, of(1))),
				d: Math.round(mix(-4, 4, of(2))),
				speed: [6, 14, 24, 33][Math.floor(of(3) * 4)],
				turned: +mix(-3.14, 3.14, of(4)).toFixed(2),
				steer: of(5) < 0.6 ? 0 : +mix(-0.4, 0.4, of(6)).toFixed(2)
			};
		})
	);
});

test(
	'and so it does at tunnels, ramps, the bridge, side roads, and both ends',
	{ timeout: 6e6 },
	() => {
		const starts: Start[] = [];
		for (const leg of process.env.CI ? (['there'] as const) : (['there', 'back'] as const)) {
			const { motorway, bridge, arms, long } = new Route(1, leg);
			for (const speed of process.env.WILD ? [8, 18, 28] : [leg === 'there' ? 28 : 9]) {
				// Into both tunnels, on each lane, on the shoulder, and askew into their walls.
				for (const d of [-7.6, -2.75, 6.25])
					for (const askew of [0, 0.25]) {
						starts.push({ leg, s: motorway.to - 40, d, speed, turned: askew, steer: 0 });
						starts.push({
							leg,
							s: motorway.from + 40,
							d,
							speed,
							turned: Math.PI + askew,
							steer: 0
						});
					}
				// Over the tunnel's top, toward its edge.
				starts.push({ leg, s: motorway.from - 100, d: 0, speed, turned: 0, steer: 0 });
				starts.push({ leg, s: motorway.from - 30, d: -11, speed, turned: 0.5, steer: 0 });
				starts.push({ leg, s: bridge.from - 40, d: 0, speed, turned: 0.3, steer: 0 });
				starts.push({ leg, s: bridge.from - 30, d: -12, speed, turned: 0, steer: 0 });
				for (const { s } of arms)
					starts.push({ leg, s: Math.max(s - 6, 4), d: -1.5, speed, turned: 0, steer: 0 });
				starts.push({ leg, s: long - 30, d: 0, speed, turned: 0, steer: 0 });
				starts.push({ leg, s: 30, d: 0, speed, turned: Math.PI, steer: 0 });
			}
		}
		check(starts);
	}
);
