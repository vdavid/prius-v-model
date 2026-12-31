/**
 * The police: they come toward you like anyone else, stand in a lay-by and measure speed, pass with blue lights on, or stop you for a word. Only
 * what they do is here. `things.ts` draws them.
 */
import type { Game, Thing } from './game';
import { pocketAt } from './land';
import { clamp, mix, random, toward } from './random';

/** What the page tells about them, with how fast it was and how fast it may be. */
export interface Word {
	/** `pass`: make room. `stop`: pull over. `talk`: you've stopped. `gone`: they had to go. */
	what: 'pass' | 'stop' | 'talk' | 'gone';
	kmh: number;
	limit: number;
}
/** Over the limit by that much gets their attention, in km/h. */
const OVER = 15;
/** They stay that far behind, from middle to middle. */
const BEHIND = 13;
/** After that many seconds of not stopping, they let it be. */
const PATIENCE = 80;

type Doing = 'rush' | 'pass' | 'away' | 'chase' | 'talk';

export class Patrol {
	word?: Word;
	readonly #game: Game;
	readonly #next: () => number;
	/** The one with something to do. */
	#one?: Thing;
	/** Seconds in this state. */
	#since = 0;
	#state: Doing = 'rush';
	#rush: number;
	/** The fastest they've measured at the place where they stand. */
	#seen = { s: -1, kmh: 0 };

