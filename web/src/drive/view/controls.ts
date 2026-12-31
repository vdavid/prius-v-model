/**
 * Keys, a gamepad, a finger or the mouse on the picture, and the two pedals on a phone.
 *
 * A drag on the picture steers, or it turns the view of a slow car. With a mouse, slow is enough. A finger only turns the view while the car stands and
 * nobody touches a pedal, so that it never takes the steering away. Two fingers always do, once the car is slow.
 */
import type { Input } from '../driving';
import { clamp } from '../random';

export type Press =
	| 'left'
	| 'right'
	| 'view'
	| 'sound'
	| 'pause'
	| 'again'
	| 'lights'
	| 'stability'
	| 'low'
	| 'page'
	| 'trip'
	| 'large'
	| 'spare'
	| 'help'
	| 'kids'
	| 'road'
	| 'machine'
	| 'wipers'
	| 'rear-wiper'
	| 'wash-front'
	| 'wash-rear'
	/** Whichever washer it was, its key is up again. */
	| 'wash-ends';
const KEYS: Record<string, 'gas' | 'brake' | 'left' | 'right'> = {
	ArrowUp: 'gas',
	KeyW: 'gas',
	ArrowDown: 'brake',
	KeyS: 'brake',
	Space: 'brake',
	ArrowLeft: 'left',
	KeyA: 'left',
	ArrowRight: 'right',
	KeyD: 'right'
};
const PRESSES: Record<string, Press> = {
	KeyQ: 'left',
	KeyE: 'right',
	KeyC: 'view',
	KeyL: 'lights',
	KeyT: 'stability',
	KeyB: 'low',
	KeyM: 'sound',
	KeyI: 'page',
	KeyO: 'trip',
	KeyZ: 'large',
	KeyF: 'spare',
	KeyH: 'help',
	KeyK: 'kids',
	KeyR: 'road',
	KeyG: 'machine',
	KeyV: 'wipers',
	KeyN: 'rear-wiper',
	KeyJ: 'wash-front',
	KeyU: 'wash-rear',
	KeyP: 'pause',
	Escape: 'pause',
	Enter: 'again'
};
/** Whoever holds the camera. */
export interface Looks {
	/** Whether the car is slow enough for a look around. */
	readonly may: boolean;
	turn(dx: number, dy: number, touch: boolean): void;
	pan(dx: number, dy: number): void;
	zoom(by: number, x: number, y: number): void;
	/** Back to the usual view. */
	rest(): void;
}
interface Finger {
	x: number;
	y: number;
	/** What it does: with a mouse, that stays as it began. */
	does: 'steers' | 'turns' | 'pans' | 'nothing';
	/** Where and when it came down. */
	from: [x: number, y: number, at: number];
}
/** A tap is shorter than that, in ms, and moves less than that, in pixels. Two of them within `twice` are a double tap. */
const TAP = { lasts: 300, moves: 9, twice: 380 };

export class Controls {
	/** The pedals on the screen. */
	readonly pedals = { gas: false, brake: false };
	/** A script that drives, for `pnpm smoke`. */
	auto?: () => Input;
	readonly #held = new Set<string>();
	readonly #stop = new AbortController();
	/** The one that steers: from where, and where it is now. */
	#drag?: { id: number; from: number; now: number };
	readonly #fingers = new Map<number, Finger>();
	#tapped = -Infinity;
	readonly #looks: Looks;
	readonly #stands: () => boolean;
	#buttons: boolean[] = [];
	readonly #press: (what: Press) => void;

