/**
 * The trip: from home to the preschool, and back with the kids, on as little fuel as one can. It knows the way's stretches (`Way`), where the car is on
 * them, what it burned, and when one gets there. The game itself (`game.ts`) knows nothing of it.
 *
 * Times are in seconds of driving, which stand still while the drive is paused. The page makes clock times out of them.
 */
import { EASY, Ledger, type Braking, type Shares } from './ledger';
import type { Driving } from './driving';
import type { Hybrid } from './power';
import { clamp, smooth } from './random';
import { REAL } from './real';

import type { Leg } from './route';
export type { Leg };
export interface Stretch {
	kind: string;
	from: number;
	to: number;
	/** km/h. */
	limit: number;
}
export interface Way {
	long: number;
	sections: readonly Stretch[];
	/** The parking spot at its end. */
	goal: { s: number; d: number };
}
/** A winter evening for that car: a cold cabin, cold tires, and maybe the kids. The free drive has none of it. */
export function winter(car: Driving, kids: boolean) {
	const { cabin, aside, stiff } = REAL.winter;
	Object.assign(car.hybrid, { cabin, aside });
	car.stiff = stiff;
	car.mass = REAL.mass + (kids ? REAL.kids : 0);
}
/** What stretches are called, for "before …", "at …", and what comes next. */
export const NAMES: Record<string, string> = {
	driveway: 'the driveway',
	street: 'the street at home',
	village: 'the village',
	country: 'the country road',
	bridge: 'the bridge',
	ramp: 'the ramp',
	motorway: 'the motorway',
	local: 'the preschool’s road',
	school: 'the preschool’s street',
	yard: 'the parking lot'
};
export const nameOf = ({ kind }: Stretch) => NAMES[kind] ?? 'the next stretch';

/** Out of 100. The way there and back is worth that much, and little petrol the rest. */
export const WAY = 50;
/**
 * l/100 km. What a real one of this model would take on such a trip in winter, as an estimate: owners' winter tanks have 6 to 8 (spritmonitor.de,
 * `trip.test.ts`; 6.7 over 39,752 km on one car's winter tires), the ADAC measured 5.4 in mixed driving in 2015, and the US energy department says that
 * hybrids get 25 to 45% fewer miles out of a gallon on short trips at −7 °C. `all` gives full points, and `none` none.
 */
export const REALLY = { usual: 7.3, all: 5.7, none: 8.9 };
export const pointsOf = (per100: number) =>
	(100 - WAY) * clamp((REALLY.none - per100) / (REALLY.none - REALLY.all), 0, 1);

/** Seconds that the limits' speeds don't have in them: getting going, corners, and parking. */
const EXTRA = 45;
/** The preschool closes after so many times the calm way there, and some minutes. */
const CLOSES = { times: 1.35, more: 120 };
/** Parked: standing there for that many seconds. */
const PARKED = 0.7;
/** Someone behind loses patience after so many seconds below that share of the limit. */
const SLOW = { share: 0.62, after: 9 };

/** Seconds from `s` to the end, at the limits. */
export function ideal({ sections, goal }: Way, s: number) {
	return sections.reduce(
		(sum, { from, to, limit }) =>
			sum + Math.max(Math.min(to, goal.s) - Math.max(from, s), 0) / ((limit * 0.94) / 3.6),
		0
	);
}

export interface Result {
	meters: number;
	seconds: number;
	liters: number;
	per100: number;
	shares: Shares;
}
export interface Tip {
	liters: number;
	text: string;
}
const add = (a: Shares, b: Shares) =>
	Object.fromEntries(
		Object.keys(a).map((k) => [k, a[k as keyof Shares] + b[k as keyof Shares]])
	) as Shares;

export class Outing {
	leg: Leg = 'there';
	/** `waits` is at the preschool, while the kids get in. */
	stage: 'driving' | 'waits' | 'home' = 'driving';
	/** Seconds of driving since the start, both ways. */
	seconds = 0;
	/** When the preschool closes, in the same seconds. */
	closes = 0;
	/** Whether one came after that. */
	late = false;
	crashes = 0;
	/** How far one got on this leg, in meters: the farthest. */
	far = 0;
	/** Someone behind is losing patience. */
	pushed = false;
	/** Seconds for which one held others up, both ways. */
	held = 0;
	/** Whether one is somewhere else than on the way right now. */
	astray = false;
	/** Meters on this leg that don't lead there. */
	#strayed = 0;
	readonly done: Partial<Record<Leg, Result>> = {};
	readonly #brakings: (Braking & { leg: Leg })[] = [];
	#speeding = 0;
	#quick = 0;
	#charged = 0;
	#creeps = 0;
	#stood = 0;
	#slow = 0;
	#way!: Way;
	#ledger!: Ledger;
	/** This leg's own time, and what it took before a crash. */
	#since = 0;

