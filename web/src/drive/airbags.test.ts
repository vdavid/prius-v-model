/** Which airbags open for which hit, by the owner's manual. */
import { T } from '../texts';
import { describe, expect, test } from 'vitest';
import { Airbags, opens } from './airbags';
import { Game } from './game';
import type { Hit } from './hits';

const hit = (kmh: number, from: number, more: Partial<Hit> = {}): Hit => {
	const turn = Math.abs(from);
	const side = turn < 0.8 ? 'front' : turn > 2.35 ? 'rear' : from > 0 ? 'left' : 'right';
	return {
		what: 'tree',
		time: 1,
		speed: kmh / 3.6,
		change: kmh / 3.6,
		from,
		side,
		hard: 0.5,
		along: 1.2,
		...more
	};
};
const FRONT = ['driver', 'passenger', 'knee'];
const STEP = 1 / 120;
const REST = { gas: 0, brake: 0, steer: 0 };

/** Lets the car roll into the first parked truck, from that far, with its nose turned by `turned`. */
function into(kmh: number, turned = 0) {
	for (let seed = 1; ; seed++) {
		const game = new Game(seed);
		game.phase = 'driving';
		for (let s = 100; s < 6000; s += 100) {
			const at = game.road.place(s, -1.9);
			game.car.place(at.x, at.y, at.z, at.heading);
			game.s = s;
			game.step(STEP, REST);
			const truck = game.things.find(({ kind }) => kind === 'truck');
			if (!truck || truck.s < game.s + 30) continue;
			const { x, y, z, heading } = game.road.place(
				truck.s - 13,
				// Its middle ahead of the truck, also when it stands across.
				truck.d - Math.sin(turned) * 1.2
			);
			const speed = kmh / 3.6;
			game.car.place(
				x,
				y,
				z,
				heading + turned,
				speed * Math.cos(turned),
				-speed * Math.sin(turned)
			);
			game.s = truck.s - 13;
			for (let t = 0; t < 14 && (game.phase as string) !== 'over'; t += STEP) game.step(STEP, REST);
			return game;
		}
	}
}

describe('airbags', () => {
	test('those in front open from 25 km/h into something that stands firm', () => {
		expect(opens(hit(22, 0))).toEqual([]);
		expect(opens(hit(27, 0))).toEqual(FRONT);
		expect(opens(hit(27, 0.3))).toEqual(FRONT);
		// The same from the corner is less of a stop.
		expect(opens(hit(27, 0.7))).toEqual([]);
	});
	test('those beside open on the side that was hit, and only into the cabin', () => {
		expect(opens(hit(16, Math.PI / 2))).toEqual(['side', 'curtain']);
		expect(opens(hit(16, -Math.PI / 2))).toEqual(['side-right', 'curtain-right']);
		expect(opens(hit(9, Math.PI / 2))).toEqual([]);
		expect(opens(hit(16, Math.PI / 2, { along: 3.2 }))).toEqual([]);
	});
	test('none from behind, however hard', () => {
		expect(opens(hit(90, Math.PI))).toEqual([]);
		expect(opens(hit(60, -2.6))).toEqual([]);
	});
	test('the ground opens those beside when the car falls on its side with some speed, and never those in front', () => {
		const roll = { what: 'roll', along: undefined };
		expect(opens(hit(14.4, -Math.PI / 2, roll))).toEqual(['side-right', 'curtain-right']);
		expect(opens(hit(4, -Math.PI / 2, roll))).toEqual([]);
	});
	test('each opens once, and the words fit', () => {
		const bags = new Airbags();
		expect(bags.words).toBeUndefined();
		bags.feel(hit(10, 0));
		expect(bags.words).toMatchObject({ opened: false, text: T.drive.airbags.none });
		expect(bags.words?.fact).toMatch(/10\skm\/h/);
		bags.feel(hit(50, 0, { time: 2 }));
		bags.feel(hit(50, 0, { time: 3 }));
		expect([...bags.open.values()]).toEqual([2, 2, 2]);
		expect(bags.words?.text).toMatch(/50\skm\/h/);
		bags.feel(hit(40, Math.PI / 2, { time: 4 }));
		expect(bags.open.size).toBe(5);
	});
	test('in the game: a parked truck at 50, at 15, and with the side ahead', () => {
		const fast = into(50);
		expect([...fast.airbags.open.keys()]).toEqual(FRONT);
		expect(fast.phase).toBe('over');
		expect(into(15).airbags.open.size).toBe(0);
		const beside = into(50, Math.PI / 2);
		expect([...beside.airbags.open.keys()]).toEqual(['side-right', 'curtain-right']);
	});
	test('a puncture opens none, and a new drive has them all folded', () => {
		const game = new Game(1);
		game.phase = 'driving';
		game.punctures.puncture(0, 'hedgehog');
		for (let t = 0; t < 3; t += STEP) game.step(STEP, REST);
		expect(game.airbags.open.size).toBe(0);
		expect(game.airbags.words).toBeUndefined();
		expect(new Game(1).airbags.open.size).toBe(0);
	});
});
