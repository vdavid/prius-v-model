/**
 * The car's sound, sample by sample, made from what the drivetrain does. No recordings: the engine is a hum of its firing and two multiples of it, at the crank's own
 * angle, and all else is noise and tones at speeds that follow from teeth, poles, and wheels. It knows no browser, so `voice.test.ts` listens to it by
 * numbers: frequencies, levels, clicks. `voice.worklet.ts` plays it.
 *
 * Which frequencies there are follows from the machine. **How loud each is from the driver's seat is measured in this car, 2027-01**: a phone in the cabin, on
 * 34 km of town and motorway, in the stretches without speech, next to what the car's computers said. So these are comparisons at the same speed, and not
 * true levels:
 * - The road drowns nearly all: a deep hum around 50 Hz, a bump at 250 where air swings around inside the tires, and far less above 400. From 25 to
 *   100 km/h it gets some 15 dB(A) louder, the deep end by half of that.
 * - Of the engine, only its firing stands out, by 3 to 5 dB at 40 to 70 Hz. Above 80 Hz it adds about 1 dB. Accelerating hard at some 90 km/h, at 2,900 to
 *   3,500 turns, it's the same: 2 to 3 dB around 100 Hz, and nothing else. Above that it only grows gently, which is a guess.
 * - Of the motor there's nothing to hear (`motors.ts`).
 *
 * Outside, all levels are still by ear: quiet, a soft hum when it's pushed, and near silence in town. Motors and gears are in `motors.ts`.
 */
import { Motors } from './motors';

export interface Heard {
	/** Turns per second: engine, generator, drive motor, and front wheels. */
	engine: number;
	generator: number;
	motor: number;
	wheels: number;
	/** −1 to 1: how hard the engine pushes, or is dragged. */
	load: number;
	/** 0 to 1: how hard both motors work. */
	generates: number;
	drives: number;
	/** 0 or 1: petrol burns. */
	burns: number;
	/** m/s. */
	speed: number;
	/** 0 to 1: how much of what the tires roll on is packed snow, and how much is loose or gravel. */
	snow: number;
	loose: number;
	/** 0 to 1: how hard the pads press. */
	pads: number;
	/** 0 is outside, behind the car, and 1 the driver's seat. */
	inside: number;
}
export const SILENT: Heard = {
	engine: 0,
	generator: 0,
	motor: 0,
	wheels: 0,
	load: 0,
	generates: 0,
	drives: 0,
	burns: 0,
	speed: 0,
	snow: 0,
	loose: 0,
	pads: 0,
	inside: 0
};
/** Blocks around a tire's tread. */
const TREAD = 68;
const { abs, exp, PI, sin, tanh } = Math;
const smooth = (a: number, b: number, x: number) => {
	const t = Math.min(Math.max((x - a) / (b - a), 0), 1);
	return t * t * (3 - 2 * t);
};

/**
 * The engine is a smooth hum: pure lines at whole multiples of its firing, which is twice per turn, and nothing between them. Each has its order, and how strong it
 * is outside and from the driver's seat. Pulses for each burn, cylinders that differ, resonances that the revs sweep through, and noise in time with
 * the burns all sound like a broken exhaust, and steady noise from valves and intake like a radio's static. So there's none of them.
 */