	/** `stands` is whether the car does. */
	constructor(
		canvas: HTMLCanvasElement,
		press: (what: Press) => void,
		looks: Looks,
		stands: () => boolean
	) {
		this.#press = press;
		this.#looks = looks;
		this.#stands = stands;
		const { signal } = this.#stop;
		addEventListener(
			'keydown',
			(event) => {
				if (event.metaKey || event.ctrlKey || event.altKey) return;
				const at = event.target as Element;
				// A focused button or link keeps its own keys.
				if (/^(Enter|Space)$/.test(event.code) && at.closest?.('button, a')) return;
				if (KEYS[event.code]) {
					this.#held.add(event.code);
					event.preventDefault();
				} else if (event.key === '?') press('help');
				else if (PRESSES[event.code] && !event.repeat) press(PRESSES[event.code]);
			},
			{ signal }
		);
		addEventListener(
			'keyup',
			(event) => {
				this.#held.delete(event.code);
				if (PRESSES[event.code]?.startsWith('wash-')) press('wash-ends');
			},
			{ signal }
		);
		addEventListener('blur', () => (this.release(), press('wash-ends')), { signal });
		canvas.addEventListener(
			'pointerdown',
			(event) => {
				const { pointerId: id, pointerType, clientX: x, clientY: y, button } = event;
				const from: Finger['from'] = [x, y, event.timeStamp];
				if (pointerType === 'mouse') {
					if (this.#fingers.size) return;
					const pans = button || event.shiftKey;
					const does = looks.may ? (pans ? 'pans' : 'turns') : button ? 'nothing' : 'steers';
					this.#fingers.set(id, { x, y, does, from });
				} else {
					if (this.#fingers.size > 1) return;
					this.#fingers.set(id, { x, y, does: this.#touch(), from });
				}
				if (this.#fingers.get(id)!.does === 'steers') this.#drag ??= { id, from: x, now: x };
				canvas.setPointerCapture(id);
			},
			{ signal }
		);
		canvas.addEventListener('pointermove', (event) => this.#move(event), { signal });
		for (const name of ['pointerup', 'pointercancel'] as const)
			canvas.addEventListener(
				name,
				(event) => {
					const { pointerId: id, clientX, clientY, timeStamp } = event;
					const finger = this.#fingers.get(id);
					this.#fingers.delete(id);
					if (id === this.#drag?.id) this.#drag = undefined;
					if (!finger || name === 'pointercancel' || event.button) return;
					const [x, y, at] = finger.from;
					const taps =
						timeStamp - at < TAP.lasts && Math.hypot(clientX - x, clientY - y) < TAP.moves;
					const again = taps && timeStamp - this.#tapped < TAP.twice;
					this.#tapped = taps && !again ? timeStamp : -Infinity;
					if (again) looks.rest();
				},
				{ signal }
			);
		canvas.addEventListener(
			'wheel',
			(event) => {
				event.preventDefault();
				if (!looks.may) return;
				// Lines, or pixels. A pinch on a trackpad comes as small steps with Ctrl.
				const by = event.deltaY * (event.deltaMode ? 30 : 1) * (event.ctrlKey ? 0.01 : 0.0018);
				looks.zoom(Math.exp(clamp(by, -0.5, 0.5)), ...this.#at(event.clientX, event.clientY));
			},
			{ signal, passive: false }
		);
		canvas.addEventListener('contextmenu', (event) => event.preventDefault(), { signal });
		this.#at = (x, y) => {
			const { left, top, width, height } = canvas.getBoundingClientRect();
			return [x - left - width / 2, top + height / 2 - y];
		};
	}
	/** Pixels from the picture's middle to the right, and up. */
	#at: (x: number, y: number) => [number, number];
	/** What fingers do now. */
	#touch(): Finger['does'] {
		if (!this.#looks.may) return 'steers';
		if (this.#fingers.size > 1) return 'turns';
		return this.#stands() && !this.#pushed ? 'turns' : 'steers';
	}
	get #pushed() {
		return this.pedals.gas || this.pedals.brake || [...this.#held].some((one) => KEYS[one]);
	}
	#move({ pointerId: id, pointerType, clientX: x, clientY: y }: PointerEvent) {
		const finger = this.#fingers.get(id);
		if (!finger) return;
		const [dx, dy] = [x - finger.x, y - finger.y];
		const looks = this.#looks;
		if (pointerType === 'mouse') {
			Object.assign(finger, { x, y });
			if (finger.does === 'steers') {
				if (this.#drag) this.#drag.now = x;
			} else if (!looks.may) finger.does = 'nothing';
			else if (finger.does === 'turns') looks.turn(dx, dy, false);
			else if (finger.does === 'pans') looks.pan(dx, dy);
			return;
		}
		const does = this.#touch();
		if (does === 'steers') {
			// From where it is now, so that the wheel doesn't jump.
			if (!this.#drag) this.#drag = { id, from: finger.x, now: x };
			else if (this.#drag.id === id) this.#drag.now = x;
			Object.assign(finger, { x, y });
			return;
		}
		this.#drag = undefined;
		const other = [...this.#fingers].find(([one]) => one !== id)?.[1];
		if (!other) {
			Object.assign(finger, { x, y });
			// A tap isn't a drag.
			const [fromX, fromY] = finger.from;
			if (finger.does === 'turns' || Math.hypot(x - fromX, y - fromY) > TAP.moves) {
				finger.does = 'turns';
				looks.turn(dx, dy, true);
			}
			return;
		}
		// Two of them: what's between them follows.
		const before = Math.hypot(finger.x - other.x, finger.y - other.y);
		Object.assign(finger, { x, y });
		const now = Math.hypot(x - other.x, y - other.y);
		looks.pan(dx / 2, dy / 2);
		if (before > 20 && now > 20)
			looks.zoom(before / now, ...this.#at((x + other.x) / 2, (y + other.y) / 2));
	}
	release() {
		this.#held.clear();
		this.#fingers.clear();
		this.#drag = undefined;
		this.pedals.gas = this.pedals.brake = false;
	}
	/** What the driver wants right now. */
	read(): Input {
		if (this.auto) return this.auto();
		const on = (what: string) => [...this.#held].some((code) => KEYS[code] === what);
		const out: Input = {
			gas: on('gas') || this.pedals.gas ? 1 : 0,
			brake: on('brake') || this.pedals.brake ? 1 : 0,
			steer: Number(on('left')) - Number(on('right'))
		};
		if (this.#drag) out.steer = clamp((this.#drag.from - this.#drag.now) / 90, -1, 1);
		const pad = navigator.getGamepads?.().find((one) => one?.mapping === 'standard');
		if (pad) {
			const axis = pad.axes[0];
			if (Math.abs(axis) > 0.08)
				out.steer = -Math.sign(axis) * ((Math.abs(axis) - 0.08) / 0.92) ** 1.5;
			out.gas = Math.max(out.gas, pad.buttons[7].value);
			out.brake = Math.max(out.brake, pad.buttons[6].value);
			const presses: [number, Press][] = [
				[4, 'left'],
				[5, 'right'],
				[3, 'view'],
				[2, 'lights'],
				[1, 'stability'],
				[8, 'spare'],
				[9, 'pause'],
				[0, 'again']
			];
			for (const [k, what] of presses) {
				if (pad.buttons[k].pressed && !this.#buttons[k]) this.#press(what);
				this.#buttons[k] = pad.buttons[k].pressed;
			}
		}
		return out;
	}
	dispose() {
		this.#stop.abort();
	}
}
