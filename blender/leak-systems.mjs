/**
 * What leaks.mjs pours into, and where: each system's parts, and the places that its fluid has to reach, in order of use.
 * Places are in the car's millimeters (left, up, front). They're given in the axes that the parts are drawn in, by the helpers below.
 *
 * - `parts`: the names that hold the fluid, with `*` at the end for all that start so. Only these are looked at, so a hose's neighbor never counts as its wall.
 * - `places`: `{ id: { at, in, what } }`. `in` names the part that the place belongs to: when it isn't there any more, the test says so.
 *   In a hose, the place is taken to the hose's middle nearby, so it follows a new way. `at: 'middle'` is the middle of the part.
 * - `links`: which places have to be one room. `pour`: where one fills it. `first`: where the fluid stands for as long as that's closed, `tank` when left out. `partly`: the published volume doesn't fill the room.
 * - `gas`: it doesn't drip.
 * - `ends`: openings that are meant to be open, closed by a ball of radius `r` for the test.
 * - `skins`: parts drawn as one closed skin that are hollow in the car. See-through tanks (`plastic-tank`) count as such by themselves.
 * - `walled`: see-through tanks that have a real inner wall.
 * - `narrow`: ways that are narrower than the cubes: `{ name, in, line, voxel, r }`. `line` runs along the middle and ends in the rooms at both ends. They're looked at with smaller cubes, `r` mm around the line.
 * - `without`: parts of `parts` that are the fluid itself.
 * - `ignore`: materials that let the fluid through, such as a filter's paper.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const layout = JSON.parse(readFileSync(join(import.meta.dirname, '../assemblies/spark-plug-area/layout.json'), 'utf8'));
const bay = (x, y, z) => [x, y + layout.lift, z - layout.axle - (layout.back ?? 0)];
const leaning = (deg, [ox, oy, oz], flip = 1) => {
	const [c, s] = [Math.cos((deg * Math.PI) / 180), Math.sin((deg * Math.PI) / 180)];
	return (x, y, z) => bay(ox + x, oy + (flip > 0 ? s * y + c * z : c * y + s * z), oz + (flip > 0 ? -c * y + s * z : -s * y + c * z));
};
const { x, y, z, lean } = layout.engine;
/** x along the cylinders from number 1, y up along them, z to the front. */
export const engine = leaning(lean, [x, y, z], -1);
/** The inverter's and the air box's own frames: x to the left, y to the rear, z up, both leaning forward. */
const inverter = leaning(18, [337, 680, 400]);
const air = leaning(16, [24, 773.5, 415]);
const DECK = -163.9;
/** A radiator's flat tubes, as assemblies/cooling draws them. */
const tubes = (part, [, my, mz], high, pitch) => { const n = Math.round(high / pitch); return Array.from({ length: n + 1 }, (_, k) => ({ name: 'Its tubes', in: part, voxel: 0.4, r: 9.5, line: [bay(-322, my - high / 2 + (high / n) * k, mz), bay(322, my - high / 2 + (high / n) * k, mz)] })); };

