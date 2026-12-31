/** From the whole car to the way of the gas, stop by stop: what one sees. What one reads is in `hu.ts` and `en.ts`. */
import type { Journey, Stop, Tag } from '../types';
import { EGR, engine, PLACES, SIDE, STREAMS } from './places';

/** A stop's words: its names stand in the order of its places. */
export interface Said {
	name: string;
	text: string | string[];
	tags?: string[];
}
type Seen = Omit<Stop, 'name' | 'text' | 'tags'> & { tags: Omit<Tag, 'name'>[] };
export const join = (seen: Seen[], said: Said[]): Stop[] =>
	seen.map(({ tags, ...stop }, k) => {
		const { tags: names = [], ...words } = said[k];
		if (names.length !== tags.length) throw new Error(`${words.name}: names and places differ`);
		return { ...stop, ...words, tags: tags.map((tag, i) => ({ ...tag, name: names[i] })) };
	});

const IN = { throttle: 'in', 'intake-manifold': 'in' } as const;
const OUT = { 'exhaust-manifold': 'out', 'exhaust-pipe': 'out' } as const;
/** Off, so that one looks down past them at what's behind the engine. */
const TOP = { cowl: 'ghost', 'cowl-tray': 'ghost', wipers: 'ghost' } as const;
const SEEN: Seen[] = [
	{
		look: { from: [3.0, 2.2, 4.4], at: [0, 0.72, 0.5] },
		tall: { from: [3.1, 2.7, 5.1], at: [0, 0.72, 0.62] },
		rest: 'solid',
		show: { hood: 'ghost', 'engine-cover': 'off', 'air-box': 'off', ...TOP, ...EGR },
		tags: [{ at: PLACES.egr, side: 'up', kind: 'this' }]
	},
	{
		look: { from: [0.12, 1.85, 3.45], at: [0, 0.8, 1.62] },
		tall: { from: [0.1, 2.15, 3.75], at: [0, 0.8, 1.58] },
		rest: 'solid',
		show: {},
		turn: { hood: 66 },
		tags: [
			{ at: PLACES.cover, side: 'up' },
			{ at: PLACES.airBox, side: 'down' },
			{ at: PLACES.inverter, side: 'right' }
		]
	},
	{
		look: { from: [0.42, 2.0, 2.75], at: [0.05, 0.76, 1.55] },
		tall: { from: [0.4, 2.35, 2.95], at: [0.04, 0.74, 1.55] },
		rest: 'solid',
		show: { hood: 'off', 'engine-cover': 'faint', 'air-box': 'faint', ...TOP, ...EGR },
		tags: [
			{ at: PLACES.egr, side: 'up', kind: 'this' },
			{ at: PLACES.motor, side: 'left' },
			{ at: PLACES.inverter, side: 'right' }
		]
	},
	{
		look: { from: [-0.55, 1.35, 2.95], at: [-0.13, 0.66, 1.65] },
		tall: { from: [-0.6, 1.5, 3.3], at: [-0.17, 0.66, 1.65] },
		show: engine({ ...IN, 'air-box': 'in' }),
		streams: ['air'],
		tags: [
			{ at: PLACES.air, side: 'down', kind: 'in' },
			{ at: PLACES.airBox, side: 'up', kind: 'in' },
			{ at: PLACES.cylinders, side: 'right' }
		]
	},
	{
		look: { from: [2.1, 1.25, 1.35], at: [0, 0.56, 1.32] },
		tall: { from: [2.5, 1.45, 1.35], at: [0, 0.55, 1.36] },
		show: engine({ ...IN, ...OUT, 'air-box': 'in' }),
		streams: ['air', 'out'],
		tags: [
			{ at: PLACES.airBox, side: 'up', kind: 'in' },
			{ at: PLACES.cylinders, side: 'up' },
			{ at: PLACES.catalyst, side: 'down', kind: 'out' }
		]
	},
	{
		look: SIDE,
		tall: { from: [1.95, 1.25, 1.62], at: [0, 0.62, 1.47] },
		show: engine({ ...IN, ...OUT, ...EGR }),
		streams: ['egr', 'shared'],
		tags: [
			{ at: PLACES.manifold, side: 'left', kind: 'in' },
			{ at: PLACES.egr, side: 'up', kind: 'this' },
			{ at: PLACES.exhaust, side: 'down', kind: 'out' }
		]
	},
	{
		look: { from: [1.15, 0.92, 0.75], at: [0.03, 0.6, 1.32] },
		show: engine({ 'exhaust-manifold': 'this', 'exhaust-pipe': 'ghost', 'egr-cooler': 'solid' }),
		streams: ['out', 'egr'],
		at: 0,
		tags: [
			{ at: PLACES.cylinders, side: 'up', kind: 'from' },
			{ at: PLACES.leaves, side: 'down', kind: 'this' },
			{ at: PLACES.cooler, side: 'right', kind: 'to' }
		]
	},
	{
		look: { from: [1.0, 1.08, 1.12], at: [0.1, 0.71, 1.4] },
		show: engine({
			'exhaust-manifold': 'solid',
			'egr-cooler': 'this',
			'egr-valve': 'solid',
			'egr-pipe': 'ghost'
		}),
		streams: ['egr'],
		at: 1,
		tags: [
			{ at: [0.13, 0.665, 1.243], side: 'down', kind: 'from' },
			{ at: PLACES.cooler, side: 'up', kind: 'this' },
			{ at: PLACES.valve, side: 'left', kind: 'to' }
		]
	},
	{
		look: { from: [0.82, 1.08, 1.75], at: [0.12, 0.735, 1.49] },
		show: engine({
			'exhaust-manifold': 'ghost',
			'egr-cooler': 'solid',
			'egr-valve': 'this',
			'egr-pipe': 'solid',
			'intake-manifold': 'ghost'
		}),
		streams: ['egr'],
		at: 2,
		tags: [
			{ at: PLACES.cooler, side: 'up', kind: 'from' },
			{ at: PLACES.valve, side: 'up', kind: 'this' },
			{ at: PLACES.pipe, side: 'down', kind: 'to' }
		]
	},
	{
		look: { from: [0.95, 1.0, 2.2], at: [0.06, 0.69, 1.6] },
		show: engine({
			'exhaust-manifold': 'ghost',
			'egr-cooler': 'ghost',
			'egr-valve': 'solid',
			'egr-pipe': 'this',
			'intake-manifold': 'solid'
		}),
		streams: ['egr'],
		at: 3,
		tags: [
			{ at: PLACES.valve, side: 'up', kind: 'from' },
			{ at: PLACES.pipe, side: 'down', kind: 'this' },
			{ at: PLACES.manifold, side: 'left', kind: 'to' }
		]
	},
	{
		look: { from: [0.3, 1.2, 2.55], at: [-0.1, 0.67, 1.62] },
		show: engine({
			'egr-cooler': 'ghost',
			'egr-valve': 'ghost',
			'egr-pipe': 'solid',
			'intake-manifold': 'ghost'
		}),
		streams: ['egr', 'shared'],
		at: 4,
		tags: [
			{ at: PLACES.pipe, side: 'up', kind: 'from' },
			{ at: [-0.16, 0.7, 1.77], side: 'down', kind: 'this' },
			{ at: [-0.18, 0.64, 1.56], side: 'up', kind: 'to' }
		]
	},
	{
		look: { from: [1.5, 1.95, 3.2], at: [0, 0.66, 1.45] },
		tall: { from: [1.6, 2.2, 3.6], at: [0, 0.64, 1.45] },
		show: engine({ skin: 'ghost', hood: 'faint', wheels: 'ghost', ...IN, ...OUT, ...EGR }),
		streams: ['egr', 'shared'],
		tags: [
			{ at: PLACES.manifold, side: 'left', kind: 'in' },
			{ at: PLACES.egr, side: 'up', kind: 'this' },
			{ at: PLACES.catalyst, side: 'right', kind: 'out' }
		]
	}
];

export const where = (label: string, chain: string[], said: Said[]): Journey => ({
	map: 'egr',
	poster: 'egr',
	label,
	chain,
	streams: STREAMS,
	stops: join(SEEN, said)
});