	constructor(game: Game, seed: number) {
		this.#game = game;
		this.#next = random(seed ^ 0x1f83d9ab);
		this.#rush = mix(1100, 1900, this.#next());
	}
	/** How far away a siren is. It's quiet once somebody has stopped. */
	get siren() {
		if (!this.#one || this.#state === 'talk') return Infinity;
		return Math.abs(this.#one.s - this.#game.s);
	}
	/** They need the other lane, so nobody new should come there. */
	get busy() {
		return !!this.#one && this.#state !== 'talk' && this.#state !== 'away';
	}
	/** Moves the one with something to do. All others move as traffic does. */
	owns(thing: Thing) {
		return thing === this.#one;
	}

	#go(state: Doing) {
		this.#state = state;
		this.#since = 0;
	}
	step(dt: number) {
		const { s, car, things } = this.#game;
		if (this.#one && !things.includes(this.#one)) this.#one = undefined;
		this.#since += dt;
		if (!this.#one) {
			if (this.word?.what !== 'gone' || this.#since > 5) this.word = undefined;
			this.#measure();
			if (!this.#one && s > this.#rush && car.kmh > 35 && this.#open(s)) this.#hurry();
			return;
		}
		this.#act(this.#one, dt);
	}
	/** Somebody stands in a lay-by with a laser. */
	#measure() {
		const { s, car, things } = this.#game;
		const post = things.find((one) => one.kind === 'police' && !one.wish && !one.blue && one.d);
		if (!post || post.s < s - 40 || post.s > s + 90) return;
		if (this.#seen.s !== post.s) this.#seen = { s: post.s, kmh: 0 };
		this.#seen.kmh = Math.max(this.#seen.kmh, car.kmh);
		if (s < post.s + 12 || this.#seen.kmh < 0) return;
		const { kmh } = this.#seen;
		this.#seen.kmh = -1;
		const limit = this.#game.limit(post.s);
		if (kmh < limit + OVER || this.#next() < 0.15) return;
		post.blue = true;
		this.#one = post;
		this.word = { what: 'stop', kmh: Math.round(kmh), limit };
		this.#go('chase');
	}
	/** Whether there's room for one that passes: on a route, only between its places. */
	#open(s: number) {
		const { road } = this.#game;
		return [-170, 0, 250, 500].every((on) => road.wild(s + on));
	}
	/** One comes from behind, on the way to somewhere else. */
	#hurry() {
		const { s, car, road } = this.#game;
		this.#rush = s + mix(2600, 5200, this.#next());
		const near = pocketAt(this.#game.road, Math.floor(s / 1500));
		if (near && Math.abs(near.s - s) < 500) return;
		const speed = car.speed + 14;
		this.#one = this.#game.add('police', s - 170, -road.lane(s - 170), {
			speed,
			wish: 40,
			blue: true
		});
		this.#go('rush');
	}

	#act(one: Thing, dt: number) {
		const { s, d, car, things, road } = this.#game;
		const gap = s - one.s;
		const beside = Math.abs(one.d - d) < 2.15;
		const side = road.lane(one.s);
		let lane = -side;
		let goal = car.speed;
		const follow = () => clamp(car.speed + (gap - BEHIND) * 0.45, 0, Math.max(car.speed + 16, 14));
		switch (this.#state) {
			case 'rush': {
				goal = follow();
				if (gap < 70) this.word = { what: 'pass', kmh: 0, limit: 0 };
				if (gap < 40) {
					const clear = things.every(
						(other) =>
							other === one ||
							Math.abs(other.d) > 5.5 ||
							other.s < one.s - 5 ||
							other.s - s > (other.wish < 0 ? 270 : other.kind === 'elk' ? 100 : 190)
					);
					const straight = [0, 40, 80].every((on) => Math.abs(road.at(s + on).curve) < 1 / 220);
					const room = d < -2.15 || car.kmh < 45 || (d < -0.9 && this.#since > 14);
					if (clear && room && straight) this.#go('pass');
				}
				break;
			}
			case 'pass':
				lane = side;
				goal = one.d > 0.9 ? Math.max(car.speed + 10, 17) : follow();
				// Somebody pulled out: back behind them.
				if (gap > 6 && d > -0.5) this.#go('rush');
				if (gap < 0) this.word = undefined;
				if (gap < -24) {
					this.#go('away');
				}
				break;
			case 'away':
				goal = 39;
				if (
					things.some(
						(other) =>
							other !== one &&
							other.wish >= 0 &&
							Math.abs(other.d + side) < 2.6 &&
							other.s > one.s - 12 &&
							other.s < one.s + 75
					)
				)
					lane = side;
				break;
			case 'chase':
				goal = gap < 0 ? 0 : follow();
				if (car.speed < 0.4 && gap < BEHIND + 6 && one.speed < 0.6 && this.word) {
					this.word = { ...this.word, what: 'talk' };
					this.#go('talk');
				} else if (this.#since > PATIENCE) {
					this.word = { what: 'gone', kmh: 0, limit: 0 };
					this.#leave(one);
					return;
				}
				break;
			case 'talk':
				goal = 0;
				if (this.#since > 9 || (this.#since > 2.5 && car.speed > 1.5)) {
					this.word = undefined;
					this.#leave(one);
					return;
				}
		}
		// Whatever is in the way counts more than the hurry.
		const room = this.#game.room(one, 1);
		if (this.#state !== 'chase') goal = Math.min(goal, Math.sqrt(Math.max(2 * 5 * (room - 7), 0)));
		goal = Math.min(goal, Math.sqrt(5 / Math.max(Math.abs(road.at(one.s + 15).curve), 1e-4)));
		one.speed = toward(one.speed, Math.max(goal, 0), dt * (goal < one.speed ? 7.5 : 4.2));
		const was = one.d;
		one.d = toward(one.d, lane, dt * Math.min(2.4, one.speed * 0.3));
		one.turn = Math.atan2(one.d - was, Math.max(one.speed, 1) * dt);
		one.brakes = goal < one.speed - 0.6 || one.speed < 0.1;
		one.s += one.speed * dt;
		// Never into the one they follow.
		if (beside && gap > 0 && one.s > s - 8.5) {
			one.s = Math.max(one.s - one.speed * dt, s - 8.5 < one.s ? one.s - 6 * dt : s - 8.5);
			one.speed = Math.min(one.speed, Math.max(car.speed, 0));
		}
	}
	/** Lights off. They stay where they are, and fall behind. */
	#leave(one: Thing) {
		one.blue = false;
		one.wish = 0;
		one.speed = 0;
		one.d = Math.min(one.d, -this.#game.road.lane(one.s));
		one.turn = 0;
		one.brakes = false;
		this.#one = undefined;
		this.#since = 0;
		// They've had their word, so they don't measure again.
		this.#seen = { s: one.s, kmh: -1 };
	}
}
