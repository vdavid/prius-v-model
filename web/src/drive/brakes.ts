/**
 * The brakes: pressure in each caliper pushes its piston, the pads press on the disc, and the disc gets hot. The computer sets each wheel's pressure
 * by itself, as in the real car (oddity 26), so ABS and stability control only ever change pressures.
 *
 * Published: pistons of 63 and 43 mm, discs of 296 and 291 mm (docs/measurements/chassis.md, parts/brakes-and-wheels.json). Guessed: friction, where
 * the pads' middle is, how fast pressure moves, and how discs cool.
 */
import { TIRE } from './machines';
import { clamp, smooth } from './random';
import { REAL } from './real';

const area = (mm: number) => Math.PI * (mm / 2000) ** 2;
const FRICTION = 0.38;
/** m² of piston, m from the axle to the pads' middle, and kJ per degree of the disc: 7.6 and 4.9 kg of iron. */
const [FRONT, REAR] = [
	{ piston: area(63), arm: 0.123, stores: 3.6 },
	{ piston: area(43), arm: 0.124, stores: 2.3 }
];
/** Seconds until most of a change of pressure has arrived. */
const LAG = { up: 0.045, down: 0.025 };

export class Brake {
	/** MPa. */
	pressure = 0;
	/** °C. */
	disc: number = REAL.outside;
	readonly #own: typeof FRONT;
	constructor(front: boolean) {
		this.#own = front ? FRONT : REAR;
	}
	/** N at the road per MPa: two pads, each pressed by the same piston. Very hot ones hold less. */
	get grips() {
		const { piston, arm } = this.#own;
		const fades = 1 - 0.35 * smooth(350, 650, this.disc);
		return (2 * FRICTION * fades * piston * 1e6 * arm) / TIRE;
	}
	/** Asks for that much N at the road, and says how much there is. */
	step(dt: number, asked: number) {
		const goal = asked / this.grips;
		this.pressure +=
			(goal - this.pressure) * Math.min(dt / (goal > this.pressure ? LAG.up : LAG.down), 1);
		if (this.pressure < 0.002 && !asked) this.pressure = 0;
		return this.pressure * this.grips;
	}
	/** What the disc turned into heat, in N at the road, at that speed in m/s. */
	heat(dt: number, force: number, speed: number) {
		const cools = (0.004 + 0.0016 * speed) * (this.disc - REAL.outside);
		this.disc += (((force * speed) / 1000 - cools) * dt) / this.#own.stores;
	}
	/** 0 to 1: how far the pads are on their way to the disc. */
	get closed() {
		return clamp(this.pressure / 0.15, 0, 1);
	}
}
