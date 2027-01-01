/**
 * The hybrid drive, as a machine: engine, generator, and drive motor push and hold each other through the planetary gears, and what's left turns the
 * wheels through two half shafts that give a little. Speeds follow from torques and from how heavy everything is. Nothing here moves energy
 * directly: `books` adds up what went where, and `drivetrain.test.ts` holds it together.
 *
 * On top sits the controller, which is the car's own computer, by what labs found out about it (Kim, Rousseau, and Rask, "Autonomie model validation
 * with test data for 2010 Toyota Prius", SAE 2012-01-1040, and energy.gov, vss127, 2014). It decides when the engine runs, and sets three torques.
 */
import {
	BATTERY,
	BY_ENGINE,
	BY_RING,
	dragOf,
	engineMost,
	FINAL,
	GENERATOR,
	INERTIA,
	lostIn,
	MESH,
	mostOf,
	MOTOR,
	petrolFor,
	REDUCTION,
	RING as RING_SHARE,
	RPM,
	SHAFTS,
	TIRE,
	turnsFor
} from './machines';
import { clamp, mix, smooth, toward } from './random';
import { REAL } from './real';

export type Mode = 'rest' | 'electric' | 'engine' | 'both' | 'charging' | 'braking' | 'rolling';
/** All in kW, unless it says otherwise. */
export interface Flow {
	mode: Mode;
	/** What the engine makes. */
	engine: number;
	/** Out of the battery, or into it when negative, without lights and computers. */
	battery: number;
	/** What gets to the wheels. */
	wheels: number;
	/** What the brakes turn into heat. */
	discs: number;
	/** Whether the engine turns, with or without fuel. */
	turns: boolean;
	rpm: number;
	/** All that braking takes from the wheels, and what of it reaches the battery. */
	slows: number;
	returns: number;
	/** The same for rolling with no foot on the pedals. The engine turns the rest into heat, without fuel. */
	eases: number;
	regains: number;
	/** Whether it's in B. */
	low: boolean;
	/** What the petrol going in is worth. About a third of it gets out as `engine`. */
	petrol: number;
}
/** What the wheels ask for, in N where the tires meet the road. */
export interface Asked {
	/** To push, forward or backward. */
	push: number;
	/** To slow down: by braking, and by itself with no foot on the pedals. */
	brake: number;
	ease: number;
	low: boolean;
}
/** kJ since the start: in is `petrol` and what the battery `gave`, and all others are where it went. `stored` is in what turns and in the twisted shafts. */
export interface Books {
	petrol: number;
	gave: number;
	engine: number;
	motors: number;
	battery: number;
	gears: number;
	aside: number;
	wheels: number;
}
const { system, engine: most, battery: limits, water: WATER, outside: OUT } = REAL;
/** The battery gives what the engine lacks for the whole car's 100 kW. */
const GIVES = system - most;
const [LOW, HIGH] = limits.within;
/** Nm per second by which the drive motor's push changes at most, so that the shafts don't swing. A guess. */
const SWIFT = 1800;
/** One step of the machine, in seconds. */
const H = 1 / 240;
/** Turning the wheels, the drive motor turns the ring gear with that much, all in all. */
const RINGS = INERTIA.motor * REDUCTION ** 2 + INERTIA.gears;
const J = { e: INERTIA.engine, g: INERTIA.generator, r: RINGS };

