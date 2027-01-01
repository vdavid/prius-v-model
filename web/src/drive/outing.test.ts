/**
 * The trip on petrol, by scripts, against real cars of this model: owners' winter tanks have 6 to 8 l/100 km, and a trip like this one is short and
 * cold. Calm has to land near a good real one, a heavy foot clearly above, and no trick below honest driving.
 * The numbers show with `pnpm vitest run src/drive/outing --disable-console-intercept`.
 */
import { describe, expect, test } from 'vitest';
import { Driving } from './driving';
import { Game } from './game';
import { worth } from './ledger';
import { ideal, Outing, REALLY, WAY, type Leg } from './outing';
import { Pilot } from './pilot';
import { Route } from './route';
import { TUNE } from './tune';

const STEP = 1 / 60;
const SHORT = !!process.env.CI;
const LEGS: Leg[] = ['there', 'back'];
interface How {
	/** Of the limit. */
	share: number;
	most?: number;
	gas: number;
	/** How hard it slows down, in m/s². */
	slows: number;
}
/** Along the whole trip with its hills, bends, and limits, but as if it were straight, and alone on the road. */
function alone({ share, most = 999, gas: foot, slows }: How) {
	let outing: Outing | undefined;
	let before: Driving | undefined;
	for (const leg of LEGS) {
		const way = new Route(5, leg);
		const car = new Driving();
		if (!outing) {
			car.hybrid.warm = 0.5;
			outing = new Outing(way, car);
		} else {
			outing.leg = leg;
			outing.board(car, before!.hybrid);
			outing.start(leg, way, car);
		}
		const { s: from } = way.start;
		const end = way.goal.s;
		const land = (_: number, z: number) => ({
			y: way.at(z).y,
			dx: 0,
			dz: (way.at(z + 1).y - way.at(z - 1).y) / 2,
			grip: TUNE.grip.tarmac,
			white: 0,
			loose: 0
		});
		car.place(0, way.at(from).y, from, 0);
		const bend = slows > 3 ? 4 : 2.2;
		const may = (s: number) =>
			Math.min(
				Math.min(way.limit(s) * share, most) / 3.6,
				Math.sqrt(bend / Math.max(Math.abs(way.at(s).curve), 1e-5))
			);
		let burnt = car.hybrid.fuel;
		for (let t = 0; t < 1800 && outing.stage === 'driving'; t += STEP) {
			const s = car.z;
			let goal = Math.sqrt(2 * slows * Math.max(end - s, 0));
			for (let a = 0; a < 260 && s + a < end; a += 6)
				goal = Math.min(goal, Math.sqrt(may(s + a) ** 2 + 2 * slows * a));
			const more = goal - car.speed;
			const ends = end - s < 0.4;
			const gas = ends ? 0 : Math.min(Math.max(more * 0.5, 0), foot);
			const brake = ends ? 1 : more < -0.3 && car.speed > 0.05 ? Math.min(-more * 0.4, 1) : 0;
			car.step(STEP, { gas, brake, steer: 0 }, land);
			const arrived = ends && car.pace < 0.1;
			const now = { speed: car.speed, s: car.z, y: car.y, arrived, waits: false };
			outing.step(STEP, car.hybrid.fuel - burnt, now);
			burnt = car.hybrid.fuel;
		}
		before = car;
	}
	return outing!;
}
/** The script driver in the game itself, with traffic, snow, and corners. */
function played(most: number, ease: number, foot: number, crashes = false) {
	let game = new Game(5, 'there');
	const outing = new Outing(game.route!, game.car);
	game.outing = outing;
	for (const leg of LEGS) {
		if (leg === 'back') {
			const { hybrid } = game.car;
			game = new Game(5, leg);
			outing.leg = leg;
			outing.board(game.car, hybrid);
			outing.start(leg, game.route!, game.car);
			game.outing = outing;
		}
		let pilot = new Pilot(most, ease);
		for (let t = 0; t < 1200 && outing.stage === 'driving'; t += STEP) {
			const input = pilot.drive(game);
			game.step(STEP, { ...input, gas: Math.min(input.gas, foot) });
			if (crashes && leg === 'there' && game.s > 1500) {
				crashes = false;
				const { liters } = outing.ledger;
				const { hybrid } = game.car;
				const { resumes } = outing;
				outing.crash(game.car.speed);
				expect(resumes).toBeLessThan(1500);
				expect(resumes).toBeGreaterThan(500);
				game = new Game(6, leg);
				game.skip(resumes);
				outing.board(game.car, hybrid);
				game.outing = outing;
				pilot = new Pilot(most, ease);
				expect(outing.ledger.liters).toBe(liters);
			}
		}
		expect(game.end).toBeUndefined();
	}
	return outing;
}
const says = (name: string, { all, score, late }: Outing) =>
	console.log(
		`${name}: ${all!.per100.toFixed(1)} l/100 km, ${all!.liters.toFixed(2)} l, ${Math.round(all!.seconds)} s, ${score} points${late ? ', late' : ''}`,
		Object.entries(all!.shares)
			.map(([share, one]) => `${share} ${(one * 1000).toFixed(0)} ml`)
			.join(', ')
	);

