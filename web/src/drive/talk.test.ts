/** How much the kids say on the way home. `pnpm vitest run src/drive/talk --disable-console-intercept` prints it. */
import { expect, test } from 'vitest';
import { Game } from './game';
import { Outing } from './outing';
import { Pilot } from './pilot';
import { random } from './random';
import { Talk } from './talk';
import { T } from '../texts';

/** The script driver goes home, and somebody counts. */
function home(seed: number) {
	const game = new Game(seed, 'back');
	const outing = new Outing(game.route!, game.car);
	outing.leg = 'back';
	outing.start('back', game.route!, game.car);
	game.outing = outing;
	const pilot = new Pilot(100, 0.45);
	const talk = new Talk(random(seed));
	const said: number[] = [];
	const say = (t: number) => {
		if (talk.line && talk.line !== last) said.push(t);
		last = talk.line;
	};
	let last: Talk['line'];
	talk.say('in');
	say(0);
	for (let t = 0; t < 1200 && outing.stage === 'driving'; t += 1 / 120) {
		game.step(1 / 120, pilot.drive(game));
		talk.step(1 / 120, game);
		if (outing.stage === 'driving') say(t);
	}
	return { said, seconds: outing.seconds, last: talk.line?.text };
}

test('the kids say something now and then, and not all the time', { timeout: 240000 }, () => {
	const trips = (process.env.CI ? [5] : [1, 2, 3, 4, 5, 6]).map(home);
	const lines = trips.reduce((sum, { said }) => sum + said.length, 0) / trips.length;
	for (const { said, seconds, last } of trips) {
		// The word for getting home is on the last card, when nobody drives any more, so it doesn't count.
		expect(T.drive.kids.home.map(([, text]) => text)).toContain(last);
		console.log(
			`${said.length} lines in ${Math.round(seconds)} s:`,
			said.map(Math.round).join(', ')
		);
	}
	console.log(`${lines.toFixed(1)} lines a trip`);
	// It was 9.2 once, and David found that 30% too much.
	expect(lines).toBeGreaterThan(5);
	expect(lines).toBeLessThan(7.1);
});
