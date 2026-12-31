/**
 * What the road is covered with: bare tarmac, packed snow, or ice. Always the same for the same road, and the picture draws what the tires feel:
 * both ask here.
 */
import { clamp, hash, mix, noise, smooth } from './random';
import { type Deck, type Road } from './road';
import { Route } from './route';
import { TUNE } from './tune';

export interface Cover {
	/** 0 is tarmac, 1 is packed snow. */
	snow: number;
	/** 1 is all ice. It lies on top of the rest. */
	ice: number;
}
/** Each piece of that length has one patch of ice, or none. */
const PIECE = 110;
/** Where most wheels go, to each side of a lane's middle. The snow is gone there first. */
const TRACK = 0.8;

export function cover(
	road: Road,
	s: number,
	d: number,
	{ out, lat }: Deck = road.deck(s, d)
): Cover {
	const { seed } = road;
	const route = road instanceof Route ? road : undefined;
	const { snowy, icy, patch, bare } = TUNE.road;
	// Counted from home on both ways, so that one comes back over the same snow.
	const { s: at, d: off } = route?.own(s, d) ?? { s, d };
	const edge = smooth(-0.45, 0.05, out + 0.25 * (noise(at, off, 2.5, seed + 51) - 0.5));
	if (out > 0.3 || (!route && s < bare - 80)) return { snow: edge, ice: 0 };

	// Hills of noise reach over 0.5 half of the time, and over 0.6 a third of it.
	const long = noise(at, 0, 170, seed + 50);
	const much =
		smooth(-0.12, 0.12, long - mix(0.72, 0.36, route ? route.white(s) * 1.6 : snowy)) *
		(route ? 1 : smooth(bare - 80, bare, s));
	// Salt and many wheels.
	const salted = route && ['motorway', 'ramp'].includes(route.section(s).kind) ? 0.35 : 1;
	const track = 1 - smooth(0.2, 0.62, Math.abs(Math.abs(lat) - TRACK));
	const rough = noise(at, off * 5, 4, seed + 52) - 0.5;
	const snow = smooth(
		0.32,
		0.62,
		much * salted * 1.1 - 0.42 * track * (1 - much * 0.6) + 0.3 * rough * much
	);

	let ice = 0;
	const piece = Math.floor(at / PIECE);
	const pick = (n: number) => hash(piece, n, seed + 53);
	if ((route ? route.icy(s) : s > bare * 2) && pick(1) < mix(icy[0], icy[1], road.hard(s))) {
		const middle = (piece + mix(0.3, 0.7, pick(2))) * PIECE;
		const along = (at - middle) / mix(patch.long[0], patch.long[1], pick(3));
		if (along * along < 1.6) {
			const wide = mix(patch.wide[0], patch.wide[1], pick(4));
			const across = (off - mix(-2.7, 2.7, pick(5))) / wide;
			const ragged = 0.45 * (noise(at, off * 2, 2.2, seed + 54) - 0.5);
			ice = 1 - smooth(0.82, 1, Math.hypot(along, across) + ragged);
		}
	}
	return { snow: Math.max(snow, edge), ice: ice * (1 - edge) };
}
export function gripOf({ snow, ice }: Cover) {
	const { tarmac, snow: packed, ice: glass } = TUNE.grip;
	return mix(mix(tarmac, packed, clamp(snow, 0, 1)), glass, ice);
}
