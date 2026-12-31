/** In ms: how much of a frame that comes late once counts, and of one among many. */
const [ONCE, MOST] = [100, 500];
/** In ms: how long the game may take to work out one frame's moves. */
const WORK = 100;

/**
 * How much of the time since the last frame the game has to catch up with. One long gap is a pause, such as a hidden tab, and the car mustn't
 * jump after it. But when frame after frame is late, the device is slow, and the drive goes on in real time, down to two pictures a second. Below
 * that, or when working out the moves itself is what takes so long, time passes more slowly, since each frame would else be later than the one before.
 */
export class Clock {
	#late = false;
	/** In ms: how long a second of the game took to work out last time. */
	#cost = 0;
	/** Takes the ms since the last frame, and gives those that count. */
	take(ms: number) {
		const again = this.#late;
		this.#late = ms > ONCE;
		if (!this.#late) return Math.max(ms, 0);
		if (!again) return ONCE;
		return Math.min(ms, MOST, Math.max(ONCE, (WORK / this.#cost) * 1000));
	}
	/** So long, in ms, it took to work out that many seconds. */
	worked(ms: number, seconds: number) {
		if (seconds > 0) this.#cost = ms / seconds;
	}
}
