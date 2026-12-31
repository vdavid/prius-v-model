/** Plays the car's voice, on the browser's own audio thread. The page sends what the drivetrain does, some 60 times a second. */
import { Voice, type Heard } from './voice';

declare const sampleRate: number;
declare function registerProcessor(name: string, processor: unknown): void;
declare class AudioWorkletProcessor {
	readonly port: MessagePort;
}
class Player extends AudioWorkletProcessor {
	readonly #voice = new Voice(sampleRate);
	constructor() {
		super();
		this.port.onmessage = ({ data }: MessageEvent<Heard>) => this.#voice.hear(data);
	}
	process(_: unknown, [[out]]: Float32Array[][]) {
		this.#voice.render(out);
		return true;
	}
}
registerProcessor('voice', Player);