export class Hybrid {
	/** The engine's coolant, in °C. */
	water: number = WATER.hot;
	/** 0 to 1. */
	charge: number = limits.aim;
	/** Liters. */
	fuel = 0;
	/** Heat for the cabin, in kW, out of the engine's own. The more it takes, the sooner a resting engine has to run again. */
	cabin = 0;
	/** Lights, fans, and computers, in kW. */
	aside: number = REAL.aside;
	flow: Flow = {
		mode: 'rest',
		engine: 0,
		battery: 0,
		wheels: 0,
		discs: 0,
		slows: 0,
		returns: 0,
		eases: 0,
		regains: 0,
		low: false,
		turns: false,
		rpm: 0,
		petrol: 0
	};
	/** rad/s, forward is positive: the engine, the generator with the sun gear, and the ring gear, which turns the drive motor and the wheels. */
	readonly speeds = { engine: 0, generator: 0, ring: 0 };
	/** Nm, as each of them pushes. `shafts`: both half shafts together, at the wheels. */
	readonly torques = { engine: 0, generator: 0, motor: 0, shafts: 0 };
	/** Radians since the start: what the model's parts stand at. */
	readonly angles = { engine: 0, ring: 0 };
	readonly books: Books = {
		petrol: 0,
		gave: 0,
		engine: 0,
		motors: 0,
		battery: 0,
		gears: 0,
		aside: 0,
		wheels: 0
	};
	/** Whether petrol burns. */
	lit = false;
	#on = false;
	/** Whether the coolant is too cold for the engine to rest, and the battery too empty. */
	#cold = false;
	#empty = false;
	#ran = 0;
	/** Seconds since little was asked of it. */
	#light = 0;
	/** What the engine should give, in kW, and how fast it should turn, in rad/s. */
	#goal = 0;
	#turns = 0;
	/** How far the half shafts are twisted, in radians. */
	#twist = 0;
	/** What the planets press on the sun gear with, in Nm, and the battery's kW, both of the last step. */
	#press = 0;
	#drawn = 0;
	/** What motors and gears lose, in kW, calmed: the engine has to make that, too. */
	#loses = 0;
	/** The speed that `step` got last. */
	#kmh = 0;
	/** What the last `turn` was asked, for another engine that gets the same drive (`ledger.ts`). */
	#last: { wheel: number; asked: Asked } = {
		wheel: 0,
		asked: { push: 0, brake: 0, ease: 0, low: false }
	};

	/** 0 is as cold as outside, and 1 as warm as the engine gets. */
	get warm() {
		return clamp((this.water - OUT) / (WATER.hot - OUT), 0, 1);
	}
	set warm(warm: number) {
		this.water = OUT + warm * (WATER.hot - OUT);
	}
	/** kJ in all that turns, and in the twisted shafts. */
	get stored() {
		const { engine, generator, ring } = this.speeds;
		const turning = J.e * engine ** 2 + J.g * generator ** 2 + J.r * ring ** 2;
		return (turning + SHAFTS.stiff * this.#twist ** 2) / 2000;
	}
	/** kW that the battery still takes. It has to stay below `HIGH`. */
	get takes() {
		return limits.takes * (1 - smooth(HIGH - 0.03, HIGH, this.charge));
	}

	/**
	 * For who knows powers and no forces: `want` and `slow` are what the driver asks for at the wheels, to push and to brake, and `ease` is what the
	 * car itself takes there with no foot on the pedals, all in kW.
	 */
	step(dt: number, kmh: number, want: number, slow: number, ease = 0, low = false): Flow {
		const v = Math.max(kmh / 3.6, 0.3);
		const by = (kw: number) => (kw * 1000) / v;
		const asked = { push: Math.min(by(want), REAL.launch), brake: by(slow), ease: by(ease), low };
		if (Math.abs(kmh - this.#kmh) > 5) this.place(kmh / 3.6 / TIRE);
		this.#kmh = kmh;
		const steps = Math.max(Math.round(dt / H), 1);
		let held = 0;
		for (let k = 0; k < steps; k++) held += this.turn(dt / steps, kmh / 3.6 / TIRE, asked);
		this.flow.slows = slow;
		this.flow.discs = Math.max(slow - ((held / steps) * v) / 1000, 0);
		return this.flow;
	}

	/** The same drive as another one had just now, for that long. */
	follow(dt: number, other: Hybrid) {
		const { wheel, asked } = other.#last;
		const steps = Math.max(Math.round(dt / H), 1);
		for (let k = 0; k < steps; k++) this.turn(dt / steps, wheel, asked);
	}
	/** Puts it at another speed at once, as when the car is put somewhere: rad/s of the front wheels. */
	place(wheel: number) {
		const { speeds } = this;
		speeds.ring = wheel * FINAL;
		speeds.generator = BY_ENGINE * speeds.engine - BY_RING * speeds.ring;
		this.#twist = this.#press = 0;
		this.#kmh = Math.abs(wheel) * TIRE * 3.6;
	}

	/**
	 * One step of the machine, for the front wheels' speed in rad/s. The push on the car is `torques.shafts`. It returns how much of the braking the
	 * drive motor did, in N: the discs have the rest.
	 */
	turn(dt: number, wheel: number, asked: Asked): number {
		const { speeds: w, torques, angles, books } = this;
		this.#last = { wheel, asked };
		const v = Math.abs(wheel) * TIRE;
		const kmh = v * 3.6;
		const { low } = asked;

		// ---- The computer: what the battery may take back, and what's left for the engine to hold.
		const takes = this.takes + this.aside;
		const eases = (asked.ease * v * REAL.gears) / 1000;
		const regained = Math.min(eases, low && kmh > REAL.easesFrom[2] ? REAL.eased : Infinity, takes);
		const drags = eases - regained;
		// Below walking pace only the discs hold the car.
		const brake = Math.min(
			asked.brake * smooth(3, 12, kmh),
			((takes - regained) * 1000) / REAL.gears / Math.max(v, 0.1)
		);
		const push = (Math.abs(asked.push) * Math.max(v, 3)) / 1000;
		const need = push ? Math.min(push + this.#loses, system) : 0;
		const before = this.#turns;
		this.#decide(dt, kmh, need, asked.brake > 0, takes, drags);

		// ---- The engine. It burns once it turns fast enough, and else it's only turned.
		const cut =
			!this.#cold && !this.#empty && ((asked.brake > 0 && kmh > 3) || (need < 0.5 && kmh > 15));
		this.lit = this.#on && !cut && drags < 0.3 && w.engine * RPM > (this.lit ? 650 : 850);
		const strongest = mostOf(GENERATOR, w.generator);
		const fires = this.lit
			? Math.min(
					(this.#goal * 1000) / w.engine,
					engineMost(w.engine * RPM),
					// More than the generator can hold would only race the engine.
					0.97 * strongest * BY_ENGINE
				)
			: -dragOf(w.engine * RPM) * clamp(w.engine / 8, 0, 1);
		torques.engine += (fires - torques.engine) * Math.min(dt / 0.09, 1);
		const rests = !this.#on && !this.#turns && w.engine < 2;
		if (rests) {
			books.engine += (J.e * w.engine ** 2) / 2000;
			w.engine = torques.engine = 0;
			w.generator = -BY_RING * w.ring;
		}
		// What's in the cylinders burns to the end.
		const petrol =
			this.lit || torques.engine > 0
				? petrolFor(torques.engine, w.engine) * (1 + REAL.colder * (1 - this.warm))
				: 0;

		// ---- The generator holds the engine at its speed, and so makes electricity. It also starts it, and stops it.
		const heavy = (J.e + BY_ENGINE ** 2 * J.g) / BY_ENGINE;
		const hold =
			-torques.engine / BY_ENGINE +
			heavy * (9 * (this.#turns - w.engine) + (this.#turns - before) / dt);
		torques.generator = rests ? 0 : clamp(hold, -1.15 * strongest, 1.15 * strongest);

		// ---- The drive motor adds what the engine's share at the ring gear lacks, or takes what's too much.
		const shafts = SHAFTS.stiff * this.#twist + SHAFTS.damps * (w.ring / FINAL - wheel);
		const forward = clamp(w.ring / 5, -1, 1);
		const mesh =
			forward * (MESH.rubs + (MESH.share * Math.abs(shafts)) / FINAL) + MESH.churns * w.ring;
		const wants = ((asked.push - brake - asked.ease) * TIRE) / FINAL;
		const motor = REDUCTION * w.ring;
		const most2 = mostOf(MOTOR, motor);
		const made = torques.generator * w.generator;
		const first = made / 1000 + lostIn(GENERATOR, torques.generator, w.generator);
		const drawnBy = (torque: number) => {
			const bus = first + (torque * motor) / 1000 + lostIn(MOTOR, torque, motor);
			return bus + BATTERY.boost * Math.abs(bus) + this.aside;
		};
		const calls = clamp((wants + mesh - BY_RING * this.#press) / REDUCTION, -most2, most2);
		let torque = toward(torques.motor, calls, SWIFT * dt);
		let drawn = drawnBy(torque);
		// The battery's limits come first, and the wheels get less, or the discs more.
		const gives = GIVES * smooth(LOW - 0.08, LOW + 0.02, this.charge) + this.aside;
		for (let k = 0; k < 2 && Math.abs(motor) > 15; k++) {
			const over = drawn > gives ? drawn - gives : Math.min(drawn + this.takes, 0);
			if (!over) break;
			const eased = torque - (over * 1000) / motor;
			torque = clamp(
				over > 0 && motor * torque > 0 && eased * torque < 0 ? 0 : eased,
				-most2,
				most2
			);
			drawn = drawnBy(torque);
		}
		torques.motor = torque;

		// ---- The planetary gears: 3.6 turns of the sun for one of the engine, less 2.6 for one of the ring.
		const at = REDUCTION * torque - shafts / FINAL - mesh;
		const [g, e] = [torques.generator, torques.engine];
		const press = rests
			? (-(BY_RING * at) / J.r - g / J.g) / (1 / J.g + BY_RING ** 2 / J.r)
			: ((BY_ENGINE * e) / J.e - (BY_RING * at) / J.r - g / J.g) /
				(1 / J.g + BY_ENGINE ** 2 / J.e + BY_RING ** 2 / J.r);
		this.#press = press;
		const was = { ...w };
		if (!rests) w.engine += ((e - BY_ENGINE * press) / J.e) * dt;
		w.ring += ((BY_RING * press + at) / J.r) * dt;
		w.generator = BY_ENGINE * w.engine - BY_RING * w.ring;
		const mean = {
			engine: (was.engine + w.engine) / 2,
			generator: (was.generator + w.generator) / 2,
			ring: (was.ring + w.ring) / 2
		};
		angles.engine += mean.engine * dt;
		angles.ring += mean.ring * dt;
		const twisted = this.#twist;
		this.#twist += (mean.ring / FINAL - wheel) * dt;
		torques.shafts = shafts;

		// ---- The battery: some of what it gives or gets heats itself. Then the books, by the speeds in the middle of the step.
		const spent =
			first -
			made / 1000 +
			(g * mean.generator + torque * REDUCTION * mean.ring) / 1000 +
			lostIn(MOTOR, torque, motor);
		const draws = spent + BATTERY.boost * Math.abs(spent) + this.aside;
		const { volts, ohms } = BATTERY;
		const amps = (volts - Math.sqrt(volts ** 2 - 4000 * ohms * Math.min(draws, 60))) / 2 / ohms;
		this.#drawn = draws;
		this.charge = clamp(this.charge - (volts * amps * dt) / 3.6e6 / REAL.batteryKwh, 0, 1);
		books.petrol += petrol * dt;
		books.gave += (volts * amps * dt) / 1000;
		books.battery += (ohms * amps * amps * dt) / 1000;
		books.aside += this.aside * dt;
		books.motors +=
			(first - made / 1000 + lostIn(MOTOR, torque, motor) + BATTERY.boost * Math.abs(spent)) * dt;
		books.engine += (petrol - (e * mean.engine) / 1000) * dt;
		const loses = first - made / 1000 + lostIn(MOTOR, torque, motor) + (mesh * mean.ring) / 1000;
		this.#loses += (loses - this.#loses) * Math.min(dt / 0.4, 1);
		const swung = (SHAFTS.stiff * (this.#twist ** 2 - twisted ** 2)) / 2000;
		books.gears += ((mesh * mean.ring + shafts * (mean.ring / FINAL - wheel)) * dt) / 1000 - swung;
		books.wheels += (shafts * wheel * dt) / 1000;
		this.fuel += (petrol * dt) / 3600 / REAL.petrolKwh;

		// ---- Some of the petrol's heat gets into the water. The cabin, the air around the engine, and at the end the radiator take it out again.
		const over = this.water - OUT;
		const cools =
			this.cabin * smooth(WATER.blows[0], WATER.blows[1], this.water) +
			(WATER.loses[0] + WATER.loses[1] * kmh) * over +
			WATER.radiator * smooth(WATER.opens, WATER.opens + 8, this.water) * over;
		this.water += ((petrol * WATER.share - cools) * dt) / WATER.stores;

		const held = clamp(-shafts / TIRE - asked.ease, 0, brake);
		this.#tell(kmh, need, petrol, asked, held, drags);
		return held;
	}

	/** Whether the engine runs, how much it should give, and how fast it should turn. */
	#decide(dt: number, kmh: number, need: number, brakes: boolean, takes: number, drags: number) {
		const { speeds: w } = this;
		const { rests, runs } = WATER;
		const cold = (this.#cold = this.water < (this.#cold || this.#on ? rests : runs));
		const empty = (this.#empty =
			this.charge < (this.#empty ? limits.aim : limits.within[0] + 0.02));
		/** More than that isn't for the battery alone, and less when it's low. */
		const by = ([low, usual, full]: readonly number[]) =>
			low +
			(usual - low) * smooth(limits.aim - 0.08, limits.aim + 0.02, this.charge) +
			(full - usual) * smooth(limits.aim + 0.02, limits.aim + 0.15, this.charge);
		const alones = by(limits.alone);
		const fast = kmh > REAL.engineTurnsKmh;
		this.#ran += dt;
		// Once it runs, it stays on for what the battery could have done alone, and for a moment after the foot is off.
		const light = need < by(limits.lets) || (brakes && kmh > 3);
		this.#light = light ? this.#light + dt : 0;
		if (!this.#on && (cold || empty || need > alones || (fast && need > 1))) {
			this.#on = true;
			this.#ran = 0;
		} else if (
			this.#on &&
			!cold &&
			!empty &&
			this.#ran > REAL.runsLeast &&
			this.#light > REAL.waits &&
			kmh < REAL.engineTurnsKmh - 1
		)
			this.#on = false;

		const least = need > 0.5 || empty ? REAL.gentle : 1.5;
		const balances = (limits.aim - this.charge) * 40 + this.aside;
		const goal = this.#on ? clamp(need + balances, least, Math.min(most, need + takes)) : 0;
		this.#goal = toward(this.#goal, goal, dt * (goal > this.#goal ? 45 : 160));
		// Above some speed the generator would turn too fast if the engine stood still. And without fuel, turning it faster holds the car back more.
		const back = (REAL.engineTurnsKmh / 3.6 / TIRE) * FINAL * RING_SHARE;
		const stands = Math.max(w.ring * RING_SHARE - back, 0);
		const furthest = (GENERATOR.rpm / RPM) * 0.93 * (1 - RING_SHARE) + w.ring * RING_SHARE;
		const idles = mix(
			mix(REAL.idles.first, REAL.idles.cold, smooth(24, 32, this.water)),
			REAL.idles.warm,
			smooth(62, 72, this.water)
		);
		let turns = this.#on ? Math.max(turnsFor(this.#goal), idles) / RPM : 0;
		if (drags > 0.3) {
			let slows = 200;
			for (let k = 0; k < 4; k++) slows = (drags * 1000) / dragOf(slows * RPM);
			turns = Math.max(turns, clamp(slows, 1000 / RPM, 4600 / RPM));
		}
		if (stands || (fast && this.#on)) turns = Math.max(turns, stands, 1000 / RPM);
		turns = Math.min(turns, furthest);
		const rate = turns < this.#turns ? 330 : w.engine < 80 ? 420 : 280;
		this.#turns = toward(this.#turns, turns, rate * dt);
	}

	#tell(kmh: number, need: number, petrol: number, asked: Asked, held: number, drags: number) {
		const { speeds: w, torques, flow } = this;
		const engine = (torques.engine * w.engine) / 1000;
		const battery = this.#drawn - this.aside;
		const turns = w.engine > 5;
		const makes = this.lit ? Math.max(engine, 0) : 0;
		const v = kmh / 3.6;
		const generates = Math.max(
			(-torques.motor * REDUCTION * w.ring) / 1000 -
				lostIn(MOTOR, torques.motor, REDUCTION * w.ring),
			0
		);
		const all = held + asked.ease || 1;
		flow.mode =
			asked.brake > 0 && kmh > 1
				? battery < -0.5
					? 'braking'
					: 'rolling'
				: Math.abs(asked.push) > 1 && need > 0.3
					? makes < 1
						? 'electric'
						: battery > 1.5
							? 'both'
							: battery < -1.5
								? 'charging'
								: 'engine'
					: makes > 1
						? 'charging'
						: kmh > 1
							? 'rolling'
							: 'rest';
		flow.engine = makes;
		flow.battery = battery;
		flow.wheels = Math.max((torques.shafts / TIRE) * v, 0) / 1000;
		flow.slows = (asked.brake * v) / 1000;
		flow.discs = ((asked.brake - held) * v) / 1000;
		flow.returns = (generates * held) / all;
		flow.eases = (asked.ease * v) / 1000;
		flow.regains = Math.max((generates * asked.ease) / all - drags, 0);
		flow.low = asked.low;
		flow.turns = turns;
		flow.rpm = turns ? w.engine * RPM : 0;
		flow.petrol = petrol;
	}
}
