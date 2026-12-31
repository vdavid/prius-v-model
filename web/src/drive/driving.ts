/**
 * How the car moves: a body in space on four springs, with a tire below each. What a tire holds depends on the weight on it and on what it stands
 * on, and braking, driving, and cornering share it. So the car slides, lifts wheels, and tips over by itself, and only when the numbers in
 * `real.ts` and `tune.ts` say so. ABS always works, and stability control can be switched off.
 *
 * It moves in fixed steps, whatever time it's given, and its place is where it's between two of them.
 */
import { Brake } from './brakes';
import { dragAt, TIRE } from './machines';
import { Hybrid } from './power';
import { clamp, mix, smooth, toward } from './random';
import { REAL } from './real';
import { axes, between, cross, dot, plus, turned, unit, type Turn, type V } from './space';
import { TUNE } from './tune';

const G = 9.81;
const H = 1 / 240;
export interface Input {
	/** 0 to 1. */
	gas: number;
	/** 0 to 1. Standing still, it goes backward. */
	brake: number;
	/** 1 is all the way to the left, −1 to the right. */
	steer: number;
	/** Held where it stands, whatever the pedals say: somebody is changing a wheel. */
	parks?: boolean;
}
/** What's at one place on the map. */
export interface Under {
	/** How high the ground is, and how it rises along x and z, in meters per meter. */
	y: number;
	dx: number;
	dz: number;
	/** Share of the weight on it that a tire holds. */
	grip: number;
	/** 0 to 1: how white it is there, for marks and spray. */
	white: number;
	/** 0 to 1: loose snow, in which wheels sink. */
	loose: number;
}
export type Land = (x: number, z: number) => Under;
export const flat =
	(grip = TUNE.grip.tarmac, loose = 0): Land =>
	() => ({ y: 0, dx: 0, dz: 0, grip, white: loose, loose });
export const FLAT = flat();

export interface Wheel {
	/** Where it touches the ground, or would. */
	x: number;
	y: number;
	z: number;
	/** N on it. None when it's in the air. */
	load: number;
	/** How far it's pushed up from where it rests, in m. */
	up: number;
	/** How fast it slides over the ground, in m/s. */
	slides: number;
	under: Under;
	/** How far it has rolled, in m. */
	rolled: number;
	/** What's left of its air: 1 is all, and 0 is flat. */
	air: number;
	/** Whether its air is getting out. */
	leaks: boolean;
	/** Whether it's the narrow spare one. */
	spare: boolean;
}

const { wheelbase, track, massHigh, mass } = REAL;
/** The weight's middle is that far in front of the car's own, which is halfway between the axles. */
const AHEAD = (REAL.front - 0.5) * wheelbase;
/** From the weight's middle: front left, front right, rear left, rear right. */
const CORNERS = [1, -1].flatMap((front) =>
	[1, -1].map((left): V => [(left * track) / 2, -massHigh, (front * wheelbase) / 2 - AHEAD])
);
/** What each carries at rest. */
const RESTS = [0, 1, 2, 3].map((k) => (mass * G * (k < 2 ? REAL.front : 1 - REAL.front)) / 2);
/** Corners of the body that touch the ground when it tips or runs onto something: from the front bumper to the roof. By the frame's sizes. */
const HULL: V[] = [
	[0.62, 0.2, 2.2],
	[0.85, 0.42, 1.95],
	[0.62, 0.3, -2.25],
	[0.85, 0.5, -2],
	[0.7, 0.16, 0.8],
	[0.7, 0.16, -0.8],
	[0.86, 0.4, 0],
	[0.87, 0.95, 0.9],
	[0.87, 0.98, -1.5],
	[0.66, 0.86, 1.75],
	[0.58, 1.5, 0.15],
	[0.6, 1.56, -0.7],
	[0.55, 1.5, -1.75]
].flatMap(([x, y, z]): V[] => [
	[x, y - massHigh, z - AHEAD],
	[-x, y - massHigh, z - AHEAD]
]);
/** The outsides of the wheels, on which it lies when it's on its side. */
const SIDES = [1.39, -1.39].flatMap((z): V[] => [
	[0.86, 0.1 - massHigh, z - AHEAD],
	[-0.86, 0.1 - massHigh, z - AHEAD]
]);
const ALL = [...HULL, ...SIDES];
const NOTHING: Under = { y: 0, dx: 0, dz: 0, grip: 0, white: 0, loose: 0 };

