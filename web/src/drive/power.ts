/**
 * The hybrid drive, simplified: it drives on electricity as long as that's enough, the engine joins for more, and braking charges the battery.
 * All in kW. What goes in comes out: `drive.test.ts` adds it up, and `trip.test.ts` holds what it burns against real cars' logs.
 */
import { clamp, smooth, toward } from './random';
import { REAL } from './real';

export type Mode = 'rest' | 'electric' | 'engine' | 'both' | 'charging' | 'braking' | 'rolling';
export interface Flow {
	mode: Mode;
	/** What the engine makes. */
	engine: number;
	/** Out of the battery, or into it when negative. */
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
/** The battery gives what the engine lacks for the whole car's 100 kW. What it takes is a guess. */
const GIVES = REAL.system - REAL.engine;
const TAKES = 25;
/** The car keeps its battery around there. */
const AIM = 0.6;
const [LOW, HIGH] = [0.4, 0.8];

const { water: WATER, outside: OUT } = REAL;

export class Hybrid {
	/** The engine's coolant, in °C. */
	water: number = WATER.hot;
	/** 0 to 1. */
	charge = AIM;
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
	#on = false;
	/** Whether the coolant is too cold for the engine to rest. */
	#cold = false;
	#ran = 0;
	#engine = 0;
	#drags = 0;

	/** 0 is as cold as outside, and 1 as warm as the engine gets. */
	get warm() {
		return clamp((this.water - OUT) / (WATER.hot - OUT), 0, 1);
	}
	set warm(warm: number) {
		this.water = OUT + warm * (WATER.hot - OUT);
	}
	/**
	 * `want` and `slow` are what the driver asks for at the wheels: to push, and to brake. `eases` is what the car itself takes there with no foot
	 * on the pedals, and `low` says that it's in B.
	 */
	step(dt: number, kmh: number, want: number, slow: number, eases = 0, low = false): Flow {
		const asked = Math.min(want / REAL.gears, REAL.system);
		/** More than about 20 kW isn't for the battery alone, and less when it's low. */
		const alone = 20 * smooth(LOW, 0.55, this.charge);
		const fast = kmh > REAL.engineTurnsKmh;
		const cold = (this.#cold = this.water < (this.#cold || this.#on ? WATER.rests : WATER.runs));
		this.#ran += dt;
		if (
			!this.#on &&
			(cold || asked > Math.max(alone, 1) || (fast && asked > 1) || this.charge < LOW + 0.02)
		) {
			this.#on = true;
			this.#ran = 0;
		} else if (
			this.#on &&
			!cold &&
			this.#ran > 3 &&
			asked < alone * 0.6 &&
			kmh < REAL.engineTurnsKmh - 5 &&
			this.charge > 0.48
		)
			this.#on = false;

		// It also brings the battery back to where it should be. Without a foot on the pedal, it turns without fuel.
		const rolls = asked < 0.5 && kmh > 15 && !cold;
		const burns = this.#on && !(slow > 0 || rolls || (fast && asked < 0.5));
		const goal = burns
			? clamp(asked + (AIM - this.charge) * 90, cold && asked < 1 ? 1.5 : 5, REAL.engine)
			: 0;
		this.#engine = toward(this.#engine, goal, dt * (goal > this.#engine ? 55 : 160));
		const most = GIVES * smooth(LOW - 0.08, LOW + 0.02, this.charge);
		const least = -TAKES * (1 - smooth(HIGH - 0.03, HIGH, this.charge));
		// What the battery can't take, the engine doesn't make.
		this.#engine = Math.min(this.#engine, asked - least);
		let battery = clamp(asked - this.#engine, least, most);
		const wheels = (this.#engine + battery) * REAL.gears;

		// Rolling charges the battery a little. What it can't take, or what's too much for it in B, turns the engine.
		const takes = low && kmh > REAL.easesFrom[2] ? REAL.eased : TAKES;
		const regains = Math.min(eases * REAL.gears, takes, battery - least);
		battery -= regains;
		const drags = eases * REAL.gears - regains;
		this.#drags = toward(this.#drags, drags, dt * 10);

		let [discs, returns] = [0, 0];
		if (slow > 0) {
			// Below walking pace only the discs hold the car.
			const back = Math.min(slow * REAL.gears * smooth(3, 12, kmh), battery - least);
			battery -= back;
			discs = slow - back / REAL.gears;
			returns = back;
		}
		const drawn = battery + this.aside;
		// A little is lost on the way in, and again on the way out: so rolling beats braking, and braking beats the discs.
		const lost = drawn > 0 ? 1 / REAL.battery : REAL.battery;
		this.charge = clamp(this.charge - (drawn * lost * dt) / 3600 / REAL.batteryKwh, 0, 1);
		// Turning the engine costs the same however little it gives, so little at a time is dear. Cold oil makes it dearer.
		const lit = this.#engine > 0.5 || (this.#on && !fast && !rolls && (cold || !slow));
		const petrol = lit
			? (REAL.idle + this.#engine / REAL.burn) * (1 + REAL.colder * (1 - this.warm))
			: 0;
		this.fuel += (petrol * dt) / 3600 / REAL.petrolKwh;
		// Some of the petrol's heat gets into the water. The cabin, the air around the engine, and at the end the radiator take it out again.
		const over = this.water - OUT;
		const takesOut =
			this.cabin * smooth(WATER.blows[0], WATER.blows[1], this.water) +
			(WATER.loses[0] + WATER.loses[1] * kmh) * over +
			WATER.radiator * smooth(WATER.opens, WATER.opens + 8, this.water) * over;
		this.water += ((petrol * WATER.share - takesOut) * dt) / WATER.stores;

		const turns = this.#on || fast || this.#drags > 0.3;
		const mode: Mode =
			slow > 0 && kmh > 1
				? battery < -0.5
					? 'braking'
					: 'rolling'
				: asked > 0.3
					? this.#engine < 1
						? 'electric'
						: battery > 1.5
							? 'both'
							: battery < -1.5
								? 'charging'
								: 'engine'
					: this.#engine > 1
						? 'charging'
						: kmh > 1
							? 'rolling'
							: 'rest';
		return (this.flow = {
			mode,
			engine: this.#engine,
			battery,
			wheels,
			discs,
			slows: slow,
			returns,
			eases,
			regains,
			low,
			turns,
			// Without fuel, it holds the car back by turning faster: some 2,400 turns in B, and up to 4,600 with a full battery.
			rpm: turns
				? 1000 + Math.max((4200 * this.#engine) / REAL.engine, Math.min(250 * this.#drags, 3600))
				: 0,
			petrol
		});
	}
}
