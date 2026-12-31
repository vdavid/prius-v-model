/** Drives by itself, for the tests and `pnpm smoke`: keeps right, slows for bends, snow, and ice, and goes around what's in the way once the other lane is free. */
import type { Input } from './driving';
import type { Game } from './game';
import { clamp } from './random';
import { HALF } from './road';
import { REAL } from './real';
import { LANES, RAMPS } from './route';
import { cover, gripOf } from './surface';

/** The preschool's lot, in meters from its end: up to where others stand, from where the car can swing, and how far one can go. */
const LOT = { row: 6, clear: 9.6, long: 27, half: 8.4 };

export class Pilot {
	#out = false;
	#brakes = false;
	/** Which way it goes while it turns around in the lot. */
	#way: 'back' | 'on' = 'back';
	/** What it saw of the road ahead, once per meter. */
	#looked = { at: -Infinity, goal: 0, least: 0 };
	/** `ease` is how softly it slows down for bends and limits, in m/s²: less looks farther ahead, and saves petrol. */
	constructor(
		readonly most = 78,
		readonly ease = 1.4
	) {}

	/** How fast the bends ahead allow, and what the worst of its wheels will hold on the way, in m/s². */
	#look({ road, route, s, d }: Game) {
		let [goal, least] = [Infinity, Infinity];
		const { ease } = this;
		for (let ahead = 0; ahead < (ease < 1 ? 420 : 150); ahead += 6) {
			const grip =
				9.81 * Math.min(...[-1, 1].map((side) => gripOf(cover(road, s + ahead, d + side * 0.8))));
			const tight = Math.sqrt((grip * 0.34) / Math.max(Math.abs(road.at(s + ahead).curve), 1e-5));
			goal = Math.min(goal, Math.sqrt(tight * tight + 2 * ease * ahead));
			// Before a lower limit it lets go early, as one does to save petrol.
			if (route)
				goal = Math.min(
					goal,
					Math.sqrt((route.limit(s + ahead) / 3.6) ** 2 + 2 * Math.min(ease, 0.9) * ahead)
				);
			if (ahead < 100) least = Math.min(least, grip);
		}
		return { at: s, goal, least };
	}
	/** Out of a parking spot: back until the nose is free, then around, back and forth as far as the lot has room. */
	#turns({ car, road, s, d }: Game): Input | undefined {
		const turned = car.heading - road.at(s).heading;
		/** What's left to turn to the left, until it points along the way. */
		const left = -Math.atan2(Math.sin(turned), Math.cos(turned));
		if (Math.abs(left) < 0.7) return;
		const [ahead, side] = [Math.cos(turned), Math.sin(turned)];
		const nose = REAL.length - REAL.rearOverhang + 0.5;
		const tail = REAL.rearOverhang + 0.7;
		/** Whether a place that far ahead of the rear axle is still on the lot, and beyond the row where others stand. */
		const free = (far: number, row: number) => {
			const [at, off] = [s + ahead * far, d + side * far];
			return at > row && at < LOT.long && Math.abs(off) < LOT.half;
		};
		if (this.#way === 'back' && (!free(-tail, 0) || (Math.abs(left) < 1.5 && s > LOT.clear)))
			this.#way = 'on';
		else if (this.#way === 'on' && !free(nose, LOT.row)) this.#way = 'back';
		const back = this.#way === 'back';
		const around = Math.sign(left);
		// Its spot may be askew, so first it comes straight out of the row.
		const straight = clamp(-3 * side, -1, 1);
		const steer = back ? (s > LOT.clear ? -around : straight) : around;
		const more = clamp((1.8 - Math.abs(car.speed)) * 0.5, 0, 0.5);
		// The other pedal stops it first. For backward, the brake has to be let go of once it stands.
		if (!back) return { gas: car.speed < -0.1 ? 0.5 : more, brake: 0, steer };
		const stops = !car.backward && car.speed > 0.1;
		const lets = !car.backward && !stops && this.#brakes;
		this.#brakes = stops;
		return { gas: 0, brake: stops ? 0.5 : lets ? 0 : more, steer };
	}
	drive(game: Game): Input {
		if (game.route?.leg === 'back' && game.s < LOT.long + 4) {
			const turns = this.#turns(game);
			if (turns) return turns;
		}
		const { car, road, s, things } = game;
		const front = s + REAL.wheelbase + 1;
		const { route } = game;
		const side = road.lane(s);
		let lane = -side;
		if (Math.abs(s - this.#looked.at) > 1) this.#looked = this.#look(game);
		const { least } = this.#looked;
		let goal = Math.min(this.most / 3.6, this.#looked.goal);
		const slows = clamp(least * 0.5, 1, 3);
		let stops = Infinity;
		const stopFor = (gap: number, speed = 0, near = 7) => {
			stops = Math.min(stops, Math.max(speed, 0) + Math.sqrt(2 * slows * Math.max(gap - near, 0)));
			goal = Math.min(goal, stops);
		};
		const down = route ? s - route.motorway.from : 0;
		const joins = down > RAMPS.down && down < RAMPS.moved;
		// What stands or crawls in the right lane.
		const slow = things.filter(
			(one) =>
				one.kind !== 'elk' &&
				!one.parked &&
				!one.blue &&
				!one.trails &&
				// Whoever stands beside the ramp lets it in.
				!(joins && one.s < s && one.speed < 1) &&
				one.wish >= 0 &&
				(one.main || road.half(s) > 5
					? !one.below &&
						(Math.abs(one.d - game.d) < 2.3 || (joins && Math.abs(one.d + LANES[1]) < 1))
					: one.d < 0.5 && one.d > -HALF - 1) &&
				one.s > s - 10
		);
		const next = slow.filter(
			(one) => one.s - front < 45 + car.speed + car.speed ** 2 / (2 * slows)
		);
		if (next.length) {
			const gap = Math.min(...next.map((one) => one.s - one.box.long)) - front;
			const far = Math.max(...next.map((one) => one.s)) + 30;
			const needs = (far - s) / Math.max(car.speed - 9, 5);
			// On its way already, it doesn't change its mind for somebody far away.
			const room = needs * (car.speed + 26) * (this.#out ? 0.7 : 1) + (this.#out ? 0 : 25);
			// On the motorway, one stays behind.
			const passes = !route || route.section(s).kind === 'country';
			// Whoever comes from behind with blue lights goes first.
			const hurries = things.some(
				(one) =>
					one.blue &&
					one.wish >= 0 &&
					one.s > s - 90 &&
					one.s < s + 12 &&
					(one.d > 0 || one.speed > car.speed + 3)
			);
			const free =
				passes &&
				!(hurries && !this.#out) &&
				things.every((one) => one.wish >= 0 || one.s < s - 3 || one.s - s > room);
			// Once beside it, there's no way back. Behind one that drives, there is until the end.
			const late = gap < (next.every((one) => one.speed > 3) ? 1 : 9);
			if (free || (this.#out && late)) this.#out = true;
			else if (!late) this.#out = false;
			if (this.#out) {
				lane = side - 0.15;
				goal = Math.min(goal, 62 / 3.6);
			} else if (joins && gap < 4)
				goal = Math.min(goal, Math.min(...next.map((one) => one.speed)) - 4);
			else stopFor(gap, Math.min(...next.map((one) => one.speed)), game.d > 0.6 - side ? 6 : 17);
		} else this.#out = false;
		if (route) {
			const { goal: spot, major } = route;
			// It parks with its nose where the others have theirs.
			stopFor(spot.s - s, 0, 0.4);
			if (Math.abs(s - spot.s) < 9) lane = spot.d;
			// Out of a side road, it waits until nobody comes.
			const corner = major.from - 25;
			if (s < corner + 4 && corner - s < 60) {
				const busy = things.some(
					(one) => one.wish < 0 && !one.main && one.s > major.from - 12 && one.s < major.from + 85
				);
				if (busy && s < corner) stopFor(corner - s, 0, 1);
			}
			// Off to the left, it waits for whoever comes.
			const leaves = major.to - 3;
			if (route.leg === 'back' && s < leaves && leaves - s < 60) {
				const busy = things.some(
					(one) => one.wish < 0 && one.s > major.to - 10 && one.s < major.to + 80
				);
				if (busy) stopFor(leaves - s, 0, 1);
			}
		}
		for (const one of things)
			if (one.kind === 'elk' && one.s > front - 2 && one.s - front < 190) {
				const waits = !one.speed && Math.abs(one.d) > HALF + 1;
				const gone = one.across * one.d > 0 && Math.abs(one.d - lane) > 3.6;
				if (!gone) stopFor(one.s - front + (waits ? 18 : 0));
			}

		// A bit away from what lies at the edge of its line, or walks there. On its way back to its lane it swings a bit too far, so then it's more.
		for (const one of game.punctures.all) {
			const [ahead, off] = [one.s - front, one.d - lane];
			if (ahead > -REAL.wheelbase - 2 && ahead < 55 && Math.abs(off) < 2.4)
				lane -= Math.sign(off) * (Math.abs(game.d - lane) > 1 ? 0.9 : 0.3);
		}

		// Toward a point ahead on its line.
		const look = (Math.abs(road.at(s + 6).curve) > 1 / 40 ? 3.2 : 6) + car.speed * 0.55;
		const to = road.place(s + look, lane + road.lane(s) - road.lane(s + look));
		const angle = Math.atan2(to.x - car.x, to.z - car.z) - car.heading;
		const turn = (2 * Math.sin(angle)) / look;
		const limit = Math.min(0.26, 6 / Math.max(car.speed ** 2, 1));
		const steer = clamp((turn - game.ground.curve * 0.5) / limit, -1, 1);
		const more = goal - car.speed;
		// It holds the car where it stopped: pressed anew, the pedal would mean backward.
		this.#brakes = (more < -0.4 || goal < 0.1) && (car.speed > 0.1 || (this.#brakes && goal < 0.1));
		return {
			gas: more > 0 ? clamp(more * 0.6, 0.06, 0.8) : 0,
			brake: this.#brakes
				? clamp(-more * (stops <= goal ? 0.7 : 0.35), car.speed > 0.1 ? 0 : 0.2, 1)
				: 0,
			steer
		};
	}
}
