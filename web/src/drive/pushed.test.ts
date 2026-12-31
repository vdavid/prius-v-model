/** Who comes up behind a car that's far too slow: a few, and never a crowd. A crowd once made the drive three pictures a second, until a reload. */
import { expect, test, vi } from 'vitest';
import { Game } from './game';
import { Outing } from './outing';

vi.setConfig({ testTimeout: 120_000 });
const STEP = 1 / 120;
/** Rolls along the country road at that speed and that far to the left of its middle, held there, for so many seconds. */
function crawl(d: number, kmh: number, seconds: number) {
	const game = new Game(5, 'there');
	const outing = new Outing(game.route!, game.car);
	game.outing = outing;
	const { major } = game.route!;
	const from = major.from + 160;
	game.skip(from);
	game.phase = 'driving';
	let most = 0;
	let trails = 0;
	for (let t = 0; t < seconds; t += STEP) {
		// The car is put there anew each time, so only the others' rules count.
		const s = from + (kmh / 3.6) * t;
		if (s > major.to - 300) break;
		const { x, z, heading } = game.road.place(s, d);
		game.car.place(x, game.under(x, z).y, z, heading, kmh / 3.6, 0);
		[game.s, game.d] = [s, d];
		game.step(STEP, { gas: 0.1, brake: 0, steer: 0 });
		most = Math.max(most, game.things.length);
		trails = Math.max(trails, game.things.filter((one) => one.trails).length);
		// A crowd takes ever longer to work out, so it needn't go on.
		if (trails > 60) break;
	}
	return { most, trails, held: outing.held };
}

for (const [name, d] of [
	['in its lane', -1.85],
	['over the middle', 0.4],
	['in the other lane', 1.85],
	['half in the snow', -4.2]
] as const)
	test(`slow ${name}, a few cars come up behind at most`, () => {
		const seen = crawl(d, 30, 60);
		expect(seen.held).toBeGreaterThan(5);
		expect(seen.trails).toBeGreaterThan(0);
		expect(seen.trails).toBeLessThan(4);
		expect(seen.most).toBeLessThan(40);
	});
