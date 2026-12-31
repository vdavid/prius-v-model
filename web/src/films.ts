/** Our own films, made from the assemblies' files by blender/leaks.mjs and blender/planetary-film.mjs. `pnpm films` makes the web's copies. */
export interface Film {
	id: string;
	/** Below private/videos/ in the main clone. */
	from: string;
	name: string;
	text: string;
	/** Second of the still. */
	still: number;
	language?: string;
}
export const FILMS: Film[] = [
	{
		id: 'power-split',
		from: 'bolygomu/bolygomu.mp4',
		name: 'The power split',
		text: 'Two motors, one engine, and the set of gears between them, in four situations. 300 times slower than real.',
		still: 20,
		language: 'Captions in Hungarian'
	},
	{
		id: 'engine-coolant',
		from: 'engine-coolant.mp4',
		name: 'Engine coolant',
		text: 'Pours coolant in, and follows it to everything it reaches. This is how we find leaks in the model.',
		still: 13
	},
	{
		id: 'hybrid-coolant',
		from: 'hybrid-coolant.mp4',
		name: 'Hybrid coolant',
		text: 'The second loop, for the inverter and the motors. It never meets the first one.',
		still: 13
	},
	{
		id: 'engine-oil',
		from: 'engine-oil.mp4',
		name: 'Engine oil',
		text: 'From the pan through pump and filter, and up to the camshafts.',
		still: 17
	},
	{
		id: 'brake-lines',
		from: 'brake-lines.mp4',
		name: 'Brake fluid',
		text: 'From the booster under the hood to all four wheels.',
		still: 13
	},
	{
		id: 'cylinder-1',
		from: 'cylinder-1.mp4',
		name: 'One cylinder',
		text: 'Two turns of the crank: in, squeeze, burn, out. When exactly the valves open is a guess.',
		still: 9
	},
	{
		id: 'intake-air',
		from: 'intake-air.mp4',
		name: 'Air on its way in',
		text: 'From the inlet through the filter and the throttle to the valves.',
		still: 13
	},
	{
		id: 'egr',
		from: 'egr.mp4',
		name: 'Exhaust gas, back into the engine',
		text: 'Where the EGR is in the car, what it links and does, when its valve is open, and what soot does to it. How much flows is simplified.',
		still: 9.5
	},
	{
		id: 'egr-hu',
		from: 'egr-hu.mp4',
		name: 'Az EGR, magyarul',
		text: 'The same film about the EGR.',
		still: 9.5,
		language: 'Captions in Hungarian'
	},
	{
		id: 'exhaust',
		from: 'exhaust.mp4',
		name: 'Exhaust on its way out',
		text: 'From the valves through the catalysts and both silencers to the tailpipe.',
		still: 13
	},
	{
		id: 'airbags',
		from: 'airbags.mp4',
		name: 'Seven airbags',
		text: 'Belts first, then the bags, up to 570 times slower than real. An illustration: the times are those of ordinary cars, and the shapes partly guessed.',
		still: 19
	}
];