export const SYSTEMS = {
	'engine-coolant': {
		name: 'Engine coolant',
		assemblies: ['cooling', 'engine-core', 'intake'],
		parts: ['coolant-*', 'radiator', 'radiator-hose-*', 'radiator-drain-cock', 'water-*', 'thermostat*', 'cylinder-block', 'cylinder-head', 'head-gasket', 'timing-cover', 'egr-cooler'],
		published: { liters: 6.9, why: 'Toyota\'s European manual, with the exhaust heat recovery system, which this car has. It includes the heater' },
		voxel: 2.5,
		walled: ['coolant-tank'],
		narrow: tubes('radiator', [0, 425, 617], 360, 10),
		joints: { 'thermostat-valve-slide': 9 },
		pour: 'filler',
		places: {
			filler: { at: bay(-583, 818, 156), in: 'coolant-tank', what: 'the filler neck' },
			tank: { at: bay(-600, 730, 240), in: 'coolant-tank' },
			'lower tank hose': { at: bay(-420, 594, 530), in: 'coolant-tank-hose-lower' },
			'radiator, right tank': { at: bay(-330, 440, 617), in: 'radiator' },
			'radiator, lower hose': { at: bay(-284, 326, 484), in: 'radiator-hose-2' },
			'thermostat housing': { at: engine(66, -372, 178), in: 'water-inlet-with-thermostat' },
			'pump chamber': { at: engine(-78, -354, 190), in: 'water-pump-impeller' },
			'water around the cylinders': { at: engine(0, -210, 18 + 50), in: 'cylinder-block' },
			'water room of the head': { at: engine(43.75, DECK + 22, 18), in: 'cylinder-head' },
			'hose at the head': { at: bay(140, 700, 194), in: 'radiator-hose-3' },
			'steel pipe': { at: bay(176, 618, 258), in: 'coolant-pipe' },
			'radiator, upper hose': { at: bay(206, 424, 446), in: 'radiator-hose-1' },
			'radiator, left tank': { at: bay(330, 440, 617), in: 'radiator' },
			'radiator\'s tubes': { at: bay(0, 425, 617), in: 'radiator' },
			'hose to the exhaust gas cooler': { at: bay(-20, 520, 346), in: 'coolant-hose-egr' },
			'exhaust gas cooler': { at: bay(129, 709, -18), in: 'egr-cooler' },
			'upper tank hose': { at: bay(-466, 746, 420), in: 'coolant-tank-hose-upper' },
			'branch of the bleed hoses': { at: bay(-322, 745, 488), in: 'coolant-tee' },
			'long bleed hose': { at: bay(30, 690, 568), in: 'coolant-bleed-hose-long' },
			'radiator\'s bleed hose': { at: bay(100, 686, 594), in: 'coolant-bleed-hose-radiator' }
		},
		links: [
			['filler', 'tank'], ['tank', 'lower tank hose'], ['lower tank hose', 'radiator, right tank'], ['radiator, right tank', 'radiator, lower hose'], ['radiator, lower hose', 'thermostat housing'],
			['thermostat housing', 'pump chamber'], ['pump chamber', 'water around the cylinders'], ['water around the cylinders', 'water room of the head'], ['water room of the head', 'hose at the head'],
			['hose at the head', 'steel pipe'], ['steel pipe', 'radiator, upper hose'], ['radiator, upper hose', 'radiator, left tank'], ['radiator, left tank', 'radiator\'s tubes'], ['radiator\'s tubes', 'radiator, right tank'],
			['thermostat housing', 'hose to the exhaust gas cooler'], ['hose to the exhaust gas cooler', 'exhaust gas cooler'], ['tank', 'upper tank hose'], ['upper tank hose', 'branch of the bleed hoses'],
			['branch of the bleed hoses', 'long bleed hose'], ['long bleed hose', 'steel pipe'], ['branch of the bleed hoses', 'radiator\'s bleed hose'], ['radiator\'s bleed hose', 'radiator, left tank']
		],
		view: { from: [0.9, 1.75, 3.9], at: [-0.1, 0.56, 1.72], fov: 24 }
	},
	'hybrid-coolant': {
		name: 'Hybrid coolant',
		assemblies: ['cooling', 'inverter', 'transaxle'],
		parts: ['inverter-coolant-*', 'inverter-hose-*', 'inverter-pump', 'inverter-pump-impeller', 'inverter-radiator', 'inverter-port-*', 'inverter-cooler', 'inverter-housing', 'inverter-pan', 'transaxle-housing', 'transaxle-case', 'transaxle-rear-cover', 'transaxle-coolant-*'],
		published: { liters: 2.7, why: 'Toyota\'s American manual' },
		voxel: 2.5,
		walled: ['inverter-coolant-tank'],
		narrow: tubes('inverter-radiator', [0, 566, 663], 94, 9.4),
		pour: 'filler',
		places: {
			filler: { at: bay(345, 866, 173), in: 'inverter-coolant-tank', what: 'the filler neck' },
			tank: { at: bay(376, 760, 160), in: 'inverter-coolant-tank' },
			'hose from the tank to the pump': { at: bay(572, 556, 330), in: 'inverter-hose-2' },
			pump: { at: bay(386, 416, 468), in: 'inverter-pump' },
			'hose from the pump to the transaxle': { at: bay(226, 332, 416), in: 'inverter-hose-3' },
			'water room at the generator': { at: bay(165, 280, 342), in: 'transaxle-coolant-cover-generator' },
			'hose from the generator to the motor': { at: bay(246, 272, 421), in: 'inverter-hose-4' },
			'water room at the motor': { at: bay(365, 340, 348), in: 'transaxle-coolant-cover-motor' },
			'hose from the transaxle to the radiator': { at: bay(-60, 194, 590), in: 'inverter-hose-5' },
			'radiator, right tank': { at: bay(-321, 566, 663), in: 'inverter-radiator' },
			'radiator\'s tubes': { at: bay(0, 566, 663), in: 'inverter-radiator' },
			'radiator, left tank': { at: bay(321, 566, 663), in: 'inverter-radiator' },
			'hose from the radiator to the inverter': { at: bay(240, 512, 532), in: 'inverter-hose-1' },
			'inverter, right port': { at: inverter(-190, -86, -24), in: 'inverter-port-right' },
			'water plate of the inverter': { at: inverter(112, -20, -13.5), in: 'inverter-housing' },
			'inverter, left port': { at: inverter(190, 46, -20.6), in: 'inverter-port-left' },
			'hose from the inverter to the tank': { at: bay(490, 704, 298), in: 'inverter-hose-6' }
		},
		links: [
			['filler', 'tank'], ['tank', 'hose from the tank to the pump'], ['hose from the tank to the pump', 'pump'], ['pump', 'hose from the pump to the transaxle'], ['hose from the pump to the transaxle', 'water room at the generator'],
			['water room at the generator', 'hose from the generator to the motor'], ['hose from the generator to the motor', 'water room at the motor'], ['water room at the motor', 'hose from the transaxle to the radiator'], ['hose from the transaxle to the radiator', 'radiator, right tank'], ['radiator, right tank', 'radiator\'s tubes'], ['radiator\'s tubes', 'radiator, left tank'],
			['radiator, left tank', 'hose from the radiator to the inverter'], ['hose from the radiator to the inverter', 'inverter, right port'], ['inverter, right port', 'water plate of the inverter'], ['water plate of the inverter', 'inverter, left port'],
			['inverter, left port', 'hose from the inverter to the tank'], ['hose from the inverter to the tank', 'tank']
		],
		view: { from: [1.5, 1.5, 3.7], at: [0.08, 0.55, 1.78], fov: 24 }
	},
	'engine-oil': {
		name: 'Engine oil',
		color: '#c98a1b',
		assemblies: ['engine-core', 'spark-plug-area', 'oil', 'cooling'],
		parts: ['oil-pan', 'crankcase-lower', 'cylinder-block', 'cylinder-head', 'camshaft-housing', 'head-cover', 'head-gasket', 'timing-cover', 'oil-*', 'crank-front-seal', 'crank-rear-seal', 'crankshaft', 'main-bearing-*', 'spark-plug-*', 'ignition-coil-*', 'piston-*', 'valve-intake-*', 'valve-exhaust-*', 'camshaft-intake', 'camshaft-exhaust', 'camshaft-cap-*', 'water-pump*'],
		published: { liters: 4.2, why: 'Toyota\'s American manual, with the filter. It fills only a part of the room: the rest is air' },
		partly: true,
		first: 'room of the camshafts',
		voxel: 2.5,
		pour: 'filler',
		places: {
			filler: { at: engine(14.2, 26, 70.7), in: 'head-cover', what: 'below the filler cap' },
			'room of the camshafts': { at: engine(43.75, -52, 18), in: 'camshaft-housing' },
			'return way beside the cylinders': { at: engine(43.75, -250, -51), in: 'cylinder-block' },
			crankcase: { at: engine(0, -330, 75), in: 'cylinder-block' },
			'oil pan': { at: engine(100, -562, 10), in: 'oil-pan' },
			'strainer\'s pipe': { at: engine(8, -517, 17), in: 'oil-pump' },
			'oil pump': { at: engine(-50, -464, 60), in: 'oil-pump' },
			'way up to the filter': { at: bay(-354, 300, 102), in: 'oil-filter-bracket' },
			filter: { at: bay(-326 + 0.906 * 45, 262 - 0.423 * 45, 95), in: 'oil-filter' },
			'main oil way in the block': { at: engine(131, -330, -70), in: 'cylinder-block' },
			'first main bearing': { at: engine(-43.75, -358, 10), in: 'main-bearing-1' },
			'oil way in the head': { at: engine(131, -80, 80), in: 'cylinder-head' },
			dipstick: { at: bay(-292, 540, 291), in: 'oil-dipstick-tube' }
		},
		links: [['filler', 'room of the camshafts'], ['room of the camshafts', 'return way beside the cylinders'], ['return way beside the cylinders', 'crankcase'], ['crankcase', 'oil pan'], ['oil pan', 'strainer\'s pipe'], ['strainer\'s pipe', 'oil pump'], ['oil pump', 'way up to the filter'], ['way up to the filter', 'filter'], ['filter', 'main oil way in the block'], ['main oil way in the block', 'first main bearing'], ['main oil way in the block', 'oil way in the head'], ['oil way in the head', 'room of the camshafts'], ['dipstick', 'oil pan']],
		view: { from: [-1.5, 0.95, 3.4], at: [-0.17, 0.53, 1.52], fov: 21 }
	},
	'brake-fluid': {
		name: 'Brake fluid',
		color: '#d9a92e',
		assemblies: ['bay-electrics-and-fluids'],
		parts: ['brake-fluid-*', 'brake-booster'],
		published: null,
		voxel: 1.25,
		pour: 'filler',
		places: {
			filler: { at: bay(384, 911, 70), in: 'brake-fluid-tank', what: 'the filler neck' },
			tank: { at: bay(400, 840, 60), in: 'brake-fluid-tank' },
			'first hose': { at: bay(396, 800, -42), in: 'brake-fluid-hose-1' },
			'second hose': { at: bay(430, 802, -18), in: 'brake-fluid-hose-2' },
			'booster\'s cylinder': { at: bay(356, 742, -30), in: 'brake-booster' },
			'lines to the wheels': { at: null, what: 'being built now by others' }
		},
		links: [['filler', 'tank'], ['tank', 'first hose'], ['tank', 'second hose'], ['first hose', 'booster\'s cylinder'], ['second hose', 'booster\'s cylinder'], ['booster\'s cylinder', 'lines to the wheels']],
		view: { from: [1.5, 1.45, 2.3], at: [0.38, 0.82, 1.35], fov: 20 }
	},
	'washer-fluid': {
		name: 'Washer fluid',
		color: '#3f7fd0',
		assemblies: ['bay-electrics-and-fluids'],
		parts: ['washer-*'],
		without: ['washer-fluid'],
		published: null,
		voxel: 1.5,
		pour: 'filler',
		places: {
			filler: { at: bay(-456, 770, 514), in: 'washer-filler', what: 'below the cap' },
			'filler pipe': { at: bay(-520, 636, 552), in: 'washer-filler' },
			tank: { at: bay(-616, 480, 560), in: 'washer-tank' },
			'foot of the tank': { at: bay(-626, 350, 560), in: 'washer-tank' },
			'front window\'s pump': { at: bay(-592, 366, 505), in: 'washer-pump-front' },
			'rear window\'s pump': { at: bay(-636, 360, 509), in: 'washer-pump-rear' },
			'hoses and nozzles': { at: null, what: 'not built yet' }
		},
		links: [['filler', 'filler pipe'], ['filler pipe', 'tank'], ['tank', 'foot of the tank'], ['foot of the tank', 'front window\'s pump'], ['foot of the tank', 'rear window\'s pump'], ['front window\'s pump', 'hoses and nozzles']],
		view: { from: [-2.0, 1.1, 3.1], at: [-0.58, 0.58, 1.93], fov: 18 }
	},
	'intake-air': {
		name: 'Air, from the inlet to the valves',
		color: '#4fb4e8',
		gas: true,
		assemblies: ['intake', 'engine-core', 'spark-plug-area'],
		parts: ['air-*', 'throttle-*', 'intake-manifold*', 'cylinder-head', 'valve-intake-*', 'crankcase-hose', 'egr-pipe'],
		joints: { 'throttle-plate-turn': 80 },
		ignore: ['paper-filter'],
		published: null,
		voxel: 2.5,
		open: 45,
		pour: 'mouth of the inlet',
		ends: [{ name: 'the inlet\'s mouth', at: bay(-562, 686, 414), r: 41 }],
		places: {
			'mouth of the inlet': { at: bay(-490, 685.5, 442), in: 'air-inlet' },
			'inlet pipe': { at: bay(-270, 691, 511), in: 'air-inlet' },
			'silencer beside the inlet': { at: bay(-330, 785, 420), in: 'air-inlet' },
			'air box below the filter': { at: air(0, -55, -80), in: 'air-box-case' },
			'air box above the filter': { at: air(0, 0, 20), in: 'air-box-lid' },
			'outlet with the flow sensor': { at: air(-70, 45, 30), in: 'air-box-lid' },
			elbow: { at: bay(-168, 806, 384), in: 'air-hose-elbow' },
			'small silencer': { at: bay(-168.5, 735, 432), in: 'air-silencer-small' },
			'lower hose': { at: bay(-168, 660, 440), in: 'air-hose-lower' },
			throttle: { at: bay(-150, 586, 440), in: 'throttle-body' },
			'arm of the manifold': { at: bay(-168, 555, 396), in: 'intake-manifold' },
			'manifold\'s big room': { at: bay(-130, 612, 352), in: 'intake-manifold' },
			...Object.fromEntries([1, 2, 3, 4].flatMap((k) => [[`pipe to cylinder ${k}`, { at: bay(x + 87.5 * (k - 1), 698, 342), in: 'intake-manifold' }], [`intake port ${k}`, { at: engine(87.5 * (k - 1), -115, 112), in: 'cylinder-head' }]]))
		},
		links: [
			['mouth of the inlet', 'inlet pipe'], ['inlet pipe', 'silencer beside the inlet'], ['inlet pipe', 'air box below the filter'], ['air box below the filter', 'air box above the filter'], ['air box above the filter', 'outlet with the flow sensor'], ['outlet with the flow sensor', 'elbow'],
			['elbow', 'small silencer'], ['small silencer', 'lower hose'], ['lower hose', 'throttle'], ['throttle', 'arm of the manifold'], ['arm of the manifold', 'manifold\'s big room'],
			...[1, 2, 3, 4].flatMap((k) => [['manifold\'s big room', `pipe to cylinder ${k}`], [`pipe to cylinder ${k}`, `intake port ${k}`]])
		],
		view: { from: [-1.2, 1.7, 3.6], at: [-0.2, 0.68, 1.75], fov: 22 }
	}
};

