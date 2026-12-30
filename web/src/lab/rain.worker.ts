/** Lets it rain away from the page, so that its controls stay quick. The page asks for one picture at a time. */
import { loadPack } from '../car/pack';
import type { RainPack } from './types';
import { unpack } from './unpack';
import { unbits, Water, type Rainfall } from './water';

export type Ask =
	| { type: 'load'; url: string; most: number; full: number }
	| { type: 'rain'; rain: Rainfall & { mm?: number }; pour?: number }
	| { type: 'open'; lids: string[] }
	| { type: 'clear' }
	| { type: 'frame'; seconds: number; places: Float32Array };
export type Answer =
	| { type: 'ready' }
	| { type: 'failed' }
	| {
			type: 'frame';
			places: Float32Array;
			high: number;
			/** Seconds that went by in the rain. */
			went: number;
			/** All in milliliters. */
			poured: number;
			on: number;
			gone: number;
			inside: number[];
			crowded: boolean;
	  };

const say = (answer: Answer, give: Transferable[] = []) =>
	(self as unknown as Worker).postMessage(answer, give);

let water: Water | undefined;
let pack: ReturnType<typeof unpack<RainPack>> | undefined;
let base: Uint8Array | undefined;
let rain: Rainfall = {};
let owed = 0;

/** The car's walls with these doors and lids open. */
function walls(open: string[]): Uint8Array {
	const { head, arrays } = pack!;
	const size = head.n[0] * head.n[1] * head.n[2];
	base ??= unbits(arrays.walls as Uint8Array, size);
	if (!head.lids) return base;
	const kind = base.slice();
	for (const id of Object.keys(head.lids)) {
		let i = 0;
		for (const step of arrays[`${id}-${open.includes(id) ? 'open' : 'shut'}`])
			kind[(i += step)] = 1;
	}
	return kind;
}

self.onmessage = async ({ data }: MessageEvent<Ask>) => {
	if (data.type === 'load')
		try {
			pack = unpack<RainPack>(await (await loadPack(data.url)).arrayBuffer());
			base = undefined;
			const { gone, dry } = pack.head;
			water = new Water(pack.head, walls([]), { gone, dry, most: data.most, full: data.full });
			say({ type: 'ready' });
		} catch {
			say({ type: 'failed' });
		}
	else if (!water) return;
	else if (data.type === 'rain') {
		rain = data.rain;
		// Where the test pours, when it isn't from the sky.
		if (data.pour && pack?.arrays.sources)
			rain.line = { cubes: pack.arrays.sources as Int32Array, liters: data.pour };
	} else if (data.type === 'open') water.setWalls(walls(data.lids));
	else if (data.type === 'clear') water.clear();
	else if (data.type === 'frame') {
		const until = performance.now() + 22;
		owed = Math.min(owed + data.seconds, 1);
		let went = 0;
		while (owed >= water.tick) {
			water.pour(rain);
			water.step();
			owed -= water.tick;
			went += water.tick;
			if (performance.now() > until) owed = 0;
		}
		const high = water.write(data.places);
		const { ml } = water;
		say(
			{
				type: 'frame',
				places: data.places,
				high,
				went,
				poured: (water.poured - water.missed) * ml,
				on: water.on * ml,
				gone: water.gone * ml,
				inside: water.inside.map((many) => many * ml),
				crowded: water.crowded
			},
			[data.places.buffer]
		);
	}
};
