/**
 * The car's sound, sample by sample, made from what the drivetrain does. No recordings: each cylinder's burn is a push of its own, at the crank's own
 * angle, and all else is noise and tones at speeds that follow from teeth, poles, and wheels. It knows no browser, so `voice.test.ts` listens to it by
 * numbers: frequencies, levels, clicks. `voice.worklet.ts` plays it.
 *
 * Which frequencies there are follows from the machine. How loud each is, is by ear of what people say about this car, so a guess: quiet, a drone when
 * it's pushed, and silence with a faint whine in town.
 */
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
/** Four cylinders aren't quite alike. In the order in which they burn: 1, 3, 4, 2. */
const EACH = [1, 0.97, 1.02, 0.985];
/**
 * What hums per turn of a rotor: the motor's magnets and slots (8 poles, 48 slots: 24 per turn, and 48), and its sun gear's 22 teeth. The generator
 * has 8 poles and 12 coils: 24. The final drive's pinion has 22 teeth.
 */
const MOTOR = { ripple: 24, teeth: 22 };
const GENERATOR = { ripple: 24 };
/** Blocks around a tire's tread. */
const TREAD = 68;
const { exp, PI, sin, tanh } = Math;
const smooth = (a: number, b: number, x: number) => {
	const t = Math.min(Math.max((x - a) / (b - a), 0), 1);
	return t * t * (3 - 2 * t);
};

/** How loud the exhaust is. Set so that all of the engine is as loud to the ear as David wanted: a tenth less than before. */
const EXHAUST = 0.68;
/** And how loud tires are on tarmac: less than on snow. */
const HUSH = 0.14;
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
	/** What's above, right after a `step` with the same `x` and `narrow`. */
	high(x: number, narrow: number) {
		return x - this.#low - narrow * this.#band;
	}
}

export class Voice {
	readonly #now: Heard = { ...SILENT };
	#goal: Heard = SILENT;
	/** Turns, of two for a whole cycle. */
	#crank = 0;
	readonly #turns = { motor: 0, generator: 0, wheels: 0, switches: 0, wobble: 0 };
	readonly #box: Band;
	readonly #pipe: Band;
	readonly #muffler: Band;
	readonly #boom: Band;
	readonly #intake: Band;
	readonly #filter: Band;
	readonly #ticks: Band;
	readonly #shakes: Band;
	readonly #road: Band;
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
		const band = () => new Band(rate);
		this.#box = band();
		this.#pipe = band();
		this.#muffler = band();
		this.#boom = band();
		this.#intake = band();
		this.#filter = band();
		this.#ticks = band();
		this.#shakes = band();
		this.#road = band();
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
				const beat = this.#crank * 2;
				const nth = Math.floor(beat);
				const x = beat - nth;
				const load = Math.max(now.load, 0);
				const fires = now.burns * (0.3 + 0.7 * load ** 0.8);
				// Without fuel there's only what air it pumps.
				const force = Math.max(fires, 0.1) * EACH[nth & 3];
				// The harder it burns, the steeper the push.
				const wide = 0.16 - 0.07 * load;
				const push = force * (x / wide) * exp(1 - x / wide) - force * wide * 2.7;
				const turning = smooth(60, 420, rpm);
				// The muffler's chambers take most of the deep thump of each burn, or it would sound like a broken exhaust. So its second to fourth
				// harmonic carry it, which the pipe rings with, and the lining takes what's high.
				const fire = revs * 2;
				this.#box.step(push, fire * 1.45, 1.1);
				const soft = this.#box.high(push, 1.1);
				const pipe = this.#pipe.step(soft, fire * 2.6, 0.8);
				this.#muffler.step(soft * 0.5 + pipe * 0.9, 300 + 330 * load + 200 * (1 - inside), 1.1);
				const exhaust = this.#muffler.low;
				this.#filter.step(
					this.#intake.step(noise * (0.25 + 1.6 * Math.max(push, 0)), 420 + revs * 6, 0.6),
					900 + revs * 8,
					1.2
				);
				const breath = this.#filter.low * (0.03 + 0.24 * load);
				// Injectors and valves, far away.
				const tick = x < 0.06 || (x > 0.5 && x < 0.54) ? noise : 0;
				const ticks = this.#ticks.step(tick, 2600, 0.5) * 0.05 * (1 - 0.7 * inside);
				// Starting and stopping, each stroke shakes the car a bit.
				const slow = smooth(80, 260, rpm) * (1 - smooth(620, 980, rpm));
				const shakes = this.#shakes.step(EACH[nth & 3] * (x < 0.4 ? 1 : -0.67), 47, 0.35) * slow;
				const boom = this.#boom.step(push, 74, 0.5) * inside;
				engine =
					turning *
						(exhaust * (EXHAUST - 0.14 * inside) * (1 - 0.2 * load) +
							breath * (1 - 0.55 * inside) +
							ticks +
							boom * 0.05) +
					shakes * 0.12;
			}

			// ---- Motors and gears: thin tones that rise with speed, louder the harder they work.
			turns.motor = (turns.motor + now.motor / rate) % 1;
			turns.generator = (turns.generator + now.generator / rate) % 1;
			turns.switches = (turns.switches + 5000 / rate) % 1;
			const [motor, generator] = [Math.abs(now.motor), Math.abs(now.generator)];
			// What's higher than some 5 kHz, nobody notices, and it can't be drawn cleanly.
			const heard = (hertz: number) => smooth(90, 420, hertz) * (1 - smooth(2600, 5200, hertz));
			const angle = 2 * PI;
			const whine =
				now.drives *
					(heard(motor * MOTOR.ripple) * sin(angle * MOTOR.ripple * turns.motor) +
						0.55 * heard(motor * MOTOR.teeth) * sin(angle * MOTOR.teeth * turns.motor)) +
				now.generates *
					0.8 *
					heard(generator * GENERATOR.ripple) *
					sin(angle * GENERATOR.ripple * turns.generator);
			// The inverter's own tone, at a crawl, when all else is silent.
			const crawls =
				now.drives * (1 - smooth(1.5, 5, speed)) * smooth(0.02, 0.4, speed + now.drives);
			const switches = sin(angle * turns.switches) * sin(angle * 4 * turns.motor) * crawls;
			const electric = whine * (0.02 - 0.008 * inside) + switches * 0.004;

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
				(tarmac * (hush * HUSH + hum * 0.16) + now.snow * this.#soft.low * 0.62) *
				(0.72 - 0.14 * inside);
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
			const wind = this.#wind.low * fast ** 2.6 * gust * (0.26 - 0.03 * inside);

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
			const all = engine * (0.5 - 0.08 * inside) + electric + tires + grain * 0.4 + wind + groan;
			this.#room.step(all, 900, 1.2);
			const muffled = all * 0.35 + this.#room.low * 0.75;
			out[k] = tanh((all + (muffled - all) * inside) * 1.25) * 0.8;
		}
	}
}
