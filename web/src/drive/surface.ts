/**
 * What the road is covered with: bare tarmac, packed snow, or ice. Always the same for the same road, and the picture draws what the tires feel:
 * both ask here.
 */
import { clamp, hash, mix, noise, smooth } from './random';
import { hardness, HALF } from './road';
import { TUNE } from './tune';

export interface Cover {
	/** 0 is tarmac, 1 is packed snow. */
	snow: number;
	/** 1 is all ice. It lies on top of the rest. */
	ice: number;
}
/** Each piece of that length has one patch of ice, or none. */
const PIECE = 110;
/** Where most wheels go, to each side of the road's middle. The snow is gone there first. */
const TRACKS = [1.05, 2.65];

export function cover(seed: number, s: number, d: number): Cover {
	const far = Math.abs(d);
	const { snowy, icy, patch, bare } = TUNE.road;
	const edge = smooth(HALF - 0.45, HALF + 0.05, far + 0.25 * (noise(s, d, 2.5, seed + 51) - 0.5));
	if (far > HALF + 0.3 || s < bare - 80) return { snow: edge, ice: 0 };

	// Hills of noise reach over 0.5 half of the time, and over 0.6 a third of it.
	const long = noise(s, 0, 170, seed + 50);
	const much = smooth(-0.12, 0.12, long - mix(0.72, 0.36, snowy)) * smooth(bare - 80, bare, s);
	const track = 1 - smooth(0.2, 0.62, Math.min(...TRACKS.map((at) => Math.abs(far - at))));
	const rough = noise(s, d * 5, 4, seed + 52) - 0.5;
	const snow = smooth(
		0.32,
		0.62,
		much * 1.1 - 0.42 * track * (1 - much * 0.6) + 0.3 * rough * much
	);

	let ice = 0;
	const piece = Math.floor(s / PIECE);
	const pick = (n: number) => hash(piece, n, seed + 53);
	if (s > bare * 2 && pick(1) < mix(icy[0], icy[1], hardness(s))) {
		const at = (piece + mix(0.3, 0.7, pick(2))) * PIECE;
		const off = (s - at) / mix(patch.long[0], patch.long[1], pick(3));
		if (off * off < 1.6) {
			const wide = mix(patch.wide[0], patch.wide[1], pick(4));
			const across = (d - mix(-2.7, 2.7, pick(5))) / wide;
			const ragged = 0.45 * (noise(s, d * 2, 2.2, seed + 54) - 0.5);
			ice = 1 - smooth(0.82, 1, Math.hypot(off, across) + ragged);
		}
	}
	return { snow: Math.max(snow, edge), ice: ice * (1 - edge) };
}
export function gripOf({ snow, ice }: Cover) {
	const { tarmac, snow: packed, ice: glass } = TUNE.grip;
	return mix(mix(tarmac, packed, clamp(snow, 0, 1)), glass, ice);
}