const ORDERS = [
	[2, 1, 1],
	[4, 0.7, 0.34],
	[6, 0.3, 0.1]
] as const;
/** How loud all of it is. From the seat as measured up to 3,500 turns, and outside a guess. */
const OUTSIDE = 0.06;
const SEAT = 0.035;
/** How loud tires are on tarmac: less than on snow. */
const HUSH = 0.14;
/** In the cabin, how loud the road's deep hum is, and the ring of the air in the tires. By the measured balance, see above. */
const CABIN = { hum: 1.7, ring: 5 };
/** Leaves all as it is, and only bends what's too loud. Bending all would let the road's hum shake the engine's, and that's a rasp. */
const holds = (x: number) => {
	const over = abs(x) - 0.6;
	return over > 0 ? Math.sign(x) * (0.6 + 0.25 * tanh(over / 0.25)) : x;
};
/** Lets one band through. */
class Band {
	#low = 0;
	#band = 0;
	constructor(private readonly rate: number) {}
	/** `narrow` is 1 for wide, and less for a ringing one. Gives the band, and `low` what's below. */
	step(x: number, hertz: number, narrow: number) {
		const f = 2 * sin((PI * Math.min(hertz, this.rate / 7)) / this.rate);
		this.#low += f * this.#band;
		this.#band += f * (x - this.#low - narrow * this.#band);
		return this.#band;
	}
	get low() {
		return this.#low;
	}
}

