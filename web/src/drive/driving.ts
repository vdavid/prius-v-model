/**
 * How the car moves: a car with two wheels, one in front and one behind, whose tires hold only so much. Beyond that it runs wide and slows
 * down, as with the real one's stability control, and it never spins. Its place is the middle of the rear axle.
 */
import { Hybrid } from './power';
import { clamp, toward } from './random';
import { REAL } from './real';
import { TUNE } from './tune';

const G = 9.81;
export interface Input {
	/** 0 to 1. */
	gas: number;
	/** 0 to 1. Standing still, it goes backward. */
	brake: number;
	/** 1 is all the way to the left, −1 to the right. */
	steer: number;
}
export interface Ground {
	/** Meters up per meter ahead. */
	slope: number;
	/** 0 is asphalt, 1 is all four wheels in the snow. */
	snow: number;
	/** The road's own bend here, 0 when the car isn't on it. */
	curve: number;
}
export const FLAT: Ground = { slope: 0, snow: 0, curve: 0 };

export class Driving {
	x = 0;
	z = 0;
	/** Radians to the left of +z. */
	heading = 0;
	/** Forward, in m/s. */
	speed = 0;
	/** Radians that the front wheels point to the left, as the mean of both. */
	wheels = 0;
	/** m/s², forward and to the left. */
	push = 0;
	side = 0;
	/** Radians: to the right side down, and nose up. */
	lean = 0;
	dip = 0;
	/** Whether the tires can't hold what's asked. */
	slides = false;
	backward = false;
	readonly hybrid = new Hybrid();
	#leaning = 0;
	#dipping = 0;
	#asked = 0;
	#curve = 0;
	#held = false;

	get kmh() {
		return Math.abs(this.speed) * 3.6;
	}
	/** 1 / radius for how the front wheels point, at this speed. */
	#curveOf(wheels: number) {
		return Math.tan(wheels) / REAL.wheelbase / (1 + (this.speed / REAL.understeer) ** 2);
	}

	step(dt: number, { gas, brake, steer }: Input, { slope, snow, curve }: Ground) {
		const fast = Math.abs(this.speed);
		const grip = TUNE.grip + (TUNE.gripInSnow - TUNE.grip) * snow;

		// Forward or backward: once the car stands, letting go of the brake and pressing it again means backward.
		if (fast > 0.15 && !this.backward) this.#held = brake > 0;
		else if (!brake) this.#held = false;
		else if (!this.#held && !gas) this.backward = true;
		if (gas > 0 && this.speed > -0.2) this.backward = false;
		const way = this.backward ? -1 : 1;
		const pedal = this.backward ? brake * 0.5 : gas;
		const stop = this.backward ? gas : brake;

		const mass = REAL.mass;
		let pull = pedal * Math.min(REAL.launch, (REAL.system * REAL.gears * 1000) / Math.max(fast, 1));
		// The front wheels drive, and they carry most of the weight.
		pull = Math.min(pull, grip * G * mass * REAL.front);
		const most = this.backward ? 4 : REAL.topKmh / 3.6;
		pull *= clamp((most - fast) / 0.8, 0, 1);
		const hold = stop * grip * G * mass * 0.95;
		const want = (pull * fast) / 1000;
		const flow = this.hybrid.step(dt, this.kmh, want, (hold * fast) / 1000);
		// The engine needs a moment, and until then there's less.
		if (want > 1) pull *= clamp(flow.wheels / want, 0, 1);

		const drag =
			0.65 * REAL.air * fast * fast +
			(REAL.rolling + 0.16 * snow) * G * mass +
			0.03 * snow * mass * fast;
		let force = way * pull - G * mass * slope;
		const against = drag + hold;
		if (fast < 0.05 && Math.abs(force) < against) {
			this.speed = 0;
			this.push = toward(this.push, 0, dt * 20);
		} else {
			force -= Math.sign(this.speed || force) * against;
			const before = this.speed;
			this.speed += (force / mass) * dt;
			// Brakes stop a car, and don't throw it back.
			if (before * this.speed < 0) this.speed = 0;
			this.push = (this.speed - before) / dt;
		}

		// A key asks for what the tires can hold at this speed, or for all that the wheels can turn.
		const { speed, back, most: share, help } = TUNE.steering;
		const rate = Math.abs(steer) > Math.abs(this.#asked) && steer * this.#asked >= 0 ? speed : back;
		this.#asked = toward(this.#asked, clamp(steer, -1, 1), rate * dt);
		const holds = Math.sqrt(Math.max((grip * G * 0.95) ** 2 - this.push ** 2 * 0.6, 4));
		const sharpest = this.#curveOf(REAL.lock);
		const can = Math.min(sharpest, (share * grip * G) / Math.max(fast * fast, 0.1));
		const goal = clamp(
			this.#asked * can + help * curve * (this.backward ? 0 : 1),
			-sharpest,
			sharpest
		);
		this.wheels = toward(
			this.wheels,
			Math.atan(goal * REAL.wheelbase * (1 + (this.speed / REAL.understeer) ** 2)),
			// As fast as hands turn a steering wheel: about two turns per second.
			dt * 0.75
		);
		let bends = this.#curveOf(this.wheels);
		const limit = holds / Math.max(fast * fast, 0.1);
		this.slides = Math.abs(bends) > limit;
		if (this.slides) {
			this.speed -= Math.sign(this.speed) * Math.min(1.2 * dt, fast);
			bends = clamp(bends, -limit, limit);
		}
		this.#curve += (bends - this.#curve) * (1 - Math.exp(-dt / 0.09));
		const turned = this.speed * this.#curve * dt;
		this.side = this.speed * this.speed * this.#curve;
		const middle = this.heading + turned / 2;
		this.x += Math.sin(middle) * this.speed * dt;
		this.z += Math.cos(middle) * this.speed * dt;
		this.heading += turned;

		// The body hangs on springs: it leans out of a bend, and its nose goes down when braking.
		const { lean, dip } = TUNE.body;
		const rad = Math.PI / 180;
		this.#leaning += (((this.side / G) * lean * rad - this.lean) * 90 - this.#leaning * 11) * dt;
		this.lean += this.#leaning * dt;
		this.#dipping += (((this.push / G) * dip * rad - this.dip) * 80 - this.#dipping * 10) * dt;
		this.dip += this.#dipping * dt;
	}
}
