/**
 * All sounds are made here, from tones and noise. Off until somebody asks. The car's own voice, engine, motors, tires, and wind, is `voice.ts`, on the
 * audio thread. What happens now and then is here: skids, sirens, thuds, airbags, a flat tire.
 */
import type { Driving } from '../driving';
import { heardOf } from './heard';
import voice from './voice.worklet?worker&url';

export class Sound {
	readonly #context = new AudioContext();
	readonly #all = this.#context.createGain();
	readonly #levels: Record<
		'snow' | 'skid' | 'hiss' | 'siren' | 'flap' | 'leak' | 'pump' | 'wiper',
		GainNode
	>;
	readonly #siren = this.#context.createOscillator();
	/** Goes with the turns of the wheels. */
	readonly #beat = this.#context.createOscillator();
	#leaks = false;
	#voice?: AudioWorkletNode;
	#sleeps?: ReturnType<typeof setTimeout>;

	constructor() {
		const context = this.#context;
		const level = () => {
			const gain = context.createGain();
			gain.gain.value = 0;
			gain.connect(this.#all);
			return gain;
		};
		this.#levels = {
			snow: level(),
			skid: level(),
			hiss: level(),
			siren: level(),
			flap: level(),
			leak: level(),
			pump: level(),
			wiper: level()
		};
		// Far off and through glass, a siren has only its low part left.
		const muffled = context.createBiquadFilter();
		muffled.type = 'lowpass';
		muffled.frequency.value = 900;
		this.#siren.type = 'triangle';
		this.#siren.connect(muffled).connect(this.#levels.siren);
		this.#all.gain.value = 0;
		this.#all.connect(context.destination);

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
		band('lowpass', 210, 0.8).connect(this.#levels.snow);
		band('bandpass', 1250, 5).connect(this.#levels.skid);
		band('bandpass', 620, 0.7).connect(this.#levels.hiss);
		band('highpass', 2600, 0.6).connect(this.#levels.leak);
		// The washer's pump, a small motor behind the bumper, and rubber on wet glass.
		const [whir, dull] = [context.createOscillator(), context.createBiquadFilter()];
		whir.type = 'sawtooth';
		whir.frequency.value = 172;
		dull.type = 'lowpass';
		dull.frequency.value = 700;
		whir.connect(dull).connect(this.#levels.pump);
		whir.start();
		band('bandpass', 480, 0.8).connect(this.#levels.wiper);
		// A flat tire: dull noise that swells with each piece of it that slaps the road.
		const flap = context.createGain();
		flap.gain.value = 0.25;
		band('lowpass', 260, 2.2).connect(flap).connect(this.#levels.flap);
		const deep = context.createGain();
		deep.gain.value = 0.9;
		this.#beat.type = 'sawtooth';
		this.#beat.frequency.value = 0;
		this.#beat.connect(deep).connect(flap.gain);
		for (const one of [this.#siren, this.#beat, source]) one.start();
		this.#speak().catch((error: unknown) => {
			if (this.#context.state !== 'closed') console.warn(error);
		});
	}
	async #speak() {
		const context = this.#context;
		await context.audioWorklet.addModule(voice);
		if (context.state === 'closed') return;
		this.#voice = new AudioWorkletNode(context, 'voice', { numberOfInputs: 0 });
		this.#voice.connect(this.#all);
	}
	/** `inside` is whether one sits in the car. */
	step(car: Driving, on: boolean, inside: boolean) {
		const { currentTime } = this.#context;
		const set = (param: AudioParam, value: number) =>
			param.setTargetAtTime(value, currentTime, 0.06);
		if (on) {
			clearTimeout(this.#sleeps);
			if (this.#context.state === 'suspended') void this.#context.resume();
			this.#voice?.port.postMessage(heardOf(car, inside));
		}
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
	/** Air that gets out, and then a tire that flaps. */
	tires({ corners, kmh }: Driving) {
		const { currentTime } = this.#context;
		const set = (param: AudioParam, value: number) =>
			param.setTargetAtTime(value, currentTime, 0.06);
		const flat = Math.max(...corners.map(({ air, load }) => (load ? 1 - air : 0)));
		// It hisses less and less.
		const leaks = corners.find((one) => one.leaks && one.air > 0);
		set(this.#levels.leak.gain, leaks ? 0.01 + 0.09 * leaks.air : 0);
		if (leaks && !this.#leaks) this.thud(0.15);
		this.#leaks = !!leaks;
		// The wheel goes around once in some 2 m, and it slaps twice.
		set(this.#beat.frequency, kmh / 3.6);
		set(this.#levels.flap.gain, 0.5 * flat ** 2 * Math.min(kmh / 18, 1));
	}
	/** Airbags: a crack, and then gas that rushes out. Real ones are far louder. */
	bang() {
		const context = this.#context;
		const { currentTime: now } = context;
		const noise = context.createBuffer(1, context.sampleRate * 0.9, context.sampleRate);
		const data = noise.getChannelData(0);
		for (let k = 0; k < data.length; k++) {
			const t = k / context.sampleRate;
			data[k] = (Math.random() * 2 - 1) * (Math.exp(-t * 60) + 0.12 * Math.exp(-t * 5));
		}
		const [source, tone, gain] = [
			context.createBufferSource(),
			context.createBiquadFilter(),
			context.createGain()
		];
		source.buffer = noise;
		tone.type = 'lowpass';
		tone.frequency.setValueAtTime(5200, now);
		tone.frequency.exponentialRampToValueAtTime(700, now + 0.5);
		gain.gain.value = 0.7;
		source.connect(tone).connect(gain).connect(this.#all);
		source.start(now);
		this.thud(0.8);
	}
	/** All doors unlock. */
	unlock() {
		this.tick(false);
		this.thud(0.05);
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
	/** The washer's pump runs or not, and how fast blades go over the glass, from 0 to 1. */
	wash(pumps: boolean, wipes: number) {
		const { currentTime } = this.#context;
		this.#levels.pump.gain.setTargetAtTime(pumps ? 0.012 : 0, currentTime, 0.04);
		this.#levels.wiper.gain.setTargetAtTime(0.05 * wipes, currentTime, 0.03);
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
		clearTimeout(this.#sleeps);
		// Nobody listens, so nothing needs to be worked out.
		this.#sleeps = setTimeout(() => void this.#context.suspend().catch(() => {}), 400);
	}
	dispose() {
		clearTimeout(this.#sleeps);
		void this.#context.close();
	}
}
