/**
 * Who drives and who charges, in calm steps. The overlay's words, its light, and the arrows on the car's own display all follow this one
 * decision, so they can't disagree. The states and their words are those of David's phone app (car-logger, `logic/energy.ts`, MIT).
 */
import type { Flow } from './power';
import { REAL } from './real';

export type EnergyState =
	| 'standing'
	| 'electric'
	| 'engine'
	| 'engine-charging'
	| 'both'
	| 'braking'
	| 'coasting'
	| 'coasting-charging'
	| 'warming-up'
	| 'standing-charging';
export type Tone = 'fuel' | 'out' | 'in' | 'quiet';

/** Each switch has two edges, so a value hovering near one doesn't flip it. In km/h and kW. Lights and fans alone are no flow. */
const EDGES = { moving: [2, 1], engine: [1, 0.4], battery: [1.2, 0.85] };
/** Seconds that a new state has to last before it shows. Braking shows at once. */
const CALM = 0.25;

export const WORDS: Record<EnergyState, { title: string; tone: Tone }> = {
	standing: { title: 'Standing still', tone: 'quiet' },
	electric: { title: 'Driving on battery', tone: 'out' },
	engine: { title: 'Engine drives', tone: 'fuel' },
	'engine-charging': { title: 'Engine drives and charges', tone: 'fuel' },
	both: { title: 'Engine and battery drive', tone: 'out' },
	braking: { title: 'Braking charges battery', tone: 'in' },
	coasting: { title: 'Coasting', tone: 'quiet' },
	'coasting-charging': { title: 'Coasting charges battery', tone: 'in' },
	'warming-up': { title: 'Engine is warming up', tone: 'fuel' },
	'standing-charging': { title: 'Engine charges battery', tone: 'in' }
};

export class Energy {
	state: EnergyState = 'standing';
	/** What leaves the battery in kW, with lights and fans in it. Negative goes in, and 0 when it rests. */
	battery = 0;
	/** Whether petrol burns. */
	engine = false;
	#moving = false;
	#gives = false;
	#side = 0;
	#waited = 0;

	step(dt: number, kmh: number, flow: Flow) {
		const past = (was: boolean, value: number, [on, off]: number[]) =>
			was ? value >= off : value >= on;
		this.#moving = past(this.#moving, kmh, EDGES.moving);
		this.#gives = past(this.#gives, flow.engine, EDGES.engine);
		this.engine = flow.petrol > 0;
		const drawn = flow.battery + REAL.aside;
		const side = Math.sign(drawn);
		this.#side = past(this.#side === side, Math.abs(drawn), EDGES.battery) ? side : 0;
		this.battery = this.#side ? drawn : 0;
		const next = this.#read(flow);
		// Counted against what shows, so that two others taking turns can't hold on to an old one.
		this.#waited = next === this.state ? 0 : this.#waited + dt;
		if (next === 'braking' || this.#waited > CALM) this.state = next;
	}
	#read(flow: Flow): EnergyState {
		const [out, into] = [this.#side > 0, this.#side < 0];
		if (!this.#moving) {
			if (!this.engine) return 'standing';
			return into ? 'standing-charging' : 'warming-up';
		}
		if (flow.mode === 'braking') return 'braking';
		if (this.#gives) return into ? 'engine-charging' : out ? 'both' : 'engine';
		if (this.engine) return 'warming-up';
		return into ? 'coasting-charging' : out && flow.wheels > 0.5 ? 'electric' : 'coasting';
	}
}

/** The arrows of the car's energy monitor. */
export type Arrow =
	| 'battery-motor'
	| 'motor-wheels'
	| 'engine-wheels'
	| 'engine-motor'
	| 'wheels-motor'
	| 'motor-battery';
/**
 * Which arrows each state shows, from the pictures in the owner's manual (toyota-us-prius-v-my18, pages 97 and 98). It has none for driving and
 * charging at once: that one is a guess, put together from the two.
 */
export const ARROWS: Record<EnergyState, readonly Arrow[]> = {
	standing: [],
	coasting: [],
	'coasting-charging': ['wheels-motor', 'motor-battery'],
	'warming-up': [],
	electric: ['battery-motor', 'motor-wheels'],
	both: ['battery-motor', 'motor-wheels', 'engine-wheels'],
	engine: ['engine-wheels'],
	'engine-charging': ['engine-wheels', 'engine-motor', 'motor-battery'],
	braking: ['wheels-motor', 'motor-battery'],
	'standing-charging': ['engine-motor', 'motor-battery']
};
