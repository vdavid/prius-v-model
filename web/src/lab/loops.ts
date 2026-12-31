/** The loops that one can fill. Their names are in src/texts/, and the build makes a pack for each. */
export interface Loop {
	id: string;
	/** The test's name for it, in docs/leaks.md. */
	title: string;
	/** As it looks, or for a gas, just a color. */
	color: string;
	gas?: true;
	/** What moves the air: it's sucked up to there, and pushed from there on. For the others, a pump that needs no such care. */
	mover?: 'first' | 'last' | RegExp;
	/** The parts that one can take off, by their nodes' names. Hoses, pipes, and ducts when it's left out. */
	off?: RegExp;
}
export const LOOPS: Loop[] = [
	{
		id: 'engine-coolant',
		title: 'Engine coolant',
		color: '#ff6f91',
		off: /hose|coolant-pipe|heater-pipes/
	},
	{ id: 'hybrid-coolant', title: 'Hybrid coolant', color: '#ff8fa8', off: /hose-\d/ },
	{ id: 'engine-oil', title: 'Engine oil', color: '#e8a33a', off: /filter/ },
	{ id: 'brake-lines', title: 'Brake fluid, from the booster to the wheels', color: '#f0e08a' },
	{ id: 'washer-fluid', title: 'Washer fluid', color: '#58a6ff', off: /pump|filler/ },
	{
		id: 'intake-air',
		title: 'Air, from the inlet to the valves',
		color: '#7fd9ee',
		gas: true,
		mover: 'last'
	},
	{
		id: 'exhaust',
		title: 'Exhaust, from the valves to the tailpipe',
		color: '#ff9b5c',
		gas: true,
		mover: 'first'
	},
	{
		id: 'battery-air',
		title: 'Air through the hybrid battery',
		color: '#6fe0b0',
		gas: true,
		mover: /blower/
	}
];
