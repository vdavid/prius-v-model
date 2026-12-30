/** The loops that one can fill, and what the test calls them. The build makes a pack for each. */
export interface Loop {
	id: string;
	name: string;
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
		name: 'Engine coolant',
		color: '#ff6f91',
		off: /hose|coolant-pipe|heater-pipes/
	},
	{ id: 'hybrid-coolant', name: 'Hybrid coolant', color: '#ff8fa8', off: /hose-\d/ },
	{ id: 'engine-oil', name: 'Engine oil', color: '#e8a33a', off: /filter/ },
	{ id: 'brake-lines', name: 'Brake fluid', color: '#f0e08a' },
	{ id: 'washer-fluid', name: 'Washer fluid', color: '#58a6ff', off: /pump|filler/ },
	{ id: 'intake-air', name: 'Intake air', color: '#7fd9ee', gas: true, mover: 'last' },
	{ id: 'exhaust', name: 'Exhaust', color: '#ff9b5c', gas: true, mover: 'first' },
	{ id: 'battery-air', name: 'Battery air', color: '#6fe0b0', gas: true, mover: /blower/ }
];
