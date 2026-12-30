/**
 * The hybrid drive, simplified: it drives on electricity as long as that's enough, the engine joins for more, and braking charges the battery.
 * All in kW. What goes in comes out: `power.test.ts` adds it up.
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
}
/** The battery gives what the engine lacks for the whole car's 100 kW. What it takes is a guess. */
const GIVES = REAL.system - REAL.engine;
const TAKES = 25;
/** The car keeps its battery around there. */
const AIM = 0.6;
const [LOW, HIGH] = [0.4, 0.8];

export class Hybrid {
	/** 0 to 1. */
	charge = AIM;
	/** Liters. */
	fuel = 0;
	flow: Flow = {
		mode: 'rest',
		engine: 0,
		battery: 0,
		wheels: 0,
		discs: 0,
		turns: false,
		rpm: 0
	};
	#on = false;
	#ran = 0;
	#engine = 0;

	/** `want` and `slow` are what the driver asks for at the wheels: to push, and to brake. */
	step(dt: number, kmh: number, want: number, slow: number): Flow {
		const asked = Math.min(want / REAL.gears, REAL.system);
		/** More than about 20 kW isn't for the battery alone, and less when it's low. */
		const alone = 20 * smooth(LOW, 0.55, this.charge);
		const fast = kmh > REAL.engineTurnsKmh;
		this.#ran += dt;
		if (
			!this.#on &&
			(asked > Math.max(alone, 1) || (fast && asked > 1) || this.charge < LOW + 0.02)
		) {
			this.#on = true;
			this.#ran = 0;
		} else if (
			this.#on &&
			this.#ran > 3 &&
			asked < alone * 0.6 &&
			kmh < REAL.engineTurnsKmh - 5 &&
			this.charge > 0.48
		)
			this.#on = false;

		// It also brings the battery back to where it should be. Without a foot on the pedal at speed, it turns without fuel.
		const burns = this.#on && !(slow > 0 || (fast && asked < 0.5));
		const goal = burns ? clamp(asked + (AIM - this.charge) * 90, 5, REAL.engine) : 0;
		this.#engine = toward(this.#engine, goal, dt * (goal > this.#engine ? 55 : 160));
		const most = GIVES * smooth(LOW - 0.08, LOW + 0.02, this.charge);
		const least = -TAKES * (1 - smooth(HIGH - 0.03, HIGH, this.charge));
		// What the battery can't take, the engine doesn't make.
		this.#engine = Math.min(this.#engine, asked - least);
		let battery = clamp(asked - this.#engine, least, most);
		const wheels = (this.#engine + battery) * REAL.gears;

		let discs = 0;
		if (slow > 0) {
			// Below walking pace only the discs hold the car.
			const back = Math.min(slow * REAL.gears * smooth(3, 12, kmh), -least);
			battery -= back;
			discs = slow - back / REAL.gears;
		}
		const drawn = battery + REAL.aside;
		this.charge = clamp(this.charge - (drawn * dt) / 3600 / REAL.batteryKwh, 0, 1);
		this.fuel += (this.#engine * dt) / 3600 / REAL.burn / REAL.petrolKwh;

		const turns = this.#on || fast;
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
			turns,
			rpm: turns ? 1000 + (4200 * this.#engine) / REAL.engine : 0
		});
	}
}
