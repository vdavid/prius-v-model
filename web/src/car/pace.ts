/** The picture's quality: by itself, or as somebody chose it. */
export type Quality = 'auto' | 'high' | 'low';

/** In ms: how long all has to run smoothly before a step back up, at first and at most. */
const WAIT = { first: 5_000, most: 60_000 };
/** In ms: a step up that lasted less was too much. */
const HELD = 15_000;

/**
 * How far down the picture's quality is: 0 is the best. A device that can't keep up goes down a step, and once
 * it has kept up for a while, back up one. If that was too much again, it waits twice as long before the next try.
 */
export class Pace {
	level = 0;
	#slow = 0;
	#fine = 0;
	#wait = WAIT.first;
	/** How long ago the last step up was. */
	#since = Infinity;

	constructor(
		readonly most: number,
		/** A frame that took longer, in ms, is a late one. */
		readonly late = 21,
		readonly patience = 14
	) {}

	/** Takes a frame's time, and tells whether the level changed. */
	step(ms: number) {
		// One long pause isn't a slow device.
		if (ms > 80) return false;
		this.#since += ms;
		if (ms > this.late) {
			this.#fine = Math.max(0, this.#fine - 500);
			if (++this.#slow < this.patience || this.level >= this.most) return false;
			this.level++;
			this.#wait = this.#since < HELD ? Math.min(this.#wait * 2, WAIT.most) : WAIT.first;
			this.#slow = this.#fine = 0;
			return true;
		}
		this.#slow = Math.max(0, this.#slow - 0.4);
		if (!this.level || (this.#fine += ms) < this.#wait) return false;
		this.level--;
		this.#slow = this.#fine = this.#since = 0;
		return true;
	}
	reset() {
		this.level = this.#slow = this.#fine = 0;
		this.#wait = WAIT.first;
		this.#since = Infinity;
	}
}