export class Driving {
	/** The middle of the rear axle, on the ground. */
	x = 0;
	y = 0;
	z = 0;
	/** Radians to the left of +z. */
	heading = 0;
	/** The car's own middle on the ground, for its picture, and how it's turned. */
	readonly pose = { x: 0, y: 0, z: 0, turn: [0, 0, 0, 1] as Turn };
	/** Forward, in m/s. */
	speed = 0;
	/** To the left, in m/s: what it slides. */
	drift = 0;
	/** Radians that the front wheels point to the left, as the mean of both. */
	wheels = 0;
	/** m/s², forward and to the left. */
	push = 0;
	side = 0;
	/** How the body stands on its wheels, in radians: to the right side down, and nose up. */
	lean = 0;
	dip = 0;
	/** How upright it is: 1 on its wheels, 0 on its side, −1 on its roof. */
	upright = 1;
	/** Whether its body lies on the ground. */
	lies = false;
	/** Whether a tire can't hold what's asked. */
	slides = false;
	/** Which helper works right now. */
	works: 'abs' | 'stability' | undefined;
	stability = true;
	/** Whether it's in B, which holds the car back more once the foot is off the pedal. */
	low = false;
	/** How the air moves over the ground, in m/s. */
	wind: V = [0, 0, 0];
	/** What it weighs with all that's in it, in kg. */
	mass = REAL.mass;
	/** How much harder its tires roll than on a mild day. */
	stiff = 1;
	/** Whether the driver brakes, for the lamps. */
	brakes = false;
	backward = false;
	readonly corners: Wheel[] = CORNERS.map((_, k) => ({
		x: 0,
		y: 0,
		z: 0,
		load: RESTS[k],
		up: 0,
		slides: 0,
		under: NOTHING,
		rolled: 0,
		air: 1,
		leaks: false,
		spare: false
	}));
	readonly hybrid = new Hybrid();
	/** In the order of the corners. */
	readonly discs = [true, true, false, false].map((front) => new Brake(front));
	/** The weight's middle, its speed, and how fast it turns, around the world's axes. */
	#at: V = [0, massHigh, AHEAD + wheelbase / 2];
	#going: V = [0, 0, 0];
	#spin: V = [0, 0, 0];
	#turn: Turn = [0, 0, 0, 1];
	#before: { at: V; turn: Turn } = { at: this.#at, turn: this.#turn };
	#left = 0;
	#asked = 0;
	#pressed = 0;
	#held = false;
	#worked = 0;
	/** How fast it should turn for how it's steered. */
	#wants = 0;
	/** How fast the front wheels turn, in m/s where they touch the road, and how much of that each one spins. */
	#rolling = 0;
	readonly #spun = [0, 0];
	/** What the discs turned into heat in the last step, in kW. */
	#burns = 0;
	/** What each tire's own rolling held back in the last step, in N. */
	readonly #rolls = [0, 0, 0, 0];

