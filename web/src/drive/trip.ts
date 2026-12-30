/** What the drive took so far: the numbers that Prius owners play with. All of them follow from what `power.ts` burns. */
/** Below that many meters, an average is mostly about getting going. */
export const LEAST = 300;
/** David's own car on 2026-12-30, in km. A constant, no link to the car. */
export const ODOMETER = 380392;
/** One car on the display for that much charge from braking, in kWh. Toyota's own number, from the owner's manual. */
export const LEAF = 0.03;
/** Seconds that "now" looks back. */
const SPAN = 2.5;

export interface Minute {
	liters: number;
	meters: number;
	/** kWh that braking brought back. */
	back: number;
}
export const per100 = (liters: number, meters: number) => (liters / meters) * 1e5;

export class Trip {
	liters = 0;
	/** All that the wheels rolled, in meters. */
	meters = 0;
	seconds = 0;
	/** By minutes, the newest last. */
	readonly minutes: Minute[] = [{ liters: 0, meters: 0, back: 0 }];
	#liters = 0;
	#meters = 0;

	/** `braked` is the kW that braking brings back. */
	step(dt: number, meters: number, liters: number, braked: number) {
		this.liters += liters;
		this.meters += meters;
		const minute = Math.floor(this.seconds / 60);
		this.seconds += dt;
		if (Math.floor(this.seconds / 60) > minute) {
			this.minutes.push({ liters: 0, meters: 0, back: 0 });
			if (this.minutes.length > 11) this.minutes.shift();
		}
		const now = this.minutes.at(-1)!;
		now.liters += liters;
		now.meters += meters;
		now.back += (braked * dt) / 3600;
		const fades = Math.exp(-dt / SPAN);
		this.#liters = this.#liters * fades + liters;
		this.#meters = this.#meters * fades + meters;
	}
	/** l/100 km since the start, once there's enough road to say so. */
	get average() {
		return this.meters > LEAST ? per100(this.liters, this.meters) : undefined;
	}
	/** l/100 km right now. Nothing while it hardly moves, since that would be endless. */
	get now() {
		return this.#meters > SPAN * 1.4 ? per100(this.#liters, this.#meters) : undefined;
	}
}
