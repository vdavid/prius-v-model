/** Where things are in the car, and which way air and exhaust gas go: for the lesson's journeys and the page about cleaning. No words in here. */
import { TRUNK, TWIGS } from '../../../../blender/gas-way.mjs';
import type { At, Look } from '../../lab/stage';
import type { Dirt, Show, Stream } from '../types';

/** One color, one meaning, in the whole lesson: fresh air, and burned gas, which stays orange when it has cooled down, only paler. */
export const COLORS = { air: '#5aa8ff', gas: '#ff8a4c', cooled: '#ffc59b' };

/** The four cylinders, from the car's right. */
const X = [0, 1, 2, 3].map((k) => -0.268 + 0.0875 * k);
const trunk = TRUNK as At[];
const twigs = TWIGS as At[][];
export const STREAMS: Record<string, Stream> = {
	air: {
		ways: [
			[
				[-0.5, 0.66, 2.0],
				[-0.42, 0.666, 1.84],
				[-0.27, 0.666, 1.88],
				[-0.1, 0.67, 1.89],
				[0.02, 0.7, 1.8],
				[0.03, 0.85, 1.78],
				[-0.07, 0.862, 1.73],
				[-0.168, 0.82, 1.754],
				[-0.168, 0.71, 1.802],
				[-0.165, 0.6, 1.78],
				[-0.15, 0.51, 1.73],
				[-0.14, 0.55, 1.68]
			],
			...X.map((x): At[] => [
				[-0.14, 0.55, 1.68],
				[x * 0.8 - 0.03, 0.6, 1.72],
				[x, 0.68, 1.755],
				[x, 0.72, 1.71],
				[x, 0.69, 1.61],
				[x, 0.65, 1.55]
			])
		],
		// Lighter than the parts that they run through.
		from: '#cfe5ff',
		wide: 0.012
	},
	out: {
		ways: [
			...X.map((x): At[] => [
				[x, 0.65, 1.53],
				[x, 0.68, 1.43],
				[x * 0.75 + 0.01, 0.62, 1.36],
				[0.022, 0.508, 1.316]
			]),
			[
				[0.022, 0.508, 1.316],
				[0.017, 0.4, 1.2],
				[-0.002, 0.325, 1.08],
				[-0.04, 0.259, 0.96],
				[-0.02, 0.25, 0.6],
				[-0.02, 0.245, 0.1],
				[-0.04, 0.216, -0.24],
				[-0.14, 0.187, -0.62],
				[-0.12, 0.2, -0.96],
				[-0.285, 0.388, -1.2],
				[-0.42, 0.345, -1.5],
				[-0.46, 0.34, -2.16]
			]
		],
		from: '#ffe2cf',
		wide: 0.012
	},
	egr: { ways: [trunk], from: COLORS.gas, to: COLORS.cooled, wide: 0.008 },
	shared: { ways: twigs, from: COLORS.cooled, wide: 0.005 }
};
/** Soot in the cooler, at the valve, and in the manifold's own ways. */
export const DIRT: Dirt[] = [
	{ way: trunk.slice(4, 8), from: 0, to: 1, wide: 0.013, many: 240 },
	{ way: trunk.slice(7, 13), from: 0.05, to: 0.9, wide: 0.009, many: 60 },
	...twigs.map((way): Dirt => ({ way: way.slice(1), from: 0, to: 0.95, wide: 0.0055, many: 34 }))
];

export const PLACES = {
	egr: [0.15, 0.77, 1.44],
	motor: [-0.2, 0.87, 1.55],
	cover: [-0.15, 0.89, 1.58],
	airBox: [0.03, 0.88, 1.8],
	inverter: [0.33, 0.87, 1.6],
	air: [-0.5, 0.66, 1.98],
	manifold: [0.02, 0.69, 1.74],
	cylinders: [-0.05, 0.63, 1.55],
	exhaust: [0.03, 0.47, 1.29],
	catalyst: [0.017, 0.385, 1.16],
	leaves: [0.05, 0.535, 1.3],
	cooler: [0.13, 0.75, 1.36],
	valve: [0.13, 0.8, 1.52],
	pipe: [0.15, 0.652, 1.595],
	inlet: [0.06, 0.73, 1.676],
	small: [-0.05, 0.69, 1.655]
} satisfies Record<string, At>;

/** From the car's left: its front is on the left of the picture, so air comes from there, and exhaust goes away to the right. */
export const SIDE: Look = { from: [1.75, 1.12, 1.62], at: [0.0, 0.62, 1.47] };
const inside: Record<string, Show> = {
	block: 'ghost',
	pistons: 'solid',
	skin: 'faint',
	hood: 'faint',
	glass: 'faint',
	wheels: 'faint'
};
export const engine = (more: Record<string, Show>) => ({ ...inside, ...more });
export const EGR = { 'egr-cooler': 'this', 'egr-valve': 'this', 'egr-pipe': 'this' } as const;
