/** The layers of the car, and which part is in which. The site and the build (`prepare/`) both read this. */

export const LAYERS = [
	{ id: 'body', icon: 'car' },
	{ id: 'doors', icon: 'door' },
	{ id: 'glass', icon: 'wiper' },
	{ id: 'interior', icon: 'steering-wheel' },
	{ id: 'seats', icon: 'armchair-2' },
	{ id: 'engine', icon: 'engine' },
	{ id: 'hybrid', icon: 'automatic-gearbox' },
	{ id: 'battery', icon: 'battery-3' },
	{ id: 'cooling', icon: 'temperature' },
	{ id: 'brakes', icon: 'wheel' },
	{ id: 'chassis', icon: 'car-suspension' },
	{ id: 'exhaust', icon: 'wind' },
	{ id: 'fuel', icon: 'gas-station' },
	{ id: 'electrics', icon: 'bolt' },
	{ id: 'climate', icon: 'snowflake' }
] as const;

export type LayerId = (typeof LAYERS)[number]['id'];

/** What one looks through when the body is see-through. */
export const SKIN: ReadonlySet<LayerId> = new Set(['body', 'doors', 'glass']);

const BY_ASSEMBLY: Record<string, LayerId> = {
	'quarter-windows': 'glass',
	'front-wipers': 'glass',
	'rear-wiper': 'glass',
	washers: 'glass',
	'cabin-lights': 'electrics',
	'front-seats': 'seats',
	'rear-seats': 'seats',
	'seat-belts': 'seats',
	exhaust: 'exhaust',
	'engine-coolant-system': 'cooling',
	'inverter-cooling': 'cooling'
};
const BY_SYSTEM: Record<string, LayerId> = {
	body: 'body',
	doors: 'doors',
	lights: 'body',
	'labels-and-tools': 'body',
	interior: 'interior',
	engine: 'engine',
	drivetrain: 'hybrid',
	'hybrid-battery': 'battery',
	'brakes-and-wheels': 'brakes',
	'steering-and-suspension': 'chassis',
	fuel: 'fuel',
	electrics: 'electrics',
	climate: 'climate'
};

/** A part's layer, by its place in the parts list. `undefined` for a system that nobody has sorted in yet: the build stops there. */
export const layerOfPart = (system: string, assembly: string): LayerId | undefined =>
	BY_ASSEMBLY[assembly] ?? BY_SYSTEM[system];

/** For a shape that belongs to no part of the list: by its file in `assemblies/`. */
const BY_FILE: Record<string, LayerId> = {
	'battery-12v': 'electrics',
	'battery-cooling': 'battery',
	'bay-electrics-and-fluids': 'electrics',
	'brake-lines': 'brakes',
	'brakes-and-wheels': 'brakes',
	'cabin-trim': 'interior',
	'climate-bay': 'climate',
	'climate-cabin': 'climate',
	'climate-ducts': 'climate',
	computers: 'electrics',
	console: 'interior',
	cooling: 'cooling',
	dashboard: 'interior',
	doors: 'doors',
	'engine-core': 'engine',
	'engine-mounts': 'engine',
	'engine-outside': 'engine',
	exhaust: 'exhaust',
	'floor-cable': 'hybrid',
	'front-seats': 'seats',
	fuel: 'fuel',
	glass: 'glass',
	'hybrid-battery': 'battery',
	intake: 'engine',
	inverter: 'hybrid',
	'load-floor': 'interior',
	'middle-row': 'seats',
	oil: 'engine',
	pedals: 'brakes',
	'rear-row': 'seats',
	'rear-wiper': 'glass',
	sensors: 'electrics',
	'spark-plug-area': 'engine',
	'steering-and-suspension': 'chassis',
	'steering-wheel': 'interior',
	tailgate: 'doors',
	transaxle: 'hybrid',
	'washer-lines': 'glass',
	wiring: 'electrics'
};
export const layerOfFile = (file: string): LayerId => BY_FILE[file] ?? 'body';

/** Loaded in this order, the outside first. What's in none of them comes last. Those in one entry only work together. */
export const ORDER = [
	['body', 'glass'],
	// The wheels hang on the suspension, and the right side is a mirrored copy of the left.
	['steering-and-suspension', 'brakes-and-wheels', 'brake-lines'],
	['lamps', 'door-mirrors', 'outside-fittings', 'license-plates'],
	['doors', 'door-labels', 'tailgate'],
	['body-shell', 'dashboard', 'steering-wheel', 'front-seats'],
	['cabin-trim', 'middle-row', 'rear-row', 'console'],
	['spark-plug-area', 'cooling', 'inverter', 'transaxle', 'engine-core']
];