/** One cylinder's room and what should open into it, in the engine's own axes, for the test over two turns. */
export const CYLINDERS = {
	assemblies: ['engine-core', 'spark-plug-area'],
	parts: ['cylinder-block', 'cylinder-head', 'head-gasket', 'valve-intake-*', 'valve-exhaust-*', 'piston-*', 'spark-plug-*', 'ignition-coil-*'],
	at: (k) => ({ chamber: [87.5 * (k - 1), DECK + 5, 26], intake: [87.5 * (k - 1), -112, 106], exhaust: [87.5 * (k - 1), -137, -76] }),
	box: (k) => [[87.5 * (k - 1) - 46, DECK - 145, -88], [87.5 * (k - 1) + 46, DECK + 72, 126]],
	voxel: 0.8,
	every: 10,
	engine: { matrix: [[1, 0, 0], [0, Math.cos((lean * Math.PI) / 180), -Math.sin((lean * Math.PI) / 180)], [0, Math.sin((lean * Math.PI) / 180), Math.cos((lean * Math.PI) / 180)]], zero: engine(0, 0, 0) }
};

/** What needs a part list instead of a test: rooms that lead out of the engine. */
export const LATER = ['Exhaust, from the valves to the tailpipe: being built now. Then it gets a system of its own here', 'Transaxle fluid (3.4 l), fuel (45 l), and the air conditioning: no system here yet'];