export class Voice {
	readonly #now: Heard = { ...SILENT };
	#goal: Heard = SILENT;
	/** Turns, of two for a whole cycle. */
	#crank = 0;
	readonly #turns = { wheels: 0, wobble: 0 };
	readonly #motors: Motors;
	readonly #shakes: Band;
	readonly #road: Band;
	readonly #hum: Band;
	readonly #floor: Band;
	readonly #ring: Band;
	readonly #far: Band;
	readonly #soft: Band;
	readonly #wind: Band;
	readonly #gusts: Band;
	readonly #grain: Band;
	readonly #groan: Band;
	readonly #room: Band;
	#seed = 1;
	#pebble = 0;
	/** The last speed of the wheels' last bit, so that the crunch comes as the car stops, and not as it starts. */
	#slows = 0;
	constructor(private readonly rate: number) {
		this.#motors = new Motors(rate);
		const band = () => new Band(rate);
		this.#shakes = band();
		this.#road = band();
		this.#hum = band();
		this.#floor = band();
		this.#ring = band();
		this.#far = band();
		this.#soft = band();
		this.#wind = band();
		this.#gusts = band();
		this.#grain = band();
		this.#groan = band();
		this.#room = band();
	}
	hear(heard: Heard) {
		this.#goal = heard;
	}
	#noise() {
		// A small generator of its own: the same each time, so a test means something.
		let x = this.#seed;
		x ^= x << 13;
		x ^= x >>> 17;
		x ^= x << 5;
		this.#seed = x;
		return x / 2147483648;
	}
	render(out: Float32Array) {
		const { rate } = this;
		const [goal, now, turns] = [this.#goal, this.#now, this.#turns];
		const near = 1 - exp(-1 / (0.02 * rate));
		const names = Object.keys(now) as (keyof Heard)[];
		// What changes slowly needs to be worked out only once per block, and what one hears glides.
		for (let k = 0; k < out.length; k++) {
			for (const name of names) now[name] += (goal[name] - now[name]) * near;
			const { inside, speed } = now;
			const noise = this.#noise();

			// ---- The engine. Nothing at all once it stands.
			let engine = 0;
			const revs = now.engine;
			if (revs > 0.3) {
				const rpm = revs * 60;
				this.#crank = (this.#crank + revs / rate) % 2;
				const load = Math.max(now.load, 0);
				// Without fuel there's only what air it pumps.
				const force = 0.1 + now.burns * (0.3 + 0.6 * load ** 0.8);
				const rise = Math.min(rpm / 3000, 1.6) ** 0.15;
				// Slow and slight, or it would be an organ.
				const sway = 2 * PI * turns.wobble;
				const sways = 1 + 0.05 * sin(3 * sway) + 0.04 * sin(7 * sway);
				let hums = 0;
				for (const [order, out, seat] of ORDERS) {
					const hertz = order * revs;
					const passes = smooth(0, 110, hertz) * (1 - 0.9 * smooth(260, 800, hertz));
					hums +=
						(out * OUTSIDE * passes * (1 - inside) + seat * SEAT * inside) *
						(1 - smooth(500, 900, hertz)) *
						sin(2 * PI * order * this.#crank + order);
				}
				// Starting and stopping, each stroke shakes the car a bit.
				const slow = smooth(80, 260, rpm) * (1 - smooth(620, 980, rpm));
				const shakes = this.#shakes.step(sin(4 * PI * this.#crank), 47, 0.35) * slow;
				engine = smooth(60, 420, rpm) * force * rise * sways * hums + shakes * 0.05;
			}

			const electric = this.#motors.step(now);

			const angle = 2 * PI;
			// ---- Tires, by what they roll on, and air.
			const fast = speed / 28;
			turns.wheels = (turns.wheels + now.wheels / rate) % 1;
			const tarmac = 1 - Math.max(now.snow, now.loose);
			const hum = sin(angle * TREAD * turns.wheels) * 0.05 * smooth(3, 12, speed);
			// A low, broad hush, most of it between 500 and 1,300 Hz. One band alone lets so much through above that it's a radio's static.
			this.#far.step(this.#road.step(noise, 620 + 240 * fast, 1), 950 + 250 * fast, 1.2);
			const hush = this.#far.low;
			this.#soft.step(noise, 210 + 60 * fast, 1);
			const rolls = smooth(0, 14, speed) * 0.35 + 0.65 * fast ** 1.5;
			const tires =
				rolls *
				(tarmac * (hush * HUSH * (1 + 0.15 * inside) + hum * 0.16) +
					now.snow * this.#soft.low * 0.62) *
				(0.72 - 0.14 * inside);
			// What the body and the floor pass on of it: only in the cabin, on any ground.
			let deep = 0;
			if (inside * speed > 0.001) {
				// A noise of its own, or it would cancel some of the hush.
				const rumble = this.#noise();
				this.#floor.step(this.#hum.step(rumble, 52, 1), 120, 1.2);
				const ring = this.#ring.step(this.#floor.low, 240, 0.35);
				deep =
					smooth(0, 3, speed) *
					inside *
					(this.#floor.low * CABIN.hum * fast ** 0.55 + ring * CABIN.ring * fast ** 1.25);
			}
			// Snow that breaks and stones that jump: single grains, more of them the faster it goes.
			const crumbs = Math.max(now.loose, now.snow * 0.45);
			if (
				crumbs > 0.01 &&
				speed > 0.1 &&
				Math.abs(noise) > 1 - (0.0009 + 0.0035 * Math.min(fast, 1))
			)
				this.#pebble = 0.5 + 0.5 * Math.abs(this.#noise());
			this.#pebble *= exp(-1 / (0.0022 * rate));
			const grain =
				this.#grain.step(this.#noise() * this.#pebble, 900 + 700 * now.loose, 0.7) *
				crumbs *
				smooth(0.1, 5, speed) *
				0.5;
			turns.wobble = (turns.wobble + 0.23 / rate) % 1;
			const gust = 1 + 0.16 * sin(angle * turns.wobble) + 0.1 * this.#gusts.step(noise, 0.9, 1);
			this.#wind.step(noise, 170 + 520 * fast, 1.2);
			const wind = this.#wind.low * fast ** 2.6 * gust * (0.26 - 0.11 * inside);

			// ---- The brakes' last bit: the pads stick and let go, over and over, until the car stands.
			const eases = goal.speed < now.speed - 1e-5 ? 1 : 0;
			this.#slows += (eases - this.#slows) * near;
			const last =
				now.pads * this.#slows * smooth(0.02, 0.25, speed) * (1 - smooth(0.5, 1.5, speed));
			const groan =
				this.#groan.step(noise * 0.8 + ((turns.wheels * 220) % 1), 135 + 60 * speed, 0.3) *
				last *
				0.07;

			// ---- In the cabin, all of it goes through glass, steel, and felt.
			const all = engine + electric + tires + deep + grain * 0.4 + wind + groan;
			this.#room.step(all, 900, 1.2);
			const muffled = all * 0.35 + this.#room.low * 0.75;
			out[k] = holds(all + (muffled - all) * inside);
		}
	}
}
