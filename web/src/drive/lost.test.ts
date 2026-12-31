/** The way back onto the road, from beside it. */
import { expect, test } from 'vitest';
import type { Input } from './driving';
import { Game } from './game';
import { Pilot } from './pilot';

const STEP = 1 / 120;
const still: Input = { gas: 0, brake: 0, steer: 0 };
const run = (game: Game, seconds: number, input: Input = still) => {
	for (let t = 0; t < seconds; t += STEP) game.step(STEP, input);
};
/** Puts the car beside the road, standing. */
function beside(game: Game, s: number, d: number, turned = 0) {
	const { x, z, heading } = game.road.place(s, d);
	game.phase = 'driving';
	[game.s, game.d] = [s, d];
	game.car.place(x, game.under(x, z).y, z, heading + turned);
}

test('it’s there after two seconds in the snow, and not before, nor on the road', () => {
	const game = new Game(5);
	beside(game, 300, -7);
	run(game, 1.5);
	expect(game.lost).toBe(false);
	run(game, 1);
	expect(game.lost).toBe(true);
	beside(game, 300, -1.85);
	run(game, 4);
	expect(game.lost).toBe(false);
});
test('it sets the car into its lane, facing along it, standing, and what was burned stays', () => {
	const game = new Game(5);
	beside(game, 300, -5, 0.2);
	run(game, 3);
	const { liters } = game.trip;
	expect(game.back()).toBe(true);
	expect(game.trip.liters).toBe(liters);
	expect(game.lost).toBe(false);
	run(game, 1);
	const { car, road, s, d } = game;
	expect(d).toBeCloseTo(-road.lane(s), 1);
	expect(Math.cos(car.heading - road.at(s).heading)).toBeGreaterThan(0.999);
	expect(car.pace).toBeLessThan(0.3);
	expect(game.end).toBeUndefined();
});
test('it works all along both legs, and one can drive on from there', { timeout: 60000 }, () => {
	for (const leg of ['there', 'back'] as const)
		for (let s = 5; s < new Game(5, leg).route!.goal.s; s += 370) {
			const game = new Game(5, leg);
			game.phase = 'driving';
			// First there, so that others are around it.
			game.skip(Math.max(s, 8));
			run(game, 3);
			game.back();
			const from = game.s;
			const pilot = new Pilot();
			for (let t = 0; t < 8; t += STEP) game.step(STEP, pilot.drive(game));
			expect(game.end, `${leg} ${s}`).toBeUndefined();
			expect(game.lost).toBe(false);
			expect(game.s).toBeGreaterThan(from);
		}
});
test('not in front of somebody', () => {
	const game = new Game(5, 'there');
	const { from } = game.route!.motorway;
	beside(game, from + 300, -20);
	const { s } = game;
	const lane = -game.road.lane(s);
	const other = game.add('car', s - 25, lane, { speed: 26, wish: 26, main: true });
	game.back();
	expect(game.things).toContain(other);
	expect(Math.abs(game.s - s)).toBeGreaterThan(30);
});
