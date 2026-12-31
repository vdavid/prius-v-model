/**
 * Where a drive's petrol went. It isn't guessed: two more engines get the same drive, one that needn't heat the cabin, and one that's warm from the
 * start as well. What they'd have burned less is what heating and the cold engine took. All that's left is shared out by the work that it did.
 */
import { Hybrid } from './power';
import { REAL } from './real';

export type Share = 'cold' | 'heat' | 'air' | 'rolling' | 'brakes' | 'climbs' | 'aside';
export type Shares = Record<Share, number>;
/** One time on the brakes, from pressing to letting go. */
export interface Braking {
	/** Where it began, and where it ended, in meters along the way. */
	from: number;
	to: number;
	/** km/h, before and after. */
	fast: number;
	slow: number;
	/** Liters that it took to get up to that speed, and that didn't come back. */
	liters: number;
}
const { battery: keeps, gears, petrolKwh, burn, idle, batteryKwh } = REAL;
/**
 * A kWh of the battery's charge, in liters: what the engine burns to put it there. One that's missing at the end counts at the usual load, and one
 * too many a bit less, by the engine's best: else charging it on purpose would pay off.
 */
const OWES = 1 / keeps / (25 / (idle + 25 / burn)) / petrolKwh;
const HAS = 1 / keeps / burn / petrolKwh;
export const worth = (charge: number) => charge * batteryKwh * (charge < 0 ? OWES : HAS);

/** km/h on a motorway that nobody minds: trucks do about that. */
export const EASY = 90;
/** kWh of the wheels, in liters, by a warm engine at that load. */
const litersOf = (kwh: number) => kwh * keeps * OWES;

export class Ledger {
	liters = 0;
	meters = 0;
	seconds = 0;
	/** kWh: what the air took, what braking took and gave back, and what lights and computers took. */
	#air = 0;
	#slowed = 0;
	#returned = 0;
	#pushed = 0;
	#aside = 0;
	#climbed = 0;
	#high: number | undefined;
	readonly brakings: Braking[] = [];
	/** Liters that the air took because the car was faster than allowed, and because it wasn't at `EASY` on the motorway. */
	speeding = 0;
	quick = 0;
	readonly #without = new Hybrid();
	readonly #warm = new Hybrid();
	/** The battery at the start. */
	readonly #from: number;
	#now?: Braking & { taken: number; back: number };

	constructor(
		public own: Hybrid,
		/** What the car weighs, in kg. */
		private readonly mass: number
	) {
		this.#from = own.charge;
		for (const other of [this.#without, this.#warm])
			Object.assign(other, { charge: own.charge, aside: own.aside });
		this.#without.warm = own.warm;
	}
	/** `s` is where it is on its way, `y` how high, and `limit` what's allowed there. `burnt` is this step's petrol, in liters. */
	step(dt: number, burnt: number, speed: number, s: number, y: number, limit: number) {
		const { flow } = this.own;
		const [fast, hours] = [Math.abs(speed), dt / 3600];
		this.liters += burnt;
		this.meters += fast * dt;
		this.seconds += dt;
		// The others get the same pedals.
		const want = flow.wheels;
		for (const other of [this.#without, this.#warm])
			other.step(dt, fast * 3.6, want, flow.slows, flow.eases, flow.low);
		const air = (v: number) => (0.65 * REAL.air * v ** 3) / 1000;
		this.#air += air(fast) * hours;
		const may = limit / 3.6;
		if (fast > may + 0.8) this.speeding += litersOf((air(fast) - air(may) * (fast / may)) * hours);
		const most = Math.min(fast, may);
		if (limit > EASY && most * 3.6 > EASY)
			this.quick += litersOf((air(most) - air(EASY / 3.6) * ((most * 3.6) / EASY)) * hours);
		this.#pushed += flow.wheels * hours;
		// Rolling with no foot on the pedals gives most of it back, too, but not all.
		this.#slowed += (flow.slows + flow.eases) * hours;
		this.#returned += (flow.returns + flow.regains) * hours;
		this.#aside += this.own.aside * hours;
		this.#climbed += (this.mass * 9.81 * (y - (this.#high ?? y))) / 3.6e6;
		this.#high = y;
		if (flow.slows > 0.5) {
			this.#now ??= { from: s, to: s, fast: fast * 3.6, slow: 0, liters: 0, taken: 0, back: 0 };
			this.#now.taken += flow.slows * hours;
			this.#now.back += flow.returns * hours;
			Object.assign(this.#now, { to: s, slow: fast * 3.6 });
		} else if (this.#now) {
			const { taken, back, ...one } = this.#now;
			one.liters = litersOf(taken / gears - back * keeps * keeps);
			if (one.liters > 0.0005) this.brakings.push(one);
			this.#now = undefined;
		}
	}
	/** What a crash stopped didn't come back either. */
	crash(speed: number) {
		this.#slowed += (this.mass * speed * speed) / 2 / 3.6e6;
	}
	/** Liters by which the battery is fuller than at the start. Negative means that this much is owed. */
	get charged() {
		return worth(this.own.charge - this.#from);
	}
	/** Liters with the battery put back to where it was. */
	get honest() {
		return this.liters - this.charged;
	}
	/** Liters by what took them. They add up to `honest`. */
	get shares(): Shares {
		const of = (one: Hybrid) => one.fuel - worth(one.charge - this.#from);
		const [without, warm] = [of(this.#without), of(this.#warm)];
		const brakes = this.#slowed / gears - this.#returned * keeps * keeps;
		const [air, climbs] = [this.#air / gears, this.#climbed / gears];
		// What's left of the push at the wheels went into tires, snow, and the road.
		const rolling = Math.max(this.#pushed / gears - air - climbs - this.#slowed / gears, 0);
		const work = { air, rolling, brakes, climbs, aside: this.#aside };
		const all = Object.values(work).reduce((sum, one) => sum + one, 0) || 1;
		const each = Object.fromEntries(
			Object.entries(work).map(([name, kwh]) => [name, (warm * kwh) / all])
		) as Omit<Shares, 'cold' | 'heat'>;
		return { cold: without - warm, heat: this.honest - without, ...each };
	}
}