	/** Puts it on the ground there, rolling at that speed. `leans` turns it onto its right side, in radians. */
	place(x: number, y: number, z: number, heading: number, speed = 0, sideways = 0, leans = 0) {
		const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
		const ahead = wheelbase / 2 + AHEAD;
		this.#at = [x + sin * ahead, y + massHigh, z + cos * ahead];
		const half = [heading / 2, leans / 2];
		// First its lean, then its heading.
		const [sy, cy, sz, cz] = half.flatMap((a) => [Math.sin(a), Math.cos(a)]);
		this.#turn = [sy * sz, sy * cz, cy * sz, cy * cz];
		this.#going = [sin * speed + cos * sideways, 0, cos * speed - sin * sideways];
		this.#spin = [0, 0, 0];
		this.#before = { at: this.#at, turn: this.#turn };
		this.#left = 0;
		this.#rolling = speed;
		this.#spun.fill(0);
		this.hybrid.place(speed / TIRE);
		this.#show(1);
		this.speed = speed;
	}
	/** Takes it as it is to another place on the map, turned by that much to the left: `from` goes to `to`. */
	move(from: V, to: V, by: number) {
		const [sin, cos] = [Math.sin(by), Math.cos(by)];
		const [half, up] = [Math.sin(by / 2), Math.cos(by / 2)];
		const way = ([x, y, z]: V): V => [x * cos + z * sin, y, z * cos - x * sin];
		const turn = ([x, y, z, w]: Turn): Turn => [
			up * x + half * z,
			up * y + half * w,
			up * z - half * x,
			up * w - half * y
		];
		const place = (at: V) => plus(way(plus(at, from, -1)), to);
		const { at, turn: was } = this.#before;
		this.#before = { at: place(at), turn: turn(was) };
		this.#at = place(this.#at);
		this.#turn = turn(this.#turn);
		this.#going = way(this.#going);
		this.#spin = way(this.#spin);
		for (const wheel of this.corners)
			[wheel.x, wheel.y, wheel.z] = place([wheel.x, wheel.y, wheel.z]);
		this.#show(clamp(this.#left / H, 0, 1));
	}
	/** Lets a tire's air out, over some seconds: front left, front right, rear left, rear right. */
	puncture(k: number) {
		this.corners[k].leaks = true;
	}
	/** Puts the spare on there. */
	fit(k: number) {
		Object.assign(this.corners[k], { air: 1, leaks: false, spare: true });
	}
	get kmh() {
		return Math.abs(this.speed) * 3.6;
	}
	/** m/s over the ground, whatever way it goes. */
	get pace() {
		return Math.hypot(...this.#going);
	}
	/** Whether its right side is the lower one. */
	get onRight() {
		return axes(this.#turn)[0][1] > 0;
	}
	/** Around its own upright axis, in radians per second to the left. */
	get turns() {
		return dot(this.#spin, axes(this.#turn)[1]);
	}
	/** Joules, above that ground. */
	energy(ground = 0) {
		const { mass } = this;
		const own = axes(this.#turn).map((axis) => dot(this.#spin, axis));
		const around = own.reduce((sum, w, k) => sum + TURNING[k] * w * w, 0);
		return (
			0.5 * mass * dot(this.#going, this.#going) +
			0.5 * around +
			mass * G * (this.#at[1] - ground - massHigh)
		);
	}
	/** How fast a place on the car moves. */
	speedAt(place: V): V {
		return plus(this.#going, cross(this.#spin, plus(place, this.#at, -1)));
	}
	/** How much speed a push of 1 Ns gives that place, in that direction. */
	yields(place: V, way: V) {
		const arm = cross(plus(place, this.#at, -1), way);
		const own = axes(this.#turn).map((axis) => dot(arm, axis));
		return 1 / this.mass + own.reduce((sum, one, k) => sum + (one * one) / TURNING[k], 0);
	}
	/** Hits it: Ns at a place. */
	hit(place: V, push: V) {
		this.#going = plus(this.#going, push, 1 / this.mass);
		this.#twist(cross(plus(place, this.#at, -1), push), axes(this.#turn));
	}
	#twist(twist: V, own: [V, V, V]) {
		own.forEach((axis, k) => {
			this.#spin = plus(this.#spin, axis, dot(twist, axis) / TURNING[k]);
		});
	}

	/** `curve` is the road's own bend here, 0 when the car isn't on it. */
	step(dt: number, input: Input, land: Land = FLAT, curve = 0) {
		this.#left += dt;
		while (this.#left > H * 0.999) {
			this.#left -= H;
			this.#before = { at: this.#at, turn: this.#turn };
			this.#step(input, land, curve);
		}
		this.#show(clamp(this.#left / H, 0, 1));
	}
	/** Where it is between the last two steps. */
	#show(t: number) {
		const { at, turn } = this.#before;
		const middle: V = [0, 1, 2].map((k) => mix(at[k], this.#at[k], t)) as V;
		const now = between(turn, this.#turn, t);
		const [, up, front] = axes(now);
		const { pose } = this;
		const own = plus(plus(middle, up, -massHigh), front, -AHEAD);
		[pose.x, pose.y, pose.z] = own;
		pose.turn = now;
		[this.x, this.y, this.z] = plus(own, front, -wheelbase / 2);
		// Standing on its nose, it has none.
		if (Math.hypot(front[0], front[2]) > 0.25) this.heading = Math.atan2(front[0], front[2]);
	}

	#step({ gas, brake, steer, parks }: Input, land: Land, curve: number) {
		if (parks) {
			[gas, brake, steer] = [0, 1, 0];
			[this.#held, this.backward] = [true, false];
		}
		const { mass } = this;
		const own = axes(this.#turn);
		const [left, up, front] = own;
		const rear = plus(plus(this.#at, up, -massHigh), front, -AHEAD - wheelbase / 2);
		const rolls = this.speedAt(rear);
		const before = this.speed;
		this.speed = dot(rolls, front);
		this.drift = dot(rolls, left);
		this.upright = up[1];
		const fast = Math.abs(this.speed);
		const loads = this.corners.reduce((sum, { load }) => sum + load, 0);
		const drives = this.upright > 0.5;

		// Forward or backward: once the car stands, letting go of the brake and pressing it again means backward.
		if (fast > 0.15 && !this.backward) this.#held = brake > 0;
		else if (!brake) this.#held = false;
		else if (!this.#held && !gas) this.backward = true;
		if (gas > 0 && this.speed > -0.2) this.backward = false;
		const way = this.backward ? -1 : 1;
		const pedal = drives ? (this.backward ? brake * 0.5 : gas) : 0;
		const stop = this.backward ? gas : brake;
		const { first, rises, most: hardest } = TUNE.brakes;
		this.#pressed =
			stop > this.#pressed
				? Math.min(Math.max(this.#pressed, stop * first) + (H / rises) * (1 - first), stop)
				: stop;
		this.brakes = this.#pressed > 0;

		// ---- Steering. A key asks for what tarmac would hold at this speed, or for all that the wheels can turn.
		const { speed, back, most: share, help, catches } = TUNE.steering;
		const { peak, softer, sliding } = TUNE.tires;
		const rate = Math.abs(steer) > Math.abs(this.#asked) && steer * this.#asked >= 0 ? speed : back;
		this.#asked = toward(this.#asked, clamp(steer, -1, 1), rate * H);
		const straighter = 1 + (this.speed / REAL.understeer) ** 2;
		const angleOf = (bend: number) => Math.atan(bend * wheelbase * straighter);
		const asked = this.#asked * ((share * TUNE.grip.tarmac * G) / Math.max(fast * fast, 0.1));
		const eased = this.backward ? 0 : help * curve;
		// The way that the rear goes, once that's more than a tire's own angle.
		const slips = fast > 4 && this.speed > 0 ? Math.atan2(this.drift, this.speed) : 0;
		const loose = Math.sign(slips) * Math.max(Math.abs(slips) - 0.07, 0);
		// The front wheel that's harder to roll pulls the steering its way.
		const pulls = (this.#rolls[0] - this.#rolls[1]) * TUNE.flat.pulls;
		const goal = clamp(
			clamp(angleOf(asked), -REAL.lock, REAL.lock) + angleOf(eased) + loose * catches + pulls,
			-REAL.lock,
			REAL.lock
		);
		// As fast as hands turn a steering wheel: about two turns per second.
		this.wheels = toward(this.wheels, goal, H * 0.75);

		// ---- What the driver asks for, and what the helpers make of it.
		const tires = this.corners.map((wheel) => {
			if (wheel.leaks) wheel.air = Math.max(wheel.air - H / TUNE.flat.takes, 0);
			return tireOf(wheel);
		});
		const holds = this.corners.map(({ load, under }, k) => load * under.grip * tires[k].grip);
		const cuts = [0, 0, 0, 0];
		let throttle = 1;
		let works: Driving['works'];
		if (this.stability && this.speed > 5 && loads > 0) {
			const grip = holds.reduce((sum, one) => sum + one, 0) / loads;
			const can = (0.95 * grip * G) / fast;
			// The car needs a moment to follow.
			this.#wants += (clamp(this.speed * (asked + eased), -can, can) - this.#wants) * (H / 0.16);
			const off = dot(this.#spin, up) - this.#wants;
			const { allows, brakes, gas: takes, slip } = TUNE.stability;
			// Its tail coming around counts too, however slowly the car turns.
			const wide = Math.max(Math.abs(slips) - (slip * Math.PI) / 180, 0) * 2;
			const beyond = Math.max(Math.abs(off) - allows, 0);
			if (wide || beyond) {
				// Turning too much to the left, it brakes the right front wheel. Too little, and it's the left rear one.
				const over = wide > 0 || off * dot(this.#spin, up) > 0;
				const tooLeft = wide ? slips < 0 : off > 0;
				const wheel = over ? (tooLeft ? 1 : 0) : tooLeft ? 3 : 2;
				cuts[wheel] = Math.min((beyond + wide) * brakes, holds[wheel] * 0.85);
				throttle = 1 - clamp((beyond + wide) * takes, 0, 0.9);
				if (beyond + wide > 0.03) works = 'stability';
			}
		}
		let pull =
			throttle *
			pedal *
			Math.min(REAL.launch, (REAL.system * REAL.gears * 1000) / Math.max(fast, 1));
		const most = this.backward ? 4 : REAL.topKmh / 3.6;
		pull *= clamp((most - fast) / 0.8, 0, 1);
		const spare = 0.9 * (holds[0] + holds[1]);
		if (this.stability && pull > spare) {
			if (pull > spare * 1.05 && drives) works = 'stability';
			pull = spare;
		}
		// With the foot off the pedal the car holds itself back, and the first bit of the pedal only takes that away.
		let eases =
			drives && !this.backward && this.speed > 0
				? Math.min(
						REAL.eases[this.low ? 'B' : 'D'] *
							smooth(REAL.easesFrom[0], REAL.easesFrom[1], this.kmh) +
							dragAt(this.speed),
						0.3 * (holds[0] + holds[1])
					) * clamp(1 - pedal / REAL.easesOff, 0, 1)
				: 0;
		[pull, eases] = [Math.max(pull - eases, 0), Math.max(eases - pull, 0)];
		// Braking is the drive motor's, as far as it can and the front tires hold it. The discs have the rest.
		const asks = this.corners.map(({ load }, k) =>
			loads
				? this.#pressed * hardest * G * mass * (load / loads) * (k < 2 ? 1 : TUNE.brakes.rear)
				: 0
		);
		const [ahead, behind] = [asks[0] + asks[1], asks[2] + asks[3]];
		const helps = drives && this.speed > 0 && this.works !== 'abs';
		const held = this.hybrid.turn(H, this.#rolling / TIRE, {
			push: way * pull,
			brake: helps ? Math.min(ahead + behind, 0.35 * (holds[0] + holds[1])) : 0,
			ease: eases,
			low: this.low
		});
		const lessens = [Math.min(held / (ahead || 1), 1), Math.max(held - ahead, 0) / (behind || 1)];
		/** What the half shafts really give at the road, in N. */
		const shove = this.hybrid.torques.shafts / TIRE;
		const { flow } = this.hybrid;
		flow.slows = (held * fast) / 1000 + this.#burns;
		flow.discs = this.#burns;
		this.#burns = 0;

		// ---- Standing still: nothing creeps.
		const slope = front[1];
		if (
			fast < 0.05 &&
			Math.abs(this.drift) < 0.05 &&
			Math.hypot(...this.#spin) < 0.05 &&
			drives &&
			loads > mass * G * 0.8 &&
			Math.abs((drives ? shove : 0) - mass * G * slope) <
				mass * G * (this.#pressed * hardest + REAL.rolling * this.stiff + 0.004)
		) {
			this.#going = [0, this.#going[1], 0];
			this.#spin = [this.#spin[0], 0, this.#spin[2]];
		}

		// ---- Forces: weight, air, and four tires.
		let force: V = [0, -mass * G, 0];
		let twist: V = [0, 0, 0];
		const add = (place: V, by: V) => {
			force = plus(force, by);
			twist = plus(twist, cross(plus(place, this.#at, -1), by));
		};
		force = plus(force, this.#going, -0.65 * REAL.air * this.pace);

		// Wind from the side pushes on its long side, by the square of its speed.
		if (this.wind.some((one) => one)) {
			const across = dot(this.wind, left);
			force = plus(force, left, 0.65 * REAL.sideAir * across * Math.abs(across));
		}

		this.slides = false;
		let rolling2 = 0;
		const ups = this.corners.map(({ up: one }) => one);
		this.corners.forEach((wheel, k) => {
			const forward = k < 2;
			const foot = this.#from(CORNERS[k], own);
			const under = land(foot[0], foot[2]);
			const normal = unit([-under.dx, 1, -under.dz]);
			const stands = dot(normal, up);
			wheel.under = under;
			// Lying on its side, the car has no wheels on the ground.
			// A tire without air is lower, and so is its corner of the car.
			const { low, grip: rubber, soft: gives, rolling: rolls } = tires[k];
			const deep =
				stands > 0.35
					? clamp(((under.y - foot[1]) * normal[1]) / stands - low, -REAL.droop, 0.4)
					: -1;
			wheel.up = Math.max(deep, -REAL.droop);
			const touch = plus(foot, up, deep + low);
			[wheel.x, wheel.y, wheel.z] = deep > -1 ? touch : foot;
			const spring = REAL.springs[forward ? 0 : 1];
			const over = Math.max(wheel.up - REAL.bump, 0);
			const moves = this.speedAt(deep > -1 ? touch : foot);
			let load = 0;
			if (deep > -REAL.droop) {
				const closes = -dot(moves, normal) / stands;
				const other = ups[k ^ 1];
				load =
					RESTS[k] +
					spring * wheel.up +
					140000 * over +
					(forward ? REAL.stabilizer * (wheel.up - other) : 0) +
					REAL.dampers[forward ? 0 : 1] * closes;
				// The last bit before it hangs free.
				load = Math.max(load, 0) * clamp((wheel.up + REAL.droop) / 0.03, 0, 1);
			}
			wheel.load = load;
			wheel.slides = 0;

			// Along the wheel and across it, on the ground as it lies there.
			const angle = forward ? this.wheels : 0;
			const heads = plus(front.map((one) => one * Math.cos(angle)) as V, left, Math.sin(angle));
			const along = unit(plus(heads, normal, -dot(heads, normal)));
			const across = cross(normal, along);
			const goes = dot(moves, along);
			const drifts = dot(moves, across);
			const holdsNow = load * under.grip * rubber;
			let push = forward && drives ? shove / 2 : 0;
			// What the tire can't hold spins its wheel, and once there's less push than it holds, that stops again.
			let spins = 0;
			if (forward) {
				const was = this.#spun[k];
				if (was || Math.abs(push) > holdsNow) {
					const way = Math.sign(was || push);
					spins = was + ((push - way * holdsNow) * TIRE * TIRE * H) / REAL.wheelTurns;
					spins = spins * way < 0 ? 0 : clamp(spins, -40, 40);
					if (spins) push = way * holdsNow;
				}
				this.#spun[k] = spins;
				rolling2 += (goes + spins) / 2;
			}
			wheel.rolled += (goes + spins) * H;
			this.#rolls[k] = 0;
			if (!load) {
				this.discs[k].step(H, 0);
				return;
			}

			// Brakes only hold: they never push the car back.
			const still = (mass / 4 / H) * 0.4 * goes;
			const disc = this.discs[k];
			const needs = asks[k] * (1 - lessens[forward ? 0 : 1]) + cuts[k];
			if (needs > holdsNow && Math.abs(goes) > 2 && holdsNow > 300) works ??= 'abs';
			// The ABS lets out as much pressure as the tire can't hold.
			const stops = Math.min(disc.step(H, Math.min(needs, holdsNow)), holdsNow);
			const braked = clamp(-still, -stops, stops);
			disc.heat(H, Math.abs(braked), Math.abs(goes));
			this.#burns += Math.abs(braked * goes) / 1000;
			const drags = rolls * this.stiff * load;
			const rolling = clamp(-still, -drags, drags);
			this.#rolls[k] = -rolling;

			// A tire holds sideways by the angle between where it points and where it goes.
			const soft = 1 + (softer - 1) * smooth(TUNE.grip.tarmac, TUNE.grip.snow, under.grip);
			const best = Math.tan((peak[forward ? 0 : 1] * soft * gives * Math.PI) / 180);
			const slip = drifts / Math.max(Math.abs(goes), 3) / best;
			const size = Math.abs(slip);
			const side =
				-Math.sign(slip) *
				(size < 1 ? size * (1.5 - 0.5 * size * size) : 1 - (1 - sliding) * smooth(1, 4, size));
			// What's asked along and across comes out of the same grip.
			const ahead = holdsNow ? (push + braked) / holdsNow : 0;
			const all = Math.max(Math.hypot(ahead, side), 1);
			const tail = forward ? 1 : TUNE.tires.tail;
			let [fx, fy] = [(ahead / all) * holdsNow + rolling, (side / all) * holdsNow * tail];
			if (size > 1.15 || (all > 1.1 && size > 0.6) || Math.abs(spins) > 0.3) {
				this.slides = true;
				wheel.slides = Math.abs(drifts) + Math.abs(spins);
			}
			// Loose snow has to be pushed aside, and more so where it rises before the wheel.
			if (under.loose) {
				const { drag, faster, side: sideways, digs } = TUNE.loose;
				const rises = (way: V) => Math.max(under.dx * way[0] + under.dz * way[2], 0) * digs;
				const holds = under.loose * load * (drag + faster * Math.abs(goes));
				fx += clamp(-still, -holds, holds);
				const to = Math.sign(drifts);
				const plows = under.loose * load * (sideways + rises([across[0] * to, 0, across[2] * to]));
				fy -= clamp(drifts / 2, -1, 1) * plows;
			}
			add(touch, plus(plus(normal.map((one) => one * load) as V, along, fx), across, fy));
		});

		this.#rolling = rolling2;

		// ---- The body on the ground.
		this.lies = false;
		if (this.upright < 0.93 || this.corners.some(({ under }) => under.loose > 0.05))
			for (const point of this.upright < 0.5 ? ALL : HULL) {
				const place = this.#from(point, own);
				const under = land(place[0], place[2]);
				const normal = unit([-under.dx, 1, -under.dz]);
				const deep = (under.y - place[1]) * normal[1];
				if (deep <= 0) continue;
				if (this.upright < 0.6) this.lies = true;
				const moves = this.speedAt(place);
				const into = dot(moves, normal);
				const load = clamp(90000 * deep - 7000 * into, 0, 60000);
				const slides = plus(moves, normal, -into);
				const quick = Math.hypot(...slides);
				const by = plus(
					normal.map((one) => one * load) as V,
					slides,
					-(0.45 * load) / Math.max(quick, 0.4)
				);
				add(place, by);
			}

		this.#going = plus(this.#going, force, H / mass);
		// Around its own axes. A turning body also turns on by itself.
		const spins = own.map((axis) => dot(this.#spin, axis));
		const swings = [
			(TURNING[2] - TURNING[1]) * spins[1] * spins[2],
			(TURNING[0] - TURNING[2]) * spins[2] * spins[0],
			(TURNING[1] - TURNING[0]) * spins[0] * spins[1]
		];
		own.forEach((axis, k) => (twist = plus(twist, axis, -swings[k])));
		this.#twist(twist.map((one) => one * H) as V, own);
		this.#at = plus(this.#at, this.#going, H);
		this.#turn = turned(this.#turn, this.#spin.map((one) => one * H) as V);

		// ---- What others want to know.
		const [a, b, c, d] = this.corners.map(({ up: one }) => one);
		this.lean = (b + d - a - c) / 2 / track;
		this.dip = (c + d - a - b) / 2 / wheelbase;
		this.push += ((this.speed - before) / H - this.push) * 0.12;
		this.side += (this.speed * dot(this.#spin, up) - this.side) * 0.12;
		// A lamp that flickers says nothing: it stays on for a moment.
		if (works) [this.works, this.#worked] = [works, 0.35];
		else if ((this.#worked -= H) < 0) this.works = undefined;
	}
	#from([x, y, z]: V, [left, up, front]: [V, V, V]): V {
		return plus(plus(plus(this.#at, left, x), up, y), front, z);
	}
}
/** How a tire is by its air: how much lower than a full one, what's left of its grip, how much softer it is sideways, and how hard it is to roll. */
function tireOf({ air, spare }: Wheel) {
	const { grip, soft, rolling } = TUNE.flat;
	const full = spare ? TUNE.spare : { grip: 1, soft: 1, rolling: REAL.rolling };
	// Most of it happens once there's little air left.
	const gone = (1 - air) ** 2;
	return {
		low: (spare ? REAL.spare.lower : 0) + gone * REAL.flat,
		grip: full.grip * mix(1, grip, gone),
		soft: full.soft * mix(1, soft, gone),
		rolling: mix(full.rolling, rolling, gone)
	};
}
/** Around its left, its up, and its forward axis. */
const TURNING: V = [REAL.turning[0], REAL.turning[1], REAL.turning[2]];
