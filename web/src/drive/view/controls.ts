/** Keys, a gamepad, a finger or the mouse on the picture, and the two pedals on a phone. */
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
	| 'machine';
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
	KeyP: 'pause',
	Escape: 'pause',
	Enter: 'again'
};
export class Controls {
	/** The pedals on the screen. */
	readonly pedals = { gas: false, brake: false };
	/** A script that drives, for `pnpm smoke`. */
	auto?: () => Input;
	readonly #held = new Set<string>();
	readonly #stop = new AbortController();
	#drag?: { id: number; from: number; now: number };
	#buttons: boolean[] = [];
	readonly #press: (what: Press) => void;

	constructor(canvas: HTMLCanvasElement, press: (what: Press) => void) {
		this.#press = press;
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
		addEventListener('keyup', (event) => this.#held.delete(event.code), { signal });
		addEventListener('blur', () => this.release(), { signal });
		canvas.addEventListener(
			'pointerdown',
			(event) => {
				if (event.button || this.#drag) return;
				this.#drag = { id: event.pointerId, from: event.clientX, now: event.clientX };
				canvas.setPointerCapture(event.pointerId);
			},
			{ signal }
		);
		canvas.addEventListener(
			'pointermove',
			(event) => {
				if (event.pointerId === this.#drag?.id) this.#drag.now = event.clientX;
			},
			{ signal }
		);
		for (const name of ['pointerup', 'pointercancel'] as const)
			canvas.addEventListener(
				name,
				(event) => {
					if (event.pointerId === this.#drag?.id) this.#drag = undefined;
				},
				{ signal }
			);
	}
	release() {
		this.#held.clear();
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
