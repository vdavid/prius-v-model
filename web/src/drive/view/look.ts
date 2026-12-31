/**
 * Where the camera is while it isn't the drive's: the player looks around the slow car, or it shows a wreck by itself. The rules are in `orbit.ts`.
 * Each frame, `scene.ts` first puts the camera where it usually is, and then this may take it elsewhere.
 */
import { Vector3, type PerspectiveCamera } from 'three';
import {
	between,
	keepOff,
	moved,
	plan,
	poseOf,
	slow,
	Tour,
	turned,
	turnTo,
	zoomed,
	type Pose,
	type Room,
	type Wreck
} from '../orbit';
import { clamp, smooth, toward } from '../random';
import { plus, type V } from '../space';

/** Seconds: how softly it follows the hand, and how long the way back to the usual view takes. */
const [SOFT, BACK] = [0.07, 1.1];
/** Radians per pixel of a drag. */
const TURNS = { mouse: 0.0055, touch: 0.008 };
/** How far the driver turns the head, in radians: to each side, down, and up. */
const HEAD = { side: 2.5, down: 0.95, up: 0.8 };

export class Look {
	mode: 'usual' | 'free' | 'tour' = 'usual';
	/** What lies over the picture's lower end, in pixels. */
	covers = 0;
	#covered = 0;
	#slow = true;
	#pose?: Pose;
	#goal?: Pose;
	#tour?: Tour;
	/** 1 as long as it's away from the usual view, and then down to 0. */
	#away = 0;
	#turn?: number;
	/** How much closer it is than asked, since something is in the way. */
	#kept = 1;
	/** The driver's head: to the left and up, in radians, and where it goes. */
	readonly #head = { left: 0, up: 0, toLeft: 0, toUp: 0 };
	/** Whether the view is the driver's, and the picture's height. */
	sits = false;
	tall = 1;
	readonly #still: boolean;
	readonly #changed: () => void;

