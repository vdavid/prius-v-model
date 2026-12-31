/**
 * How dirty a window is, place by place: a dry, gray film of salt, wet drops and flakes, and washer fluid. The wipers take it off where they sweep, and
 * the corners stay as they are. How fast each comes and goes is made up, so that it feels right.
 */
import type { Sweep } from './sweep';
import type { Glass } from './washers';

export class Pane {
	readonly glass: Glass;
	/** All of them 0 to 1. */
	readonly film: Float32Array;
	readonly wet: Float32Array;
	readonly fluid: Float32Array;
	/** The same for a picture: film, wet, fluid, and whether there's glass. */
	readonly pixels: Uint8Array;
	sweep?: Sweep;
	/** How dirty each place gets compared with others. */
	readonly #likes: Float32Array;
	/** How much fluid the blades have on them. */
	#blade = 0;
	#swept: number[] = [];
	/** Where the wiped place ends: there the picture takes the mean of what's around, or the edge would have teeth. */
	#edge: number[] = [];
	#due = { film: 0, wet: 0, seconds: 0 };

	constructor(glass: Glass, random: () => number) {
		this.glass = glass;
		const { length } = glass.y;
		const [wide] = glass.n;
		[this.film, this.wet, this.fluid, this.#likes] = [0, 1, 2, 3].map(
			() => new Float32Array(length)
		);
		this.pixels = new Uint8Array(length * 4);
		// Blotches some 10 cm wide: noise that's mixed with what's beside and above it.
		const likes = this.#likes;
		for (let k = 0; k < length; k++) {
			const beside = k % wide ? likes[k - 1] : 1;
			const above = k >= wide ? likes[k - wide] : 1;
			likes[k] = 0.47 * beside + 0.47 * above + 0.06 * (0.2 + 1.6 * random());
		}
		for (let k = 0; k < length; k++) {
			likes[k] = Math.min(Math.max(1 + (likes[k] - 1) * 2.2, 0.55), 1.35);
		}
		const there = Float32Array.from(glass.y, (high) => +(high >= 0));
		for (let k = 0; k < length; k++) this.pixels[k * 4 + 3] = 255 * this.#around(there, k);
	}
	setSweep(sweep: Sweep) {
		this.sweep = sweep;
		const all = [...sweep.first.keys()].filter((k) => this.glass.y[k] >= 0);
		this.#swept = all.filter((k) => sweep.first[k] <= 1);
		const wiped = sweep.first.map((at) => +(at <= 1));
		this.#edge = all.filter((k) => {
			const mean = this.#around(wiped, k);
			return mean > 0 && mean < 1;
		});
	}
	/** The mean of a place and the 24 around it. */
	#around(of: Float32Array, k: number) {
		const [wide, long] = this.glass.n;
		const [i, j] = [k % wide, Math.floor(k / wide)];
		let sum = 0;
		for (let b = Math.max(j - 2, 0); b <= Math.min(j + 2, long - 1); b++)
			for (let a = Math.max(i - 2, 0); a <= Math.min(i + 2, wide - 1); a++) sum += of[a + b * wide];
		return sum / 25;
	}
	/** All clean and dry. */
	clear() {
		for (const one of [this.film, this.wet, this.fluid]) one.fill(0);
		this.#blade = 0;
		this.#due = { film: 0, wet: 0, seconds: 0 };
		this.#changed();
	}
	/** Dirt and water that came in `seconds`, 1 for all of it. What's wet dries. A few times a second is enough. */
	grow(film: number, wet: number, seconds: number, often = 0.2) {
		const due = this.#due;
		due.film += film;
		due.wet += wet;
		due.seconds += seconds;
		if (due.seconds < often) return;
		const [dries, runs] = [Math.exp(-due.seconds / 45), Math.exp(-due.seconds / 5)];
		for (let k = 0; k < this.film.length; k++) {
			if (this.glass.y[k] < 0) continue;
			this.film[k] = Math.min(this.film[k] + due.film * this.#likes[k], 1);
			this.wet[k] = Math.min((this.wet[k] + due.wet) * dries, 1);
			this.fluid[k] *= runs;
		}
		this.#blade *= Math.exp(-due.seconds / 2);
		this.#due = { film: 0, wet: 0, seconds: 0 };
		this.#changed();
	}
	/** Washer fluid lands there. */
	splash(cell: number, much: number) {
		const [wide] = this.glass.n;
		for (const j of [-1, 0, 1])
			for (const i of [-1, 0, 1]) {
				const k = cell + i + j * wide;
				if (k >= 0 && k < this.fluid.length)
					this.fluid[k] = Math.min(this.fluid[k] + much * (i || j ? 0.5 : 1), 1);
			}
	}
	/** The blades go on from one place of their round to another, both 0 to 1. */
	wipe(from: number, to: number) {
		const { sweep, film, wet, fluid } = this;
		if (!sweep) return;
		const { first, last } = sweep;
		let taken = 0;
		for (const k of this.#swept) {
			const passes = (first[k] > from && first[k] <= to) || (last[k] > from && last[k] <= to);
			if (!passes) continue;
			taken += fluid[k];
			// They spread the fluid that they carry, and only with it the salt lets go. Drops alone smear it.
			const soaked = Math.min(Math.max(fluid[k], this.#blade), 1);
			film[k] *= 1 - Math.max(0.93 * soaked, 0.05 + 0.18 * Math.min(wet[k] * 2, 1));
			wet[k] *= 0.03;
			fluid[k] = Math.min(fluid[k] * 0.3, 0.25) + 0.1 * this.#blade;
		}
		// The water of some hundred soaked places is enough for all of the rubber.
		this.#blade = Math.min(this.#blade + taken / 120, 1);
		this.#changed();
	}
	/** Goes up with each change. What follows from all places is only worked out when somebody asks. */
	#now = 1;
	#known = { at: 0, dirt: 0, rain: 0, soaked: 0 };
	#drawn = 1;
	#changed() {
		this.#now++;
	}
	get #means() {
		if (this.#known.at !== this.#now) {
			const { film, wet, fluid } = this;
			let [dirt, rain, soaked] = [0, 0, 0];
			for (const k of this.#swept) {
				dirt += film[k];
				rain += wet[k];
				soaked += fluid[k];
			}
			const all = this.#swept.length || 1;
			this.#known = { at: this.#now, dirt: dirt / all, rain: rain / all, soaked: soaked / all };
		}
		return this.#known;
	}
	/** How dirty it is where the wipers sweep, 0 to 1, and how wet, as the car's sensor sees it. */
	get dirt() {
		return this.#means.dirt;
	}
	get rain() {
		return this.#means.rain;
	}
	get soaked() {
		return Math.max(this.#means.soaked, this.#blade);
	}
	/** Brings the pixels up to date, and tells whether any changed. */
	draw() {
		if (this.#drawn === this.#now) return false;
		this.#drawn = this.#now;
		const { pixels, film, wet, fluid } = this;
		for (let k = 0; k < film.length; k++) {
			pixels[k * 4] = film[k] * 255;
			pixels[k * 4 + 1] = wet[k] * 255;
			pixels[k * 4 + 2] = fluid[k] * 255;
		}
		for (const k of this.#edge) pixels[k * 4] = this.#around(film, k) * 255;
		return true;
	}
}
