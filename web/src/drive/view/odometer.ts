/** All km and liters so far, kept in the browser between visits. */
import { ODOMETER } from '../trip';

const KEY = 'drive-odometer';

export class Odometer {
	/** Meters and liters in this game, over all visits. */
	meters = 0;
	liters = 0;
	#kept = 0;

	constructor() {
		try {
			const known = JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<Odometer>;
			if (known.meters! > 0) this.meters = known.meters!;
			if (known.liters! > 0) this.liters = known.liters!;
		} catch {
			// Then it starts from the real car's.
		}
		this.#kept = this.meters;
	}
	get km() {
		return ODOMETER + this.meters / 1000;
	}
	add(meters: number, liters: number) {
		this.meters += meters;
		this.liters += liters;
		if (this.meters - this.#kept > 50) this.keep();
	}
	keep() {
		if (this.#kept === this.meters) return;
		this.#kept = this.meters;
		try {
			const { meters, liters } = this;
			localStorage.setItem(KEY, JSON.stringify({ meters, liters }));
		} catch {
			// Then it only counts until the page closes.
		}
	}
}
