/** All sounds are made here, from tones and noise. Off until somebody asks. */
import type { Driving } from '../driving';

export class Sound {
	readonly #context = new AudioContext();
	readonly #all = this.#context.createGain();
	readonly #engine = this.#context.createOscillator();
	readonly #low = this.#context.createOscillator();
	readonly #motor = this.#context.createOscillator();
	readonly #levels: Record<
		'engine' | 'motor' | 'air' | 'snow' | 'skid' | 'hiss' | 'siren',
		GainNode
	>;
	readonly #siren = this.#context.createOscillator();
	readonly #tone = this.#context.createBiquadFilter();
	readonly #air = this.#context.createBiquadFilter();

	constructor() {
		const context = this.#context;
		const level = () => {
			const gain = context.createGain();
			gain.gain.value = 0;
			gain.connect(this.#all);
			return gain;
		};
		this.#levels = {
			engine: level(),
			motor: level(),
			air: level(),
			snow: level(),
			skid: level(),
			hiss: level(),
			siren: level()
		};
		// Far off and through glass, a siren has only its low part left.
		const muffled = context.createBiquadFilter();
		muffled.type = 'lowpass';
		muffled.frequency.value = 900;
		this.#siren.type = 'triangle';
		this.#siren.connect(muffled).connect(this.#levels.siren);
		this.#all.gain.value = 0;
		this.#all.connect(context.destination);
		this.#engine.type = 'sawtooth';
		this.#low.type = 'triangle';
		this.#tone.type = 'lowpass';
		this.#engine.connect(this.#tone);
		this.#low.connect(this.#tone);
		this.#tone.connect(this.#levels.engine);
		this.#motor.connect(this.#levels.motor);

		const noise = context.createBuffer(1, context.sampleRate * 2, context.sampleRate);
		const data = noise.getChannelData(0);
		for (let k = 0; k < data.length; k++) data[k] = Math.random() * 2 - 1;
		const source = context.createBufferSource();
		source.buffer = noise;
		source.loop = true;
		const band = (type: BiquadFilterType, frequency: number, q: number) => {
			const filter = context.createBiquadFilter();
			filter.type = type;
			filter.frequency.value = frequency;
			filter.Q.value = q;
			source.connect(filter);
			return filter;
		};
		this.#air.type = 'lowpass';
		source.connect(this.#air);
		this.#air.connect(this.#levels.air);
		band('lowpass', 210, 0.8).connect(this.#levels.snow);
		band('bandpass', 1250, 5).connect(this.#levels.skid);
		band('bandpass', 620, 0.7).connect(this.#levels.hiss);
		for (const one of [this.#engine, this.#low, this.#motor, this.#siren, source]) one.start();
	}
	step(car: Driving, on: boolean) {
		const { currentTime } = this.#context;
		const set = (param: AudioParam, value: number) =>
			param.setTargetAtTime(value, currentTime, 0.06);
		const { rpm, engine, battery } = car.hybrid.flow;
		const fast = car.kmh / 165;
		// Four cylinders fire twice per turn.
		const fires = Math.max(rpm, 600) / 30;
		set(this.#engine.frequency, fires);
		set(this.#low.frequency, fires / 2);
		set(this.#tone.frequency, 130 + rpm * 0.1);
		set(this.#levels.engine.gain, rpm ? 0.05 + (0.16 * engine) / 73 : 0);
		set(this.#motor.frequency, 90 + car.kmh * 17);
		set(
			this.#levels.motor.gain,
			Math.min(Math.abs(battery) / 27, 1) * 0.012 * Math.min(car.kmh / 8, 1)
		);
		set(this.#air.frequency, 180 + 900 * fast);
		set(this.#levels.air.gain, 0.02 + 0.34 * fast ** 1.4);
		set(this.#levels.snow.gain, 0);
		// On tarmac a sliding tire sings, and on snow it hisses.
		const loud = (white: boolean) =>
			car.corners.reduce(
				(sum, { slides, under, load }) =>
					sum + (load && under.white > 0.5 === white ? Math.min(slides / 6, 1) : 0),
				0
			) / 4;
		set(this.#levels.skid.gain, 0.13 * loud(false));
		set(this.#levels.hiss.gain, 0.2 * loud(true));
		set(this.#all.gain, on ? 0.8 : 0);
	}
	/** A dull thud, from 0 to 1. */
	thud(hard: number) {
		const { currentTime: now } = this.#context;
		const [tone, gain] = [this.#context.createOscillator(), this.#context.createGain()];
		tone.frequency.setValueAtTime(95, now);
		tone.frequency.exponentialRampToValueAtTime(38, now + 0.25);
		gain.gain.setValueAtTime(0.25 + 0.45 * hard, now);
		gain.gain.exponentialRampToValueAtTime(0.001, now + 0.35);
		tone.connect(gain).connect(this.#all);
		tone.start(now);
		tone.stop(now + 0.36);
	}
	/** How much the wheels plow. */
	plow(much: number) {
		this.#levels.snow.gain.setTargetAtTime(0.8 * much, this.#context.currentTime, 0.06);
	}
	/** A siren that far away, going up and down every four seconds. `Infinity`: none. */
	siren(far: number, time: number) {
		const { currentTime } = this.#context;
		const height = 0.5 - 0.5 * Math.cos((time * Math.PI * 2) / 4);
		this.#siren.frequency.setTargetAtTime(520 + 620 * height, currentTime, 0.05);
		this.#levels.siren.gain.setTargetAtTime(0.05 / (1 + (far / 28) ** 2), currentTime, 0.1);
	}
	/** The relay of the turn signals. */
	tick(high: boolean) {
		const { currentTime: now } = this.#context;
		const [tone, gain] = [this.#context.createOscillator(), this.#context.createGain()];
		tone.frequency.value = high ? 1900 : 1500;
		gain.gain.setValueAtTime(0.05, now);
		gain.gain.exponentialRampToValueAtTime(0.0005, now + 0.03);
		tone.connect(gain).connect(this.#all);
		tone.start(now);
		tone.stop(now + 0.04);
	}
	quiet() {
		this.#all.gain.setTargetAtTime(0, this.#context.currentTime, 0.05);
	}
	dispose() {
		void this.#context.close();
	}
}
