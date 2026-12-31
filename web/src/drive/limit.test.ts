/** The limit that the car shows changes at the signs, and nowhere else. */
import { expect, test, vi } from 'vitest';
import { Game } from './game';
import { allows, speeding } from './limit';
import { REAL } from './real';

vi.setConfig({ testTimeout: 120_000 });
/** Carries the car along the road at some speed, and gives each change of the shown limit with how far its front axle was from the next sign that says it. */
function along(game: Game, to: number) {
	const seen: { limit: number; off: number }[] = [];
	const passed = new Map<number, { s: number; limit: number }>();
	game.phase = 'driving';
	let shown = game.posted;
	for (let s = game.s; s < to; s += 0.4) {
		const { x, z, heading } = game.road.place(s, -game.road.lane(s));
		// On the motorway's level where the road is, which `under` finds from the height so far.
		game.car.place(x, game.road.at(s).y, z, heading, 24, 0);
		game.step(1 / 120, { gas: 0.1, brake: 0, steer: 0 });
		game.phase = 'driving';
		for (const { id, kind, s: at } of game.signs) {
			const limit = allows(kind);
			if (limit) passed.set(id, { s: at, limit });
		}
		if (game.posted === shown) continue;
		shown = game.posted;
		const front = game.s + REAL.wheelbase;
		const own = [...passed.values()].filter(({ limit }) => limit === shown);
		seen.push({
			limit: shown,
			off: Math.min(...own.map((one) => Math.abs(one.s - front)))
		});
	}
	return seen;
}

for (const leg of ['there', 'back'] as const)
	test(`on the way ${leg}, over ramps and the motorway, it changes at each sign`, () => {
		const game = new Game(5, leg);
		expect(game.posted).toBe(30);
		const seen = along(game, game.route!.goal.s - 30);
		const signs = game.route!.signs.flatMap(({ kind }) => allows(kind) ?? []);
		// The first one says what's shown already.
		expect(seen.map(({ limit }) => limit)).toEqual(
			[30, ...signs].filter((one, k, all) => k && one !== all[k - 1])
		);
		for (const { off } of seen) expect(off).toBeLessThan(0.6);
	});
test('at roadworks, 50 begins and ends where the signs stand', () => {
	let [slow, again] = [0, 0];
	for (const seed of [1, 2, 3, 4, 5]) {
		const game = new Game(seed);
		expect(game.posted).toBe(80);
		for (const { limit, off } of along(game, 4500)) {
			expect(off).toBeLessThan(0.6);
			if (limit === 50) slow++;
			else again++;
		}
	}
	expect(slow).toBeGreaterThan(2);
	expect(again).toBeGreaterThan(2);
});
test('on a side road, the last limit holds until its own sign', () => {
	const game = new Game(5, 'there');
	const { route } = game;
	const gate = route!.gates.find(({ kind }) => kind === 'arm')!;
	const [sin, cos] = [Math.sin(gate.heading), Math.cos(gate.heading)];
	game.skip(gate.home);
	game.phase = 'driving';
	const before = game.posted;
	for (let far = -3; far < 1 && !game.astray; far += 0.2) {
		game.car.place(gate.x + sin * far, gate.y, gate.z + cos * far, gate.heading, 10, 0);
		game.step(1 / 120, { gas: 0.1, brake: 0, steer: 0 });
	}
	expect(game.astray).toBe(true);
	expect(game.posted).toBe(before);
	const seen = along(game, game.s + 200);
	if (before === 80) expect(seen).toEqual([]);
	else {
		expect(seen.map(({ limit }) => limit)).toEqual([80]);
		expect(seen[0].off).toBeLessThan(0.6);
	}
	expect(game.posted).toBe(80);
});
test('after a crash, one goes on with the limit that holds there', () => {
	const game = new Game(5, 'there');
	game.skip(game.route!.village.from + 200);
	expect(game.posted).toBe(50);
});
test('it’s too fast by the number that’s shown', () => {
	expect(speeding(50.4, 50)).toBe(false);
	expect(speeding(50.6, 50)).toBe(true);
});
