/**
 * The wipers' lever and the washers, as the European owner's manual of this car has them (OM47821E, p. 268 to 270): the front ones have AUTO, slow, and
 * fast. In AUTO a sensor behind the glass sees drops, and never dry dirt, and choosing it makes them wipe once. Pulling the lever sprays for as long as
 * one holds it, and the wipers follow, a couple of times. Turning its end does the same for the rear one, which wipes now and then or all the time.
 */
import { arcsOf, type Arc } from './arcs';
import { AFTER, LATE, MOST, ROUND, TAP, type Side } from './blades';
import { Pane } from './pane';
import { Washer, type WasherPack } from './washers';

export const LEVERS = ['auto', 'slow', 'fast', 'off'] as const;
export const REARS = ['off', 'pauses', 'on'] as const;
export type Lever = (typeof LEVERS)[number];
export type Rear = (typeof REARS)[number];
export const SIDES: Side[] = ['front', 'rear'];
/** Seconds between two sweeps of the rear wiper when it wipes now and then. A guess. */
const PAUSE = 7;
/** As wet as that, 0 to 1, and the sensor asks for a sweep. A guess. */
const SEES = 0.1;
/** ml in the tank. The project's own fill test has 3.1 l. */
export const TANK = 3100;
/** What lands on both windows in a second, 1 for all that they can take. */
export interface Weather {
	front: { film: number; wet: number };
	rear: { film: number; wet: number };
}

class Wiper {
	/** Its place in the round, 0 to 1, and how many rounds it still has to go. */
	at = 0;
	owes = 0;
	/** Seconds that it has rested, and until it follows the water. */
	rests = Infinity;
	waits = 0;
	get moves() {
		return this.at > 0 || (this.owes > 0 && this.waits <= 0);
	}
}

export class Wash {
	readonly panes: Record<Side, Pane>;
	readonly pumps: Record<Side, Washer>;
	readonly wipers = { front: new Wiper(), rear: new Wiper() };
	lever: Lever = 'auto';
	rear: Rear = 'off';
	/** ml that left the tank. */
	used = 0;
	/** Which pump runs, and whether somebody still holds its button. */
	#on?: Side;
	#held = false;
	#ran = 0;
	#gave = 0;
	/** A sweep went over dry, clean glass, or over dry dirt: seconds since then. */
	#dry = { front: Infinity, rear: Infinity };
	#smears = { front: Infinity, rear: Infinity };
	readonly #pack: WasherPack;
	readonly #random: () => number;
	readonly #arcs: Partial<Record<Side, Arc[]>> = {};
	/** How often the panes take in new dirt, in seconds. */
	often = 0.2;