describe('the trip', { timeout: 240000 }, () => {
	test('calm is near a good real one, hard is clearly worse, and crawling doesn’t pay', () => {
		const calm = alone({ share: 0.97, gas: 0.3, slows: 0.9 });
		const average = alone({ share: 1.05, gas: 0.5, slows: 2 });
		const hard = alone({ share: 1.25, gas: 1, slows: 5 });
		const crawl = alone({ share: 1, most: 20, gas: 0.35, slows: 0.9 });
		const slow = alone({ share: 1, most: 45, gas: 0.35, slows: 0.9 });
		Object.entries({ calm, average, hard, crawl, slow }).forEach(([name, one]) => says(name, one));
		const [a, b, c, d] = [calm, average, hard, crawl].map((one) => one.all!.per100);
		expect(a).toBeGreaterThan(5);
		expect(a).toBeLessThan(6.2);
		expect(b).toBeGreaterThan(a + 0.2);
		expect(c).toBeGreaterThan(a * 1.25);
		// It's close, since the engine doesn't run only to heat once its water has 40 °C.
		expect(d).toBeGreaterThan(a);
		for (const other of [average, hard, crawl, slow]) expect(other.score).toBeLessThan(calm.score);
		expect([calm, average, hard].some(({ late }) => late)).toBe(false);
		expect(crawl.late).toBe(true);
	});
	test('all petrol is accounted for, heating is small, and what goes up comes down', () => {
		const { all, done, tips } = alone({ share: 1, gas: 0.6, slows: 2.5 });
		const { shares, liters } = all!;
		expect(Object.values(shares).reduce((sum, one) => sum + one, 0)).toBeCloseTo(liters, 6);
		expect(shares.heat).toBeGreaterThan(0);
		expect(shares.heat).toBeLessThan(liters * 0.1);
		expect(Math.abs(shares.climbs)).toBeLessThan(0.01);
		expect(done.there!.shares.cold).toBeGreaterThan(done.back!.shares.cold * 3);
		expect(tips).toHaveLength(2);
	});
	test('a battery that comes home empty counts, and one charged on purpose doesn’t pay', () => {
		expect(worth(-0.2)).toBeLessThan(-0.05);
		expect(worth(0.2)).toBeLessThan(-worth(-0.2));
	});
	test('in the game, with traffic and a crash on the way', () => {
		const calm = played(100, 0.45, 0.35);
		says('calm, in traffic', calm);
		expect(calm.all!.per100).toBeGreaterThan(5.2);
		expect(calm.all!.per100).toBeLessThan(REALLY.usual);
		expect(calm.score).toBeGreaterThan(WAY + 25);
		expect(calm.late).toBe(false);
		if (SHORT) return;
		const crashed = played(105, 1.4, 0.8, true);
		says('usual, in traffic, with a crash', crashed);
		expect(crashed.crashes).toBe(1);
		expect(crashed.all!.liters).toBeGreaterThan(calm.all!.liters);
	});
	test('the preschool closes at a whole minute that driving at the limits makes easily', () => {
		const way = new Route(5, 'there');
		const outing = new Outing(way, new Driving());
		outing.open(17);
		expect((outing.closes + 17) % 60).toBeCloseTo(0);
		expect(outing.closes).toBeGreaterThan(ideal(way, 0) + 180);
		expect(outing.left).toBeLessThan(outing.closes - 120);
	});
});
