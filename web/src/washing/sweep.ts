/** When in a wiper's round its blades pass each place of the glass. Worked out once, so that later a sweep is a look into this list. */
import type { Swipe } from './spray';
import type { Glass } from './washers';

/** Places of the round, 0 to 1: the first and the last time that a blade passes. 9 is never. */
export interface Sweep {
	first: Float32Array;
	last: Float32Array;
}
const NEVER = 9;
const side = ([ax, az, bx, bz]: Swipe['now'], x: number, z: number) =>
	(bx - ax) * (z - az) - (bz - az) * (x - ax);

/** Collects the blades' steps of one round. */
export class Sweeper {
	readonly sweep: Sweep;
	readonly #glass: Glass;
	constructor(glass: Glass) {
		this.#glass = glass;
		const make = () => new Float32Array(glass.y.length).fill(NEVER);
		this.sweep = { first: make(), last: make() };
	}
	/** They went that way and got to `at`, 0 to 1. */
	add(swipes: Swipe[], at: number) {
		const { x: x0, z: z0, step, n, y } = this.#glass;
		const { first, last } = this.sweep;
		for (const { before, now } of swipes) {
			const xs = [before[0], before[2], now[0], now[2]];
			const zs = [before[1], before[3], now[1], now[3]];
			const [i0, j0] = [
				Math.max(Math.floor((Math.min(...xs) - x0) / step), 0),
				Math.max(Math.floor((Math.min(...zs) - z0) / step), 0)
			];
			const [i1, j1] = [
				Math.min(Math.ceil((Math.max(...xs) - x0) / step), n[0] - 1),
				Math.min(Math.ceil((Math.max(...zs) - z0) / step), n[1] - 1)
			];
			const [ax, az, bx, bz] = now;
			const [dx, dz] = [bx - ax, bz - az];
			const long = dx * dx + dz * dz || 1;
			for (let j = j0; j <= j1; j++)
				for (let i = i0; i <= i1; i++) {
					const k = i + n[0] * j;
					if (y[k] < 0) continue;
					const [x, z] = [x0 + i * step, z0 + j * step];
					if (side(before, x, z) * side(now, x, z) > 0) continue;
					const t = ((x - ax) * dx + (z - az) * dz) / long;
					if (t < -0.02 || t > 1.02) continue;
					if (first[k] === NEVER) first[k] = at;
					last[k] = at;
				}
		}
	}
}