	constructor(pack: WasherPack, random: () => number = Math.random) {
		this.#pack = pack;
		this.#random = random;
		this.panes = { front: new Pane(pack.windshield, random), rear: new Pane(pack.rear, random) };
		const only = (rear: boolean) =>
			Object.fromEntries(
				Object.entries(pack.ways).filter(([nozzle]) => nozzle.endsWith('rear') === rear)
			);
		const level = this.#level!;
		this.pumps = { front: new Washer(only(false), level), rear: new Washer(only(true), level) };
	}
	/** 0 to 1. */
	get share() {
		return Math.max(1 - this.used / TANK, 0);
	}
	get #level() {
		const [low, high] = this.#pack.tank;
		return this.share > 0 ? low + (high - low) * this.share : undefined;
	}
	/** A full tank, clean windows, and the lever where it was. */
	refill() {
		this.used = 0;
		for (const side of SIDES) {
			this.panes[side].clear();
			Object.assign(this.wipers[side], new Wiper());
		}
		this.release();
		this.#on = undefined;
	}
	setLever(to = LEVERS[(LEVERS.indexOf(this.lever) + 1) % LEVERS.length]) {
		this.lever = to;
		if (to === 'auto') this.wipers.front.owes = Math.max(this.wipers.front.owes, 1);
		if (to === 'off') this.wipers.front.owes = 0;
	}
	setRear(to = REARS[(REARS.indexOf(this.rear) + 1) % REARS.length]) {
		this.rear = to;
		this.wipers.rear.rests = Infinity;
		if (to === 'off') this.wipers.rear.owes = 0;
	}
	/** Starts a pump. It runs until `release`, and at least until it has sprayed a bit. */
	press(side: Side) {
		this.#on = side;
		this.#held = true;
		this.#ran = this.#gave = 0;
	}
	release() {
		this.#held = false;
	}
	/** The pump that runs, and the window that water lands on. */
	get pumping() {
		return this.#on;
	}
	get sprays(): Side | undefined {
		return SIDES.find((side) => this.pumps[side].mouths.some(({ nozzle }) => nozzle));
	}
	/** The jets of a side, once it sprayed. */
	arcs(side: Side): readonly Arc[] {
		return this.#arcs[side] ?? [];
	}
	/** What a driver should hear about, for a few seconds: wiping dry glass, or dirt that only smears. */
	get word(): { side: Side; what: 'dry' | 'smears' | 'empty' } | undefined {
		if (this.#on && !this.share) return { side: this.#on, what: 'empty' };
		for (const side of SIDES) {
			if (this.#on === side || this.wipers[side].owes >= AFTER) continue;
			if (this.#smears[side] < 5) return { side, what: 'smears' };
			if (this.#dry[side] < 5) return { side, what: 'dry' };
		}
	}

	step(seconds: number, weather: Weather) {
		this.#pump(seconds);
		for (const side of SIDES) {
			const { film, wet } = weather[side];
			this.panes[side].grow(film * seconds, wet * seconds, seconds, this.often);
			this.#wipe(side, seconds);
			this.#dry[side] += seconds;
			this.#smears[side] += seconds;
		}
	}
	#pump(seconds: number) {
		if (this.#on) {
			this.#ran += seconds;
			if (this.pumps[this.#on].mouths.length) this.#gave += seconds;
			if (this.#ran > MOST || !this.share || (!this.#held && this.#gave > TAP))
				this.#on = undefined;
		}
		for (const side of SIDES) {
			const pump = this.pumps[side];
			const on = this.#on === side;
			// At rest nothing in it moves, and it costs nothing.
			if (!on && !pump.mouths.length && (pump.held || !pump.trunk.flow)) continue;
			const nozzles = pump.lines.filter(({ nozzle }) => nozzle).length;
			// Once all of them spray, the flow stays as it is, and working it out anew would cost a millisecond a picture.
			const steady = on && this.#gave > 0.4 && pump.mouths.length === nozzles;
			const took = steady ? pump.trunk.flow * seconds : pump.step(seconds, on, this.#level);
			this.used = Math.max(this.used + took, 0);
			const mouths = pump.mouths.filter(({ nozzle }) => nozzle);
			// The one that's nearer to the valve begins a moment earlier.
			if (!mouths.length || mouths.length < nozzles) continue;
			const glass = side === 'front' ? this.#pack.windshield : this.#pack.rear;
			const arcs = (this.#arcs[side] ??= mouths.flatMap(({ nozzle, speed }) =>
				arcsOf(this.#pack.jets[nozzle!], speed, glass, side, 160 / mouths.length, this.#random)
			));
			for (const { cell } of arcs) this.panes[side].splash(cell, seconds * 2.5);
			// The rear nozzle sprays onto the upper edge, and the water runs down from there.
			if (side === 'rear')
				for (let k = 0; k < arcs.length; k += 8) {
					const down = Math.floor(this.#random() * Math.min(this.#gave * 30, glass.n[1]));
					const aside = Math.round((k / arcs.length - 0.5) * down * 0.7);
					this.panes.rear.splash(arcs[k].cell - down * glass.n[0] + aside, seconds * 12);
				}
			const wiper = this.wipers[side];
			if (!wiper.at && !wiper.owes) wiper.waits = LATE;
			wiper.owes = Math.max(wiper.owes, AFTER);
		}
	}
	#wipe(side: Side, seconds: number) {
		const wiper = this.wipers[side];
		const pane = this.panes[side];
		wiper.waits = Math.max(wiper.waits - seconds, 0);
		if (!wiper.at) {
			wiper.rests += seconds;
			const asks =
				side === 'front'
					? this.lever === 'slow' ||
						this.lever === 'fast' ||
						(this.lever === 'auto' && pane.rain > SEES)
					: this.rear === 'on' || (this.rear === 'pauses' && wiper.rests > PAUSE);
			if (asks) wiper.owes = Math.max(wiper.owes, 1);
			if (!wiper.owes || wiper.waits) return;
			const { rain, soaked, dirt } = pane;
			// The first of a wash comes with the water, so only sweeps without any count.
			if (rain < 0.03 && soaked < 0.05) {
				if (dirt > 0.2) this.#smears[side] = 0;
				else if (side === 'rear' ? this.rear !== 'off' : /slow|fast/.test(this.lever))
					this.#dry[side] = 0;
			}
		}
		const round = side === 'rear' ? ROUND.rear : ROUND[this.lever === 'fast' ? 'fast' : 'slow'];
		const from = wiper.at;
		const to = from + seconds / round;
		pane.wipe(from, Math.min(to, 1));
		wiper.at = to;
		if (to < 1) return;
		// It only ever stops where it parks.
		wiper.owes = Math.max(wiper.owes - 1, 0);
		wiper.rests = 0;
		const goesOn = wiper.owes > 0;
		wiper.at = goesOn ? to - 1 || 1e-6 : 0;
		if (goesOn) pane.wipe(0, wiper.at);
	}
}
