/** The washers' jets as a few dozen arcs, worked out once: for where the water lands, and for a picture that needs no drops of its own. */
import { heightOn, SPREAD } from './spray';
import type { Glass, Jet } from './washers';

export interface Arc {
	/** Meters, and meters a second. */
	from: [number, number, number];
	speed: [number, number, number];
	/** Seconds until it meets the glass, and where, as a place among the glass' cells. */
	lasts: number;
	cell: number;
}
/** `random` gives 0 to 1. Those that miss the glass are left out. */
export function arcsOf(
	{ from, way }: Jet,
	speed: number,
	glass: Glass,
	kind: 'front' | 'rear',
	count: number,
	random: () => number
): Arc[] {
	const flat = Math.hypot(way[0], way[2]) || 1;
	const across = [-way[2] / flat, 0, way[0] / flat];
	const up = [
		across[1] * way[2] - across[2] * way[1],
		across[2] * way[0] - across[0] * way[2],
		across[0] * way[1] - across[1] * way[0]
	];
	const [wide, tall] = SPREAD[kind].map((deg) => (deg * Math.PI) / 180);
	return Array.from({ length: count }, (_, k) => {
		// Evenly across, so that few of them fill the whole fan.
		const turn = ((2 * (k + random())) / count - 1) * wide;
		const tilt = (random() * 2 - 1) * tall;
		const fast = speed * (0.94 + random() * 0.12);
		const v = way.map(
			(part, j) =>
				(part * Math.cos(turn) * Math.cos(tilt) +
					across[j] * Math.sin(turn) +
					up[j] * Math.sin(tilt)) *
				fast
		) as Arc['speed'];
		const start = from.map((mm) => mm / 1000) as Arc['from'];
		for (let t = 0; t < 1.2; t += 0.002) {
			const [x, z] = [start[0] + v[0] * t, start[2] + v[2] * t].map((m) => m * 1000);
			const high = heightOn(glass, x, z);
			const y = (start[1] + v[1] * t - 4.905 * t * t) * 1000;
			if (high === undefined || y > high || y < high - 80) continue;
			const cell =
				Math.round((x - glass.x) / glass.step) +
				glass.n[0] * Math.round((z - glass.z) / glass.step);
			return { from: start, speed: v, lasts: t, cell };
		}
	}).filter((one): one is Arc => !!one);
}