	constructor(way: Way, car: Driving) {
		winter(car, false);
		this.start('there', way, car);
		this.open();
	}
	/** `round` is where the clock is within its minute as one sets off, in seconds, so that the preschool closes at a whole one. */
	open(round = 0) {
		const closes = ideal(this.#way, 0) * CLOSES.times + EXTRA + CLOSES.more;
		this.closes = Math.ceil((closes + round) / 60) * 60 - round;
	}
	/** After a crash, or for the way back, there's another car, with the same engine and battery in it. */
	board(car: Driving, from?: Hybrid) {
		winter(car, this.leg === 'back');
		if (!from) return;
		const { warm, charge } = from;
		Object.assign(car.hybrid, { warm, charge });
		this.#ledger.own = car.hybrid;
	}
	start(leg: Leg, way: Way, car: Driving) {
		this.leg = leg;
		this.stage = 'driving';
		this.#way = way;
		this.#ledger = new Ledger(car.hybrid, car.mass);
		this.#since = this.far = this.#stood = this.#slow = this.#strayed = 0;
		this.pushed = false;
	}
	get way() {
		return this.#way;
	}
	get ledger() {
		return this.#ledger;
	}
	/** After a crash, one goes on from there with the same engine and battery: where this stretch began, as far as one got. */
	get #resume() {
		const { sections } = this.#way;
		const k = Math.max(
			sections.findLastIndex(({ from }) => from <= this.far),
			0
		);
		// Nobody starts from standing on a motorway, so it's the ramp before it.
		return sections[sections[k].kind === 'motorway' ? k - 1 : k];
	}
	get resumes() {
		const { kind, from } = this.#resume;
		return kind === 'driveway' || kind === 'yard' ? Math.max(from, 8) : from;
	}
	get resumesAt() {
		return nameOf(this.#resume);
	}
	crash(speed: number) {
		this.crashes++;
		this.#ledger.crash(speed);
	}

	/** Each step of the game while one drives. */
	step(
		dt: number,
		burnt: number,
		car: {
			speed: number;
			s: number;
			y: number;
			arrived: boolean;
			waits: boolean;
			/** Off the route: petrol and time count, and meters don't. */
			astray?: boolean;
		}
	) {
		if (this.stage !== 'driving') return;
		this.astray = !!car.astray;
		if (car.astray) {
			this.seconds += dt;
			this.#strayed += Math.abs(car.speed) * dt;
			this.#ledger.step(dt, burnt, car.speed, this.far, car.y, 80);
			this.pushed = false;
			this.#slow = 0;
			return;
		}
		const { speed, s, y, arrived, waits } = car;
		const { sections, goal } = this.#way;
		const { limit, kind } = sections.findLast(({ from }) => from <= s) ?? sections[0];
		// Rolling out toward a lower limit is what one should do.
		const soon = sections.findLast(({ from }) => from <= s + 220) ?? sections[0];
		this.seconds += dt;
		this.#since += dt;
		this.far = Math.max(this.far, Math.min(s, goal.s));
		this.#ledger.step(dt, burnt, speed, s, y, limit);
		const kmh = Math.abs(speed) * 3.6;
		const open = limit >= 50 && kind !== 'ramp' && s > sections[1].from + 60 && s < goal.s - 150;
		const slow = open && !waits && kmh < Math.min(limit, soon.limit) * SLOW.share;
		this.#slow = clamp(this.#slow + (slow ? dt : -2 * dt), 0, SLOW.after + 3);
		this.pushed = this.#slow > SLOW.after;
		if (this.pushed) this.held += dt;
		if (slow) this.#creeps += dt * (1 - kmh / limit);
		this.#stood = arrived ? this.#stood + dt : 0;
		if (this.#stood > PARKED) this.#arrive();
	}
	#arrive() {
		const { seconds, honest, shares, brakings, speeding, quick, charged } = this.#ledger;
		// A detour's petrol counts, but its easy meters don't make up for it.
		const meters = this.#ledger.meters - this.#strayed;
		this.done[this.leg] = {
			meters,
			seconds,
			liters: honest,
			per100: (honest / Math.max(meters, 1)) * 1e5,
			shares
		};
		this.#brakings.push(...brakings.map((one) => ({ ...one, leg: this.leg })));
		this.#speeding += speeding;
		this.#quick += quick;
		this.#charged += charged;
		if (this.leg === 'there') {
			this.late = this.seconds > this.closes;
			this.stage = 'waits';
		} else this.stage = 'home';
	}
	/** Seconds left on this leg, by the limits and by how one has driven so far. */
	get left() {
		const all = ideal(this.#way, 0);
		const rest = ideal(this.#way, this.far);
		const driven = all - rest;
		// The first minute says little.
		const pace = clamp((driven + 60) / (Math.max(this.#since - EXTRA / 2, 0) + 60), 0.3, 1.1);
		return rest / pace + EXTRA * 0.7 * smooth(0, all, rest) + 6;
	}
	/** 0 to 1, there and back. */
	get progress() {
		const one = this.stage === 'driving' ? clamp(this.far / this.#way.goal.s, 0, 1) : 1;
		return ((this.leg === 'back' ? 1 : 0) + one) / 2;
	}
	/** What comes next, and in how many meters. */
	get next() {
		const { sections, goal } = this.#way;
		const next = sections.find(
			({ from, kind }, k) => from > this.far && kind !== sections[k - 1]?.kind
		);
		return next && { name: nameOf(next), meters: Math.min(next.from, goal.s) - this.far };
	}
	/** Both ways as one, once one is home. */
	get all(): Result | undefined {
		const { there, back } = this.done;
		if (!there || !back) return;
		const [meters, liters] = [there.meters + back.meters, there.liters + back.liters];
		return {
			meters,
			liters,
			seconds: there.seconds + back.seconds,
			per100: (liters / meters) * 1e5,
			shares: add(there.shares, back.shares)
		};
	}
	/** For petrol, once one is home: less by the share of the time that one held others up, since crawling isn't the idea. */
	get points() {
		const { all } = this;
		return all ? Math.round(pointsOf(all.per100) * (1 - clamp(this.held / all.seconds, 0, 1))) : 0;
	}
	/** 0 to 100: half for the way, and half for petrol, once one is home. */
	get score() {
		return Math.round(WAY * this.progress) + this.points;
	}
	/** What would have saved most on this very drive. */
	get tips(): Tip[] {
		const { all } = this;
		if (!all) return [];
		const say = (liters: number) => liters.toFixed(liters < 0.0095 ? 3 : 2);
		const tips: Tip[] = [];
		// Slowing from higher speeds costs more. A soft one from there gives most of it back, so only hard ones count.
		const worst = this.#brakings.toSorted((a, b) => b.liters - a.liters)[0];
		if (worst && worst.liters > 0.002) {
			const where = this.#before(worst);
			const down = worst.slow < 5 ? 'to a stop' : `to ${Math.round(worst.slow)}`;
			tips.push({
				liters: worst.liters,
				text: `You braked away ${say(worst.liters)} l ${where}, from ${Math.round(worst.fast)} km/h ${down}. Roll out earlier.`
			});
		}
		const { length } = this.#brakings.filter(({ liters }) => liters > 0.0015);
		const braked =
			this.#brakings.reduce((sum, { liters }) => sum + liters, 0) - (worst?.liters ?? 0);
		if (length > 3 && braked > 0.012)
			tips.push({
				liters: braked * 0.6,
				text: `${length - 1} smaller brakings took ${say(braked)} l together. Let go of the gas as soon as you see why you’d brake.`
			});
		if (this.#speeding > 0.002)
			tips.push({
				liters: this.#speeding,
				text: `Going faster than allowed took ${say(this.#speeding)} l, all of it for pushing air aside.`
			});
		if (this.#quick > 0.004)
			tips.push({
				liters: this.#quick,
				text: `${EASY} on the motorway would have saved ${say(this.#quick)} l, and cost about ten seconds.`
			});
		if (this.#charged < -0.012)
			tips.push({
				liters: -this.#charged * 0.5,
				text: `The battery came home emptier than it left, which counts as ${say(-this.#charged)} l. A softer foot on the gas takes less out of it.`
			});
		if (this.#creeps > 40)
			tips.push({
				liters: Math.max(all.shares.heat * 0.5, 0.004),
				text: `Going much slower than the others saves less than it seems, since heating and lights run longer: they took ${say(all.shares.heat + all.shares.aside)} l.`
			});
		if (all.shares.cold > 0.01)
			tips.push({
				liters: 0.0015,
				text: `The cold engine took ${say(all.shares.cold)} l, however well one drives. Two errands on one trip share that.`
			});
		return tips.toSorted((a, b) => b.liters - a.liters).slice(0, 2);
	}
	#before({ leg, to }: Braking & { leg: Leg }) {
		const { sections, long } = this.#way;
		// The last way is the one back. The way there is the same, from its other end.
		const flip =
			leg === this.leg
				? sections
				: sections.map((one) => ({ ...one, from: long - one.to, to: long - one.from })).reverse();
		const next = flip.find(({ from, kind }, k) => from > to - 15 && kind !== flip[k - 1]?.kind);
		const on = leg === 'there' ? 'on the way there' : 'on the way home';
		if (!next) return `at the end of the way ${leg === 'there' ? 'there' : 'home'}`;
		if (next.from - to < 160) return `before ${nameOf(next)} ${on}`;
		return `on ${nameOf(flip.findLast(({ from }) => from <= to) ?? flip[0])} ${on}`;
	}
}