	constructor(still: boolean, changed: () => void) {
		this.#still = still;
		this.#changed = changed;
	}
	/** The car is slow enough, or the drive stands still. */
	get may() {
		return this.#slow;
	}
	/** Whether anything here still moves or holds the camera. */
	get busy() {
		return this.mode !== 'usual' || this.#away > 0 || this.#turned;
	}
	get #turned() {
		return Math.abs(this.#head.left) + Math.abs(this.#head.up) > 0.001;
	}
	watch(kmh: number, paused: boolean) {
		this.#slow = paused || slow(this.#slow, kmh);
		if (!this.#slow && this.mode !== 'usual') this.rest();
	}
	/** The usual view, at once. */
	reset() {
		const before = this.mode;
		this.mode = 'usual';
		this.#pose = this.#goal = this.#tour = undefined;
		this.#away = this.#covered = this.near = 0;
		Object.assign(this.#head, { left: 0, up: 0, toLeft: 0, toUp: 0 });
		if (before !== 'usual') this.#changed();
	}
	/** Back to the usual view, on a way around the car. */
	rest() {
		if (this.mode === 'usual') return;
		this.mode = 'usual';
		this.#tour = this.#turn = undefined;
		this.#head.toLeft = this.#head.toUp = 0;
		this.#changed();
	}
	#take() {
		if (!this.#slow) return false;
		if (this.mode === 'free') return true;
		this.mode = 'free';
		this.#tour = undefined;
		this.#goal = this.#pose;
		this.#changed();
		return true;
	}
	/** By pixels, from a drag. */
	turn(dx: number, dy: number, touch: boolean) {
		if (!this.#take()) return;
		const by = touch ? TURNS.touch : TURNS.mouse;
		if (this.sits) {
			// The picture follows the hand.
			const head = this.#head;
			head.toLeft = clamp(head.toLeft + dx * by * 0.6, -HEAD.side, HEAD.side);
			head.toUp = clamp(head.toUp + dy * by * 0.6, -HEAD.down, HEAD.up);
		} else if (this.#goal) this.#goal = turned(this.#goal, dx * by, dy * by);
	}
	pan(dx: number, dy: number) {
		if (this.sits || !this.#take() || !this.#goal) return;
		const each = this.#each(this.#goal);
		this.#goal = moved(this.#goal, -dx * each, dy * each);
	}
	/** `x` and `y`: where the hand is, in pixels to the right of the picture's middle and above it. That place stays there. */
	zoom(by: number, x: number, y: number) {
		if (this.sits || !this.#take() || !this.#goal) return;
		const each = this.#each(this.#goal);
		this.#goal = zoomed(this.#goal, by, x * each, (y - this.#covered / 2) * each);
	}
	/** Meters per pixel, where it looks. */
	#each({ far, view }: Pose) {
		return (2 * far * Math.tan((view * Math.PI) / 360)) / this.tall;
	}
	/** Shows a wreck by itself. `cut`: it's there at once, since the way there would lead through something. */
	show(wreck: Wreck, cut: boolean) {
		this.#tour = new Tour(wreck, cut ? undefined : this.#pose, this.#still);
		this.mode = 'tour';
		this.#changed();
	}
	/** What it would show, for a look from the console. */
	shots(wreck: Wreck) {
		return plan(wreck);
	}
	/** 0 to 1: how much it looks at the car alone, in whose dark one wants to see something. */
	near = 0;
	get shot() {
		return this.#tour?.name;
	}

	/** Turns the driver's head. The camera already looks ahead. */
	seat(camera: PerspectiveCamera, seconds: number) {
		const head = this.#head;
		const soft = this.#still ? 1 : 1 - Math.exp(-seconds / (this.mode === 'free' ? SOFT : 0.25));
		head.left += (head.toLeft - head.left) * soft;
		head.up += (head.toUp - head.up) * soft;
		if (!this.#turned) return;
		const up = spot.copy(camera.up);
		camera.rotateOnWorldAxis(up, head.left);
		camera.rotateX(head.up);
	}
	/** Takes the camera from its usual place to where it should be. */
	step(camera: PerspectiveCamera, seconds: number, room: Room) {
		const { x, y, z } = camera.position;
		const eye = plus([x, y, z], room.middle, -1);
		const ahead = camera.getWorldDirection(spot);
		const usual = poseOf(
			eye,
			plus(eye, [ahead.x, ahead.y, ahead.z], Math.hypot(...eye)),
			camera.fov
		);
		const close = this.mode === 'tour' || (this.mode === 'free' && this.#goal!.far < 3.5);
		this.near = this.#still ? Number(close) : toward(this.near, Number(close), seconds);
		if (this.mode === 'usual') {
			this.#away = this.#still ? 0 : toward(this.#away, 0, seconds / BACK);
			if (!this.#away || !this.#goal) {
				this.#pose = usual;
				this.#kept = 1;
				this.#cover(camera, 0, seconds);
				return;
			}
			// Always the same way around, however the car turns meanwhile.
			const short = turnTo(usual.around, this.#goal.around);
			this.#turn = this.#turn === undefined ? short : this.#turn + turnTo(this.#turn, short);
			this.#pose = between(usual, this.#goal, smooth(0, 1, this.#away), this.#turn);
		} else {
			this.#away = 1;
			if (this.#tour) this.#goal = this.#pose = this.#tour.step(seconds);
			else if (this.#goal && this.#pose) {
				const soft = this.#still ? 1 : 1 - Math.exp(-seconds / SOFT);
				const turn = this.#goal.around - this.#pose.around;
				this.#pose = between(this.#pose, this.#goal, soft, turn);
			}
		}
		const pose = this.#pose!;
		const free = keepOff(pose, room);
		const kept = Math.min(free.far / pose.far, 1);
		this.#kept += (kept - this.#kept) * (1 - Math.exp(-seconds / (kept < this.#kept ? 0.06 : 0.5)));
		if (this.#still) this.#kept = kept;
		const nothing = { ...room, at: () => undefined };
		const { eye: at, far } = keepOff({ ...pose, far: pose.far * this.#kept }, nothing);
		// Or else going out again would first do nothing.
		if (this.mode === 'free' && this.#goal && this.#kept > 0.99 && far > this.#goal.far + 0.05)
			this.#goal = { ...this.#goal, far };
		camera.up.set(0, 1, 0);
		camera.position.set(...at);
		camera.lookAt(...(plus(room.middle, pose.at) as V));
		camera.fov = pose.view;
		// Close to the car, down to its glass.
		camera.near = Math.min(camera.near, clamp(far * 0.08, 0.05, 0.4));
		this.#cover(camera, this.covers * smooth(0, 1, this.#away), seconds);
	}
	/** Moves the picture up, so that its middle isn't under a card. */
	#cover(camera: PerspectiveCamera, goal: number, seconds: number) {
		this.#covered += (goal - this.#covered) * (this.#still ? 1 : 1 - Math.exp(-seconds / 0.3));
		if (this.#covered < 0.5) {
			if (camera.view?.enabled) camera.clearViewOffset();
			return;
		}
		const wide = this.tall * camera.aspect;
		camera.setViewOffset(wide, this.tall, 0, this.#covered / 2, wide, this.tall);
	}
}
const spot = new Vector3();
