/**
 * What leaks.mjs pours into, and where: each system's parts, and the places that its fluid has to reach, in order of use.
 * Places are in the car's millimeters (left, up, front). They're given in the axes that the parts are drawn in, by the helpers below.
 *
 * - `parts`: the names that hold the fluid, with `*` at the end for all that start so. Only these are looked at, so a hose's neighbor never counts as its wall.
 * - `places`: `{ id: { at, in, what } }`. `in` names the part that the place belongs to: when it isn't there any more, the test says so.
 *   In a hose, the place is taken to the hose's middle nearby, so it follows a new way. `at: 'middle'` is the middle of the part.
 * - `links`: which places have to be one room. `pour`: where one fills it. `first`: where the fluid stands for as long as that's closed, `tank` when left out. `partly`: the published volume doesn't fill the room.
 * - `flow`: where a pump pushes it from, for the films, and to see that every place is reached the right way around. `drains`: places where it only runs back by itself. `gates`: balls that it never passes there, so that it goes around the right way. It passes a `late` one at last.
 * - `gas`: it doesn't drip.
 * - `ends`: openings that are meant to be open, closed by a ball of radius `r` for the test.
 * - `skins`: parts drawn as one closed skin that are hollow in the car. See-through tanks (`plastic-tank`) count as such by themselves.
 * - `walled`: see-through tanks that have a real inner wall.
 * - `full`: how high the fluid stands in its tank, by the drawn fluid's surface. The published volume goes to there.
 * - `narrow`: ways that are narrower than the cubes: `{ name, in, line, voxel, r }`. `line` runs along the middle and ends in the rooms at both ends. They're looked at with smaller cubes, `r` mm around the line. `mouth`: how near its ends the opened row isn't walled in, when the rooms there are shallow. `inRoom`: how far from its ends the line still runs in a wide room.
 * - `without`: parts of `parts` that are the fluid itself.
 * - `mirrored`: parts that the files have on the left only. The test gets a second one on the right, `<name>@right`.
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
/** The transaxle's own axes: up and to the front from the input shaft, and to the car's left from the engine's face. */
const transaxle = (up, front, left) => { const [a, b, c] = engine(328.7, -385, 10); return [a + left, b + up, c + front]; };
/** The inverter's and the air box's own frames: x to the left, y to the rear, z up, both leaning forward. */
const inverter = leaning(18, [337, 680, 400]);
const air = leaning(16, [24, 773.5, 415]);
const DECK = -163.9;
/** A radiator's flat tubes, as assemblies/cooling draws them. */
const tubes = (part, [, my, mz], high, pitch) => { const n = Math.round(high / pitch); return Array.from({ length: n + 1 }, (_, k) => ({ name: 'Its tubes', in: part, voxel: 0.4, r: 9.5, line: [bay(-322, my - high / 2 + (high / n) * k, mz), bay(322, my - high / 2 + (high / n) * k, mz)] })); };

/** Where the hybrid battery stands: the middle of its case, on the floor. */
const BATTERY = JSON.parse(readFileSync(join(import.meta.dirname, '../frame/points.json'), 'utf8')).points.find(({ id }) => id === 'hybrid-battery-floor').at;

/** The brake tubes' and hoses' middles, from the booster outward, as their builds write them down. */
const WAYS = Object.assign({}, ...['brake-lines', 'brakes-and-wheels', 'oil', 'engine-outside'].map((name) => JSON.parse(readFileSync(join(import.meta.dirname, `../assemblies/${name}/ways.json`), 'utf8'))));
// The right corners' hoses are the left ones, mirrored.
for (const [name, way] of Object.entries(WAYS)) if (/hose|tube-arm/.test(name)) WAYS[`${name}@right`] = way.map(([x, y, z]) => [-x, y, z]);
const PORTS = ['front-right', 'rear-1', 'front-left', 'rear-2', 'pump'].map((name) => WAYS[`brake-tube-${name}`][0].slice(1));
const brakeWay = (names) => {
	const line = [];
	for (const name of names) {
		let way = WAYS[name];
		const far = (p) => Math.hypot(...p.map((v, k) => v - line.at(-1)[k]));
		if (line.length && far(way[0]) > far(way.at(-1))) way = way.toReversed();
		line.push(...way);
	}
	const [, y, z] = line[0];
	return [[353, y, z], ...line];
};

/** The fuel's ways, as assemblies/fuel writes them down: from the pump's lid outward. */
const FUEL = JSON.parse(readFileSync(join(import.meta.dirname, '../assemblies/fuel/ways.json'), 'utf8'));
/** Lines that follow each other as one, each turned around when that's shorter. Where one is pushed onto the other, it goes on from the place that's nearest. */
const chain = (...lines) => lines.reduce((line, next) => {
	const far = (p) => Math.hypot(...p.map((v, k) => v - line.at(-1)[k]));
	const way = far(next[0]) > far(next.at(-1)) ? next.toReversed() : next, near = way.map(far);
	return [...line, ...way.slice(near.indexOf(Math.min(...near)) + 1)];
});
const [PX, PZ] = [FUEL.fuel[0][0], FUEL.fuel[0][2]];
const IN_TANK = [[PX + 95, 330, PZ], [PX + 60, 315, PZ], [PX + 40.6, 306, PZ], [PX + 40.6, 245, PZ], [PX + 27, 236, PZ], [PX + 27, 215.3, PZ], [PX, 215.3, PZ], [PX, 262, PZ], [PX, 268, PZ]];

export const SYSTEMS = {
	'engine-coolant': {
		name: 'Engine coolant',
		assemblies: ['cooling', 'engine-core', 'intake', 'climate-bay', 'climate-cabin', 'exhaust', 'engine-outside'],
		parts: ['heater-hose-*', 'heater-pipes', 'heater-joint', 'heater-joint-sensor', 'heater-core', 'heat-recovery-pipe*', 'front-pipe', 'coolant-*', 'radiator', 'radiator-hose-*', 'radiator-drain-cock', 'water-*', 'thermostat*', 'cylinder-block', 'cylinder-head', 'head-gasket', 'timing-cover', 'egr-cooler', 'throttle-water-hose-*', 'throttle-body', 'coolant-temperature-sensor*', 'head-water-plug*'],
		published: { liters: 6.9, why: 'Toyota\'s European manual, with the exhaust heat recovery system, which this car has. It includes the heater' },
		voxel: 2.5,
		walled: ['coolant-tank'],
		flow: { from: 'pump chamber', gates: [{ at: engine(-46, -372, 188), r: 30 }, { at: bay(-262, 372, 497), r: 26, late: true }] },
		full: { in: 'coolant-tank', level: 748 + layout.lift },
		narrow: [...tubes('radiator', [0, 425, 617], 360, 10), ...Array.from({ length: 24 }, (_, k) => ({ name: 'The core\'s tubes', in: 'heater-core', voxel: 0.4, r: 14, mouth: 6, line: [[-98.5 + (197 / 24) * (k + 0.5), 592, 908], [-98.5 + (197 / 24) * (k + 0.5), 726, 908]] }))],
		joints: { 'thermostat-valve-slide': 9 },
		pour: 'filler',
		places: {
			filler: { at: bay(-583, 818, 156), in: 'coolant-tank', what: 'the filler neck' },
			tank: { at: bay(-600, 730, 240), in: 'coolant-tank' },
			'lower tank hose': { at: bay(-420, 594, 530), in: 'coolant-tank-hose-lower' },
			'radiator, right tank': { at: bay(-330, 440, 617), in: 'radiator' },
			'radiator, lower hose': { at: bay(-284, 326, 484), in: 'radiator-hose-2' },
			'thermostat housing': { at: engine(6, -372, 188), in: 'water-inlet-with-thermostat' },
			'pump chamber': { at: engine(-78, -354, 200), in: 'water-pump-impeller' },
			'water around the cylinders': { at: engine(0, -210, 18 + 50), in: 'cylinder-block' },
			'water room of the head': { at: engine(43.75, DECK + 22, 18), in: 'cylinder-head' },
			'hose at the head': { at: bay(140, 700, 194), in: 'radiator-hose-3' },
			'steel pipe': { at: bay(176, 618, 258), in: 'coolant-pipe' },
			'radiator, upper hose': { at: bay(206, 424, 446), in: 'radiator-hose-1' },
			'radiator, left tank': { at: bay(330, 440, 617), in: 'radiator' },
			'radiator\'s tubes': { at: bay(0, 425, 617), in: 'radiator' },
			'hose to the exhaust gas cooler': { at: bay(-20, 520, 346), in: 'coolant-hose-egr' },
			'hose from the head to the throttle': { at: bay(48, 578, 294), in: 'throttle-water-hose-1' },
			'hose from the throttle to the cooler': { at: bay(-8, 608, 352), in: 'throttle-water-hose-2' },
			'exhaust gas cooler': { at: bay(143.9, 745.3, 12.2), in: 'egr-cooler' },
			'upper tank hose': { at: bay(-466, 746, 420), in: 'coolant-tank-hose-upper' },
			'branch of the bleed hoses': { at: bay(-316, 754, 520), in: 'coolant-tee' },
			'long bleed hose': { at: bay(30, 690, 568), in: 'coolant-bleed-hose-long' },
			'radiator\'s bleed hose': { at: bay(100, 686, 594), in: 'coolant-bleed-hose-radiator' },
			'hose from the engine': { at: [80, 690, 1430], in: 'heater-hose-in' },
			'heater core, lower tank': { at: [0, 590, 908], in: 'heater-core' },
			'heater core\'s tubes': { at: [-94.4, 659, 908], in: 'heater-core' },
			'heater core, upper tank': { at: [0, 728, 908], in: 'heater-core' },
			'hose to the steel pipes': { at: [118, 796, 1170], in: 'heater-hose-out' },
			'steel pipe down': { at: [80, 660, 1158], in: 'heater-pipes' },
			'heater\'s hose to the exhaust gas cooler': { at: [116, 772, 1222], in: 'heater-hose-egr-rear' },
			'hose to the heat recovery': { at: [182, 330, 960], in: 'heater-hose-warmer-in' },
			'hose from the heat recovery': { at: [112, 356, 950], in: 'heater-hose-warmer-out' },
			'steel pipe up': { at: [44, 660, 1158], in: 'heater-pipes' },
			'hose to the joint': { at: [48, 804, 1214], in: 'heater-hose-joint' },
			joint: { at: [81, 820, 1294], in: 'heater-joint' },
			'hose from the joint': { at: [122, 828, 1352], in: 'heater-hose-egr-front' },
			'heat recovery in the exhaust': { at: [36, 240, 620], in: 'front-pipe' }
		},
		links: [
			['water room of the head', 'hose from the head to the throttle'], ['hose from the head to the throttle', 'hose from the throttle to the cooler'], ['hose from the throttle to the cooler', 'exhaust gas cooler'],
			['filler', 'tank'], ['tank', 'lower tank hose'], ['lower tank hose', 'radiator, right tank'], ['radiator, right tank', 'radiator, lower hose'], ['radiator, lower hose', 'thermostat housing'],
			['thermostat housing', 'pump chamber'], ['pump chamber', 'water around the cylinders'], ['water around the cylinders', 'water room of the head'], ['water room of the head', 'hose at the head'],
			['hose at the head', 'steel pipe'], ['steel pipe', 'radiator, upper hose'], ['radiator, upper hose', 'radiator, left tank'], ['radiator, left tank', 'radiator\'s tubes'], ['radiator\'s tubes', 'radiator, right tank'],
			['thermostat housing', 'hose to the exhaust gas cooler'], ['hose to the exhaust gas cooler', 'exhaust gas cooler'], ['tank', 'upper tank hose'], ['upper tank hose', 'branch of the bleed hoses'],
			['branch of the bleed hoses', 'long bleed hose'], ['long bleed hose', 'steel pipe'], ['branch of the bleed hoses', 'radiator\'s bleed hose'], ['radiator\'s bleed hose', 'radiator, left tank'],
			['water room of the head', 'hose from the engine'],
			['hose from the engine', 'heater core, lower tank'], ['heater core, lower tank', 'heater core\'s tubes'], ['heater core\'s tubes', 'heater core, upper tank'], ['heater core, upper tank', 'hose to the steel pipes'],
			['hose to the steel pipes', 'steel pipe down'], ['steel pipe down', 'heater\'s hose to the exhaust gas cooler'], ['steel pipe down', 'hose to the heat recovery'], ['hose from the heat recovery', 'steel pipe up'], ['steel pipe up', 'hose to the joint'],
			['hose to the joint', 'joint'], ['joint', 'hose from the joint'],
			['heater\'s hose to the exhaust gas cooler', 'exhaust gas cooler'], ['hose from the joint', 'exhaust gas cooler'], ['hose to the heat recovery', 'heat recovery in the exhaust'], ['heat recovery in the exhaust', 'hose from the heat recovery']
		],
		view: { from: [1.5, 1.9, 3.7], at: [-0.02, 0.5, 1.5], fov: 27 }
	},
	'hybrid-coolant': {
		name: 'Hybrid coolant',
		assemblies: ['cooling', 'inverter', 'transaxle'],
		parts: ['inverter-coolant-*', 'inverter-hose-*', 'inverter-pump', 'inverter-pump-impeller', 'inverter-radiator', 'inverter-port-*', 'inverter-cooler', 'inverter-housing', 'inverter-pan', 'transaxle-housing', 'transaxle-case', 'transaxle-rear-cover', 'transaxle-coolant-*'],
		published: { liters: 2.7, why: 'Toyota\'s American manual' },
		voxel: 2.5,
		walled: ['inverter-coolant-tank'],
		flow: { from: 'pump', gates: [{ at: bay(386, 446, 468), r: 10 }] },
		full: { in: 'inverter-coolant-tank', level: 800 + layout.lift },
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
			'water room at the motor': { at: bay(340, 440, 346), in: 'transaxle-coolant-cover-motor' },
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
		parts: ['oil-pan', 'crankcase-lower', 'cylinder-block', 'cylinder-head', 'camshaft-housing', 'head-cover', 'head-gasket', 'timing-cover', 'timing-cover-*', 'oil-*', 'crank-front-seal', 'crank-rear-seal', 'crankshaft', 'crank-pulley', 'crank-pulley-bolt', 'main-bearing-*', 'spark-plug-*', 'ignition-coil-*', 'piston-*', 'valve-intake-*', 'valve-exhaust-*', 'camshaft-intake', 'camshaft-exhaust', 'camshaft-cap-*', 'water-pump*'],
		published: { liters: 4.2, why: 'Toyota\'s American manual, with the filter. It fills only a part of the room: the rest is air' },
		partly: true,
		ignore: ['paper-filter'],
		narrow: [{ name: 'The dipstick\'s tube, without the stick', in: ['oil-dipstick-tube', 'crankcase-lower'], voxel: 0.5, r: 8, inRoom: 40, line: WAYS['oil-dipstick-tube'] }],
		first: 'room of the camshafts',
		flow: { drains: ['room of the camshafts', 'return way beside the cylinders', 'crankcase', 'oil pan', 'dipstick'], from: 'strainer\'s pipe', gates: [{ at: engine(24, -580, 27), r: 34 }, ...[0, 1, 2, 3, 4].map((k) => ({ at: engine(87.5 * (k - 0.5), -354, 6), r: 11 })), { at: engine(-33, -101, -43), r: 9 }] },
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
			'way up to the filter': { at: bay(-385, 290, 88), in: 'oil-filter-bracket' },
			filter: { at: bay(-326 + 0.906 * 45, 262 - 0.423 * 45, 95), in: 'oil-filter' },
			'main oil way in the block': { at: engine(131, -320, -102), in: 'cylinder-block' },
			'first main bearing': { at: engine(-43.75, -345, 1), in: 'cylinder-block' },
			'oil way in the head': { at: engine(-33, -130, -43), in: 'cylinder-head' },
			dipstick: { at: WAYS['oil-dipstick-tube'][6], in: 'oil-dipstick-tube' }
		},
		links: [['filler', 'room of the camshafts'], ['room of the camshafts', 'return way beside the cylinders'], ['return way beside the cylinders', 'crankcase'], ['crankcase', 'oil pan'], ['oil pan', 'strainer\'s pipe'], ['strainer\'s pipe', 'oil pump'], ['oil pump', 'way up to the filter'], ['way up to the filter', 'filter'], ['filter', 'main oil way in the block'], ['main oil way in the block', 'first main bearing'], ['main oil way in the block', 'oil way in the head'], ['oil way in the head', 'room of the camshafts'], ['dipstick', 'oil pan']],
		view: { from: [-1.5, 0.95, 3.4], at: [-0.17, 0.53, 1.52], fov: 21 }
	},
	'transaxle-fluid': {
		name: 'Transaxle fluid',
		color: '#b5533c',
		assemblies: ['transaxle', 'inverter'],
		parts: ['transaxle-housing', 'transaxle-case', 'transaxle-rear-cover', 'transaxle-generator-cover*', 'transaxle-coolant-cover-*', 'transaxle-drain-*', 'transaxle-filler-*', 'transaxle-top-*', 'transaxle-breather', 'transaxle-strainer*', 'transaxle-magnet', 'transaxle-oil-separator', 'transaxle-case-bolts', 'transaxle-cover-bolts', 'input-shaft-seal', 'differential*', 'side-gear-*', 'counter-*', 'power-split-*', 'motor-*', 'generator-*', 'ring-gear', 'reduction-carrier', 'bearing-*', 'oil-pump-*', 'parking-*', 'sun-thrust-race', 'motor-cable', 'motor-cable-cap'],
		standing: 'Stands at the bottom of the case',
		flow: { from: 'sump with the strainer' },
		published: { liters: 3.4, why: 'Toyota\'s American manual for the Prius v. It fills only the lower part of the room: the rest is air' },
		partly: true,
		voxel: 2.5,
		pour: 'filler plug',
		places: {
			'filler plug': { at: transaxle(-77.4 - 2, -182.3 - 57, 58), in: 'transaxle-housing', what: 'behind the filler plug' },
			'room of the final gear': { at: transaxle(-77.4, -182.3 - 95, 143.5), in: 'transaxle-housing' },
			'above the drain plug': { at: transaxle(-77.4 - 108, -182, 143.5), in: 'transaxle-housing' },
			'room of the counter gears': { at: transaxle(55.9 + 84, -155.2, 205), in: 'transaxle-case' },
			'catch tank on top': { at: transaxle(150, 0, 170), in: 'transaxle-case' },
			'below the ring gear': { at: transaxle(-84, 0, 200), in: 'transaxle-case' },
			'generator\'s room': { at: transaxle(-118, 0, 115), in: 'transaxle-housing' },
			'drive motor\'s room': { at: transaxle(-60, 0, 268), in: 'transaxle-case' },
			'room of the parking lock\'s lever': { at: transaxle(-104, 110, 226), in: 'transaxle-case' },
			'room of the motor cable\'s ends': { at: transaxle(64, -150, 288), in: 'transaxle-case' },
			'sump with the strainer': { at: transaxle(-160, -34, 162), in: 'transaxle-housing' }
		},
		links: [['filler plug', 'room of the final gear'], ['room of the final gear', 'above the drain plug'], ['room of the final gear', 'room of the counter gears'], ['room of the counter gears', 'catch tank on top'], ['room of the counter gears', 'below the ring gear'], ['below the ring gear', 'generator\'s room'], ['below the ring gear', 'drive motor\'s room'], ['below the ring gear', 'room of the parking lock\'s lever'], ['drive motor\'s room', 'room of the motor cable\'s ends'], ['above the drain plug', 'sump with the strainer']],
		ends: [{ name: 'the left drive shaft', at: transaxle(-77.4, -182.3, 197), r: 27 }, { name: 'the right drive shaft', at: transaxle(-77.4, -182.3, 30), r: 24 }, { name: 'the input shaft\'s bore', at: transaxle(0, 0, 12), r: 8 }],
		view: { from: [1.7, 0.95, 2.9], at: [0.25, 0.4, 1.48], fov: 18 }
	},
	fuel: {
		name: 'Fuel, from the filler to the injectors',
		color: '#d8a93a',
		assemblies: ['fuel', 'engine-outside'],
		parts: ['fuel-*'],
		ignore: ['paper-filter', 'foam'],
		standing: 'Stands in the tank',
		// Shown from the tank's lid on: the filter holds more than all lines together, and would take most of the film.
		flow: { from: 'tube on the tank', gates: [{ at: FUEL.fuel[4], r: 7 }], drains: ['filter', 'filler', 'filler\'s hose', 'tank', 'tank, far left', 'tank, far right', 'breather'] },
		published: { liters: 45, why: 'Toyota, for the Prius Plus. The tank keeps some air above it' },
		partly: true,
		voxel: 4,
		pour: 'filler',
		ends: [{ name: 'the vapor line', at: FUEL['vapor-line'].at(-1), r: 7 }],
		narrow: [
			{ name: 'Through the pump into the filter', in: ['fuel-pump', 'fuel-pump-*', 'fuel-filter', 'fuel-suction-support'], voxel: 0.5, r: 9, inRoom: 130, line: IN_TANK },
			{ name: 'From the filter to the rail', in: ['fuel-*'], voxel: 0.4, r: 15, inRoom: 110, line: [[PX + 14, 300, PZ], ...chain(FUEL.fuel, FUEL['fuel-line'], WAYS['fuel-hose'], WAYS['fuel-rail-pipe'])] },
			...[1, 2, 3, 4].map((k) => ({ name: `Into injector ${k}`, in: ['fuel-rail', 'fuel-injector-*'], voxel: 0.4, r: 9, inRoom: 14, line: WAYS[`injector-${k}`] }))
		],
		places: {
			filler: { at: [700, 806, -1638], in: 'fuel-filler-pipe', what: 'the filler\'s neck' },
			'filler\'s hose': { at: [348, 325, -1055], in: 'fuel-filler-hose' },
			tank: { at: [0, 300, -690], in: 'fuel-tank' },
			'tank, far left': { at: [430, 290, -700], in: 'fuel-tank' },
			'tank, far right': { at: [-430, 290, -760], in: 'fuel-tank' },
			breather: { at: [150, 382, -1052], in: 'fuel-tank-breather' },
			filter: { at: [PX + 14, 300, PZ], in: 'fuel-filter' },
			'tube on the tank': { at: FUEL.fuel[8], in: 'fuel-tank-tube' },
			'line below the floor': { at: [326, 233, 0], in: 'fuel-main-line' },
			'hose at the engine': { at: WAYS['fuel-hose'][12], in: 'fuel-hose' },
			rail: { at: WAYS['fuel-rail-pipe'][0], in: 'fuel-rail' }
		},
		links: [['filler', 'filler\'s hose'], ['filler\'s hose', 'tank'], ['tank', 'tank, far left'], ['tank', 'tank, far right'], ['tank', 'breather'], ['breather', 'filler'], ['tank', 'filter'], ['filter', 'tube on the tank'], ['tube on the tank', 'line below the floor'], ['line below the floor', 'hose at the engine'], ['hose at the engine', 'rail']],
		view: { from: [2.6, 2.4, -3.4], at: [0.12, 0.45, -0.25], fov: 25, aside: [140, 40] }
	},
	'fuel-vapor': {
		name: 'Fuel vapor, from the tank to the engine',
		color: '#a9c7d8',
		gas: true,
		assemblies: ['fuel', 'engine-outside'],
		parts: ['fuel-*', 'vapor-hose-*', 'vapor-pipe', 'vapor-valve'],
		ignore: ['paper-filter', 'foam'],
		published: null,
		voxel: 4,
		pour: 'tank',
		// The engine sucks the canister empty. What comes in from the tank and from outside isn't shown moving.
		flow: { from: 'canister, below the lid', gates: [{ at: [PX - 48.3, 306, PZ + 8.5], r: 6.5 }, { at: FUEL.thin[4], r: 7 }], drains: ['tank', 'filler\'s neck'] },
		ends: [{ name: 'the manifold\'s nozzle', at: WAYS['vapor-hose-manifold'].at(-1), r: 7 }],
		narrow: [
			{ name: 'From the canister to the manifold', in: ['fuel-*', 'vapor-*'], voxel: 0.4, r: 12, inRoom: 20, line: chain(FUEL.vapor, FUEL['vapor-line'], WAYS['vapor-hose-rear'], WAYS['vapor-pipe'], WAYS['vapor-hose-front'], WAYS['vapor-valve'], WAYS['vapor-hose-manifold'].slice(0, -2)) },
			{ name: 'Fresh air, from the filler to the canister', in: ['fuel-*'], voxel: 0.4, r: 12, inRoom: 45, line: [...chain(FUEL.air, FUEL.thin), [762.6, 885.5, -1603], [764, 879, -1605], [757, 870, -1611], [742, 863, -1620]] }
		],
		places: {
			tank: { at: [0, 300, -690], in: 'fuel-tank' },
			'canister, from below': { at: [PX - 49, 335, PZ - 5], in: 'fuel-canister' },
			'canister, below the lid': { at: [PX + 32, 364, PZ], in: 'fuel-canister' },
			'filler\'s neck': { at: [740, 860, -1620], in: 'fuel-filler-pipe' },
			'line below the floor': { at: [337, 233, 0], in: 'fuel-vapor-line' },
			'valve at the engine': { at: WAYS['vapor-valve'][6], in: 'vapor-valve' },
			'hose to the manifold': { at: WAYS['vapor-hose-manifold'][5], in: 'vapor-hose-manifold' }
		},
		links: [['tank', 'canister, from below'], ['canister, from below', 'canister, below the lid'], ['canister, below the lid', 'filler\'s neck'], ['canister, below the lid', 'line below the floor'], ['line below the floor', 'valve at the engine'], ['valve at the engine', 'hose to the manifold']],
		view: { from: [2.6, 2.4, -3.4], at: [0.12, 0.45, -0.25], fov: 25, aside: [140, 40] }
	},
	'brake-fluid': {
		name: 'Brake fluid',
		color: '#d9a92e',
		assemblies: ['bay-electrics-and-fluids', 'brake-lines'],
		parts: ['brake-fluid-*', 'brake-booster', 'brake-pump', 'brake-pump-hose'],
		published: null,
		voxel: 1.25,
		walled: ['brake-fluid-tank'],
		pour: 'filler',
		places: {
			filler: { at: bay(384, 911, 70), in: 'brake-fluid-tank', what: 'the filler neck' },
			tank: { at: bay(400, 840, 60), in: 'brake-fluid-tank' },
			'first hose': { at: bay(396, 800, -42), in: 'brake-fluid-hose-1' },
			'second hose': { at: bay(430, 802, -18), in: 'brake-fluid-hose-2' },
			'booster\'s cylinder': { at: bay(356, 742, -30), in: 'brake-booster' },
			'hose to the pump': { at: bay(456, 640, 60), in: 'brake-pump-hose' },
			'front block of the booster': { at: bay(356, 742, 31), in: 'brake-booster' }
		},
		links: [['filler', 'tank'], ['tank', 'first hose'], ['tank', 'second hose'], ['first hose', 'booster\'s cylinder'], ['second hose', 'booster\'s cylinder'], ['tank', 'hose to the pump'], ['booster\'s cylinder', 'front block of the booster']],
		ends: PORTS.map(([y, z]) => ({ name: 'a brake tube\'s end', at: [314, y, z], r: 5 })),
		view: { from: [1.5, 1.45, 2.3], at: [0.38, 0.82, 1.35], fov: 20 }
	},
	'brake-lines': {
		name: 'Brake fluid, from the booster to the wheels',
		color: '#d9a92e',
		assemblies: ['bay-electrics-and-fluids', 'brake-lines', 'brakes-and-wheels'],
		parts: ['brake-booster', 'brake-pump', 'brake-tube-front-*', 'brake-tube-rear-*', 'brake-tube-floor-*', 'brake-tube-arm', 'brake-tube-pump', 'brake-line-way', 'front-brake-union', 'front-brake-hose*', 'rear-brake-hose*', 'front-caliper', 'front-caliper-piston', 'rear-caliper', 'rear-caliper-piston', 'front-hose-bolt', 'rear-hose-bolt', 'front-bleeder*', 'rear-bleeder*'],
		mirrored: ['front-brake-union', 'front-brake-hose*', 'rear-brake-hose*', 'brake-tube-arm', 'front-caliper', 'front-caliper-piston', 'rear-caliper', 'rear-caliper-piston', 'front-hose-bolt', 'rear-hose-bolt', 'front-bleeder*', 'rear-bleeder*'],
		published: null,
		voxel: 4,
		pour: 'front block of the booster',
		first: 'front block of the booster',
		flow: { from: 'front block of the booster' },
		narrow: Object.entries({
			'front-left': ['brake-tube-front-left', 'front-brake-hose-upper', 'front-brake-hose-rubber'], 'front-right': ['brake-tube-front-right', 'front-brake-hose-upper@right', 'front-brake-hose-rubber@right'], 'rear-left': ['brake-tube-rear-2', 'brake-tube-floor-left', 'rear-brake-hose-inner', 'brake-tube-arm', 'rear-brake-hose-rubber'], 'rear-right': ['brake-tube-rear-1', 'brake-tube-floor-right', 'rear-brake-hose-inner@right', 'brake-tube-arm@right', 'rear-brake-hose-rubber@right'], pump: ['brake-tube-pump']
		}).map(([name, ways]) => ({ name: `Way to the ${name}${name === 'pump' ? '' : ' wheel'}`, in: ['brake-*', 'front-*', 'rear-*'], voxel: 0.4, r: 7, inRoom: 30, line: brakeWay(ways) })),
		places: {
			'front block of the booster': { at: bay(356, 742, 31), in: 'brake-booster' },
			...Object.fromEntries([['front left', 'brake-tube-front-left'], ['front right', 'brake-tube-front-right'], ['rear left', 'brake-tube-floor-left'], ['rear right', 'brake-tube-floor-right'], ['pump', 'brake-tube-pump']].map(([name, part]) => [`tube to the ${name}`, { at: WAYS[part][20], in: part }])),
			'front left caliper': { at: WAYS['front-brake-hose-rubber'][0], in: 'front-caliper' },
			'front right caliper': { at: WAYS['front-brake-hose-rubber@right'][0], in: 'front-caliper@right' },
			'rear left caliper': { at: WAYS['rear-brake-hose-rubber'][0], in: 'rear-caliper' },
			'rear right caliper': { at: WAYS['rear-brake-hose-rubber@right'][0], in: 'rear-caliper@right' }
		},
		links: [...['front left', 'front right', 'rear left', 'rear right', 'pump'].map((name) => ['front block of the booster', `tube to the ${name}`]), ['tube to the front left', 'front left caliper'], ['tube to the rear left', 'rear left caliper'], ['tube to the front right', 'front right caliper'], ['tube to the rear right', 'rear right caliper']],
		view: { from: [2.9, 2.5, 2.9], at: [0.05, 0.45, 0.1], fov: 33, aside: [120, 60] }
	},
	'washer-fluid': {
		name: 'Washer fluid',
		color: '#3f7fd0',
		assemblies: ['bay-electrics-and-fluids'],
		parts: ['washer-*'],
		without: ['washer-fluid'],
		published: null,
		voxel: 1.25,
		walled: ['washer-tank'],
		pour: 'filler',
		// The hoses are too long and too thin for this grid: assemblies/washer-lines tests them along their middle.
		ends: [{ name: 'the front pump\'s pipe', at: [-589.6, 366, 1873], r: 5 }, { name: 'the rear pump\'s pipe', at: [-633.6, 361, 1878], r: 5 }],
		places: {
			filler: { at: bay(-456, 770, 514), in: 'washer-filler', what: 'below the cap' },
			'filler pipe': { at: bay(-520, 636, 552), in: 'washer-filler' },
			tank: { at: bay(-616, 480, 560), in: 'washer-tank' },
			'foot of the tank': { at: bay(-626, 350, 560), in: 'washer-tank' },
			'front window\'s pump': { at: bay(-592, 366, 505), in: 'washer-pump-front' },
			'rear window\'s pump': { at: bay(-636, 360, 509), in: 'washer-pump-rear' }
		},
		links: [['filler', 'filler pipe'], ['filler pipe', 'tank'], ['tank', 'foot of the tank'], ['foot of the tank', 'front window\'s pump'], ['foot of the tank', 'rear window\'s pump']],
		view: { from: [-2.0, 1.1, 3.1], at: [-0.58, 0.58, 1.93], fov: 18 }
	},
	'intake-air': {
		name: 'Air, from the inlet to the valves',
		color: '#4fb4e8',
		gas: true,
		assemblies: ['intake', 'engine-core', 'spark-plug-area', 'engine-outside'],
		parts: ['air-*', 'throttle-body', 'throttle-plate', 'intake-manifold*', 'manifold-pressure-sensor', 'cylinder-head', 'valve-intake-*', 'crankcase-hose', 'egr-pipe', 'fuel-injector-*', 'egr-pipe-gasket', 'egr-inlet-gasket'],
		joints: { 'throttle-plate-turn': 80 },
		ignore: ['paper-filter'],
		published: null,
		voxel: 2.5,
		open: 45,
		flow: { from: 'mouth of the inlet' },
		pour: 'mouth of the inlet',
		ends: [{ name: 'the inlet\'s mouth', at: bay(-562, 686, 414), r: 41 }, { name: 'the hose to the crankcase', at: bay(-182, 813, 226), r: 12 }, { name: 'the crankcase valve\'s hose', at: bay(-58, 541, 311), r: 6 }, { name: 'the vapor\'s hose', at: bay(-103, 475, 364), r: 5 }, { name: 'the exhaust gas valve', at: bay(154, 647, 189), r: 11 }],
		places: {
			'mouth of the inlet': { at: bay(-490, 685.5, 442), in: 'air-inlet' },
			'inlet pipe': { at: bay(-270, 691, 511), in: 'air-inlet' },
			'silencer beside the inlet': { at: bay(-330, 785, 420), in: 'air-inlet' },
			'air box below the filter': { at: air(0, -55, -80), in: 'air-box-case' },
			'air box above the filter': { at: air(0, 0, 20), in: 'air-box-lid' },
			'outlet with the flow sensor': { at: air(-70, 45, 30), in: 'air-box-lid' },
			elbow: { at: bay(-168, 806, 384), in: 'air-hose-elbow' },
			'small silencer': { at: bay(-168.5, 735, 432), in: 'air-silencer-small' },
			'lower hose': { at: bay(-164, 660, 424), in: 'air-hose-lower' },
			throttle: { at: bay(-150, 525, 380), in: 'throttle-body' },
			'arm of the manifold': { at: bay(-168, 545, 303), in: 'intake-manifold' },
			'manifold\'s big room': { at: bay(-130, 607, 311), in: 'intake-manifold' },
			...Object.fromEntries([1, 2, 3, 4].flatMap((k) => [[`pipe to cylinder ${k}`, { at: bay(x + 87.5 * (k - 1), 690, 336), in: 'intake-manifold' }], [`intake port ${k}`, { at: engine(87.5 * (k - 1), -115, 112), in: 'cylinder-head' }]]))
		},
		links: [
			['mouth of the inlet', 'inlet pipe'], ['inlet pipe', 'silencer beside the inlet'], ['inlet pipe', 'air box below the filter'], ['air box below the filter', 'air box above the filter'], ['air box above the filter', 'outlet with the flow sensor'], ['outlet with the flow sensor', 'elbow'],
			['elbow', 'small silencer'], ['small silencer', 'lower hose'], ['lower hose', 'throttle'], ['throttle', 'arm of the manifold'], ['arm of the manifold', 'manifold\'s big room'],
			...[1, 2, 3, 4].flatMap((k) => [['manifold\'s big room', `pipe to cylinder ${k}`], [`pipe to cylinder ${k}`, `intake port ${k}`]])
		],
		view: { from: [-1.2, 1.7, 3.6], at: [-0.2, 0.68, 1.75], fov: 22 }
	},
	exhaust: {
		name: 'Exhaust, from the valves to the tailpipe',
		color: '#d8b25a',
		gas: true,
		assemblies: ['engine-core', 'exhaust', 'intake'],
		parts: ['cylinder-head', 'valve-exhaust-*', 'exhaust-manifold', 'exhaust-manifold-gasket', 'exhaust-manifold-stud', 'front-pipe', 'front-pipe-gasket', 'tail-pipe', 'tail-pipe-gasket', 'heat-recovery-pipe*', 'egr-cooler', 'egr-valve', 'egr-valve-plunger', 'egr-pipe', 'egr-valve-gasket', 'egr-pipe-gasket', 'egr-cooler-gasket'],
		// With the exhaust gas valve shut, so this also tests that it shuts. `exhaust-gas-back` has it open.
		ignore: ['steel-zinc-plated'],
		published: null,
		voxel: 3,
		open: 45,
		flow: { from: ['exhaust port 1', 'exhaust port 2', 'exhaust port 3', 'exhaust port 4'] },
		pour: 'where the four pipes meet',
		first: 'where the four pipes meet',
		ends: [{ name: 'the tailpipe\'s end', at: [-459, 338, -2146], r: 28 }],
		places: {
			...Object.fromEntries([1, 2, 3, 4].map((k) => [`exhaust port ${k}`, { at: engine(87.5 * (k - 1), -137, -76), in: 'cylinder-head' }])),
			'where the four pipes meet': { at: [22, 508, 1316], in: 'exhaust-manifold' },
			'first can': { at: [9, 385, 1164], in: 'front-pipe' },
			'second can': { at: [-49, 246, 890], in: 'front-pipe' },
			'heat recovery': { at: [-40, 243, 620], in: 'front-pipe' },
			'middle silencer': { at: [-22, 246, 400], in: 'front-pipe' },
			'middle pipe': { at: [-30, 222, -205], in: 'front-pipe' },
			'pipe over the axle': { at: [-226, 376, -1122], in: 'tail-pipe' },
			'rear silencer': { at: [-445, 345, -1700], in: 'tail-pipe' },
			'tailpipe\'s end': { at: [-460, 343, -2060], in: 'tail-pipe' },
			'exhaust gas cooler': { at: bay(124.8, 681, -111), in: 'egr-cooler' }
		},
		links: [
			...[1, 2, 3, 4].map((k) => [`exhaust port ${k}`, 'where the four pipes meet']), ['where the four pipes meet', 'first can'], ['first can', 'second can'], ['second can', 'heat recovery'], ['heat recovery', 'middle silencer'], ['middle silencer', 'middle pipe'],
			['middle pipe', 'pipe over the axle'], ['pipe over the axle', 'rear silencer'], ['rear silencer', 'tailpipe\'s end'], ['where the four pipes meet', 'exhaust gas cooler']
		],
		view: { from: [3.6, 2.0, 1.3], at: [-0.15, 0.4, -0.35], fov: 32, aside: [60, 40] }
	},
	'exhaust-gas-back': {
		name: 'Exhaust gas, back to the cylinders',
		color: '#e07a3c',
		gas: true,
		assemblies: ['engine-core', 'exhaust', 'intake', 'engine-outside'],
		parts: ['cylinder-head', 'valve-*', 'exhaust-manifold', 'exhaust-manifold-gasket', 'exhaust-manifold-stud', 'egr-*', 'intake-manifold*', 'manifold-pressure-sensor', 'fuel-injector-*'],
		// Open, as while driving. The cooler's fins are thinner than the cubes, and leave ways between them.
		joints: { 'egr-valve-rotor-turn': 360 },
		ignore: ['steel-zinc-plated'],
		published: null,
		voxel: 2,
		open: 45,
		flow: { from: 'where the four pipes meet' },
		pour: 'where the four pipes meet',
		ends: [{ name: 'the front pipe', at: [18, 464, 1262], r: 36 }, { name: 'the throttle', at: bay(-168, 495, 370), r: 34 }, { name: 'the crankcase valve\'s hose', at: bay(-58, 541, 311), r: 6 }, { name: 'the vapor\'s hose', at: bay(-103, 475, 364), r: 5 }],
		places: {
			'where the four pipes meet': { at: [22, 508, 1316], in: 'exhaust-manifold' },
			'cooler, hot end': { at: bay(124.8, 681, -111), in: 'egr-cooler' },
			'cooler, cold end': { at: bay(133, 736, 74), in: 'egr-cooler' },
			'in front of the valve\'s disc': { at: bay(133, 741, 101), in: 'egr-valve' },
			'behind the disc': { at: bay(132, 738, 137), in: 'egr-valve' },
			'pipe to the intake': { at: bay(145, 656, 244), in: 'egr-pipe' },
			'manifold, where the ways part': { at: bay(-110, 661, 301), in: 'intake-manifold' },
			...Object.fromEntries([1, 2, 3, 4].map((k) => [`pipe to cylinder ${k}`, { at: bay(-240.5 + 87.5 * (k - 1), 700, 330), in: 'intake-manifold' }]))
		},
		links: [
			['where the four pipes meet', 'cooler, hot end'], ['cooler, hot end', 'cooler, cold end'], ['cooler, cold end', 'in front of the valve\'s disc'], ['in front of the valve\'s disc', 'behind the disc'], ['behind the disc', 'pipe to the intake'], ['pipe to the intake', 'manifold, where the ways part'],
			...[1, 2, 3, 4].map((k) => ['manifold, where the ways part', `pipe to cylinder ${k}`])
		],
		view: { from: [1.7, 1.5, 2.9], at: [0.0, 0.72, 1.45], fov: 22 }
	},
	refrigerant: {
		name: 'Refrigerant',
		color: '#7fd4c1',
		gas: true,
		assemblies: ['climate-bay', 'climate-cabin'],
		parts: ['compressor', 'discharge-hose', 'condenser', 'condenser-dryer', 'liquid-pipe', 'pressure-sensor', 'service-cap-*', 'expansion-valve', 'evaporator', 'suction-pipe', 'suction-hose'],
		published: null,
		voxel: 1.6,
		narrow: [
			...Array.from({ length: 30 }, (_, k) => ({ name: 'The evaporator\'s tubes', in: 'evaporator', voxel: 0.4, r: 19, mouth: 6, line: [[-125 + (250 / 30) * (k + 0.5), 526, 1034], [-125 + (250 / 30) * (k + 0.5), 743, 1034]] })),
			...Array.from({ length: 36 }, (_, k) => ({ name: 'The condenser\'s tubes', in: 'condenser', voxel: 0.4, r: 9.5, line: [[-344, 240 + (292 / 36) * (k + 0.5), 2056], [344, 240 + (292 / 36) * (k + 0.5), 2056]] }))
		],
		pour: 'compressor',
		places: {
			compressor: { at: [-261, 316, 1782], in: 'compressor' },
			'hose to the condenser': { at: [-458, 306, 1998], in: 'discharge-hose' },
			'condenser, right end': { at: [-346.5, 400, 2056], in: 'condenser' },
			'condenser, left end': { at: [346.5, 400, 2056], in: 'condenser' },
			receiver: { at: [388, 560, 2060], in: 'condenser' },
			'condenser, right end below': { at: [-346.5, 250, 2056], in: 'condenser' },
			'thin pipe in front': { at: [-508, 632, 1730], in: 'liquid-pipe' },
			'block with the sensor': { at: [-488, 811, 1478], in: 'liquid-pipe' },
			'thin pipe behind': { at: [-280, 772, 1144], in: 'liquid-pipe' },
			'expansion valve, way in': { at: [-126, 780, 1129], in: 'expansion-valve' },
			'evaporator, upper tank': { at: [0, 745, 1034], in: 'evaporator' },
			'evaporator, lower tank': { at: [0, 524, 1034], in: 'evaporator' },
			'expansion valve, way out': { at: [-126, 804, 1129], in: 'expansion-valve' },
			'cold pipe': { at: [-280, 798, 1166], in: 'suction-pipe' },
			'hose to the compressor': { at: [-476, 480, 1818], in: 'suction-hose' }
		},
		links: [
			['compressor', 'hose to the condenser'], ['hose to the condenser', 'condenser, right end'], ['condenser, right end', 'condenser, left end'], ['condenser, left end', 'receiver'], ['condenser, left end', 'condenser, right end below'],
			['condenser, right end below', 'thin pipe in front'], ['thin pipe in front', 'block with the sensor'], ['block with the sensor', 'thin pipe behind'], ['thin pipe behind', 'expansion valve, way in'], ['expansion valve, way in', 'evaporator, upper tank'],
			['evaporator, upper tank', 'evaporator, lower tank'], ['evaporator, upper tank', 'expansion valve, way out'], ['expansion valve, way out', 'cold pipe'], ['cold pipe', 'hose to the compressor'], ['hose to the compressor', 'compressor']
		],
		view: { from: [-1.9, 1.5, 3.4], at: [-0.1, 0.55, 1.6], fov: 26 }
	},
	'battery-air': {
		name: 'Air through the hybrid battery',
		color: '#8fd3c0',
		gas: true,
		assemblies: ['battery-cooling', 'hybrid-battery'],
		parts: ['battery-intake-duct-*', 'battery-blower', 'battery-blower-bracket', 'battery-blower-motor', 'duct-left', 'duct-right', 'air-channel-*', 'cell-*', 'spacers-*', 'frame-lower', 'frame-upper'],
		published: null,
		voxel: 2.5,
		open: 45,
		flow: { from: 'under the grille' },
		pour: 'under the grille',
		ends: [
			...[-56, -28, 0, 28, 56].map((x) => ({ name: 'the grille under the right front seat', at: [-465 + x, 362, -55], r: 31 })),
			{ name: 'the slots at the exhaust duct\'s foot', at: [72.5, 376.5, BATTERY[2] - 473], r: 27 }
		],
		places: {
			'under the grille': { at: [-465, 366, -100], in: 'battery-intake-duct-1' },
			'middle of the fan': { at: [-430, 318, -110], in: 'battery-blower' },
			'fan\'s outlet': { at: [-385, 300, -168], in: 'battery-blower' },
			'duct below the seat\'s rail': { at: [-170, 316, -147], in: 'battery-intake-duct-2' },
			'duct behind the battery, right': { at: [-70, 495, BATTERY[2] - 445], in: 'duct-right' },
			'channel, upper right': { at: [-70, BATTERY[1] + 220, BATTERY[2]], in: 'air-channel-right' },
			'channel, lower right': { at: [-70, BATTERY[1] + 72, BATTERY[2]], in: 'air-channel-right' },
			'channel, upper left': { at: [70, BATTERY[1] + 220, BATTERY[2]], in: 'air-channel-left' },
			'channel, lower left': { at: [70, BATTERY[1] + 72, BATTERY[2]], in: 'air-channel-left' },
			'duct behind the battery, left': { at: [70, 495, BATTERY[2] - 445], in: 'duct-left' }
		},
		links: [
			['under the grille', 'middle of the fan'], ['middle of the fan', 'fan\'s outlet'], ['fan\'s outlet', 'duct below the seat\'s rail'], ['duct below the seat\'s rail', 'duct behind the battery, right'], ['duct behind the battery, right', 'channel, upper right'], ['duct behind the battery, right', 'channel, lower right'],
			['channel, upper right', 'channel, upper left'], ['channel, lower right', 'channel, lower left'], ['channel, upper left', 'duct behind the battery, left'], ['channel, lower left', 'duct behind the battery, left']
		],
		// Between two cells there are 3.5 mm, with a thin plate in the middle. One line per gap.
		narrow: [22, 170].flatMap((floor) => Array.from({ length: 27 }, (_, k) => { const at = [BATTERY[1] + floor + 47.2, BATTERY[2] + 415 - (268 + 17.5 * k + 16.87)]; return { name: 'The gaps between the cells', in: ['spacers-*', 'cell-*'], voxel: 0.4, r: 10, inRoom: 18, line: [[-70, ...at], [70, ...at]] }; })),
		view: { from: [-1.1, 1.1, -1.1], at: [-0.15, 0.45, 0], fov: 32 }
	},
	'cabin-air': {
		name: 'Air for the cabin, half warm, to the feet',
		color: '#9ad0f5',
		gas: true,
		assemblies: ['climate-cabin', 'climate-ducts'],
		parts: ['heater-box', 'blower-case', 'blower-motor', 'cabin-filter', 'cabin-filter-lid', 'intake-flap', 'temperature-flap', 'face-flap', 'foot-flap', 'windshield-flap', 'heater-core', 'electric-heater', 'heater-box-drain-hose', 'air-duct-*'],
		// The evaporator's fins and the fan's blades let the air through, and are finer than the cubes, so both are left out.
		joints: { 'temperature-servo-gear-turn': 11, 'mode-servo-gear-turn': 78 },
		ignore: ['paper-filter', 'steel-galvanized'],
		published: null,
		voxel: 2.5,
		open: 60,
		pour: 'intake',
		ends: [
			...[-85, -28, 28, 85].map((x) => ({ name: 'the fresh air\'s opening', at: [-329 + x, 852, 1140], r: 60 })), { name: 'the drain', at: [-245, 268, 1003], r: 12 },
			...[1, -1].flatMap((s) => [{ name: 'at the feet', at: [184 * s, 654, 854], r: 24 }, ...[-28, 0, 28].map((x) => ({ name: 'a register under a front seat', at: [262 * s + x, 350, -30], r: 40 }))]),
			...Array.from({ length: 19 }, (_, k) => ({ name: 'the slot below the windshield', at: [-468 + 52 * k, 1070, 1174], r: 30 }))
		],
		places: {
			intake: { at: [-329, 850, 1085], in: 'blower-case' },
			'above the filter': { at: [-329, 800, 975], in: 'blower-case' },
			'below the filter': { at: [-329, 720, 975], in: 'blower-case' },
			'fan\'s outlet': { at: [-240, 625, 1070], in: 'blower-case' },
			'in front of the evaporator': { at: [0, 640, 1075], in: 'heater-box' },
			'behind the evaporator': { at: [0, 640, 980], in: 'heater-box' },
			'mixing room': { at: [0, 830, 980], in: 'heater-box' },
			'behind the heater core': { at: [0, 660, 881], in: 'heater-box' },
			'channel to the feet': { at: [0, 700, 852], in: 'heater-box' },
			'duct to the left feet': { at: [181, 720, 852], in: 'air-duct-foot-left' },
			'duct to the right feet': { at: [-181, 720, 852], in: 'air-duct-foot-right' },
			'left floor duct': { at: [268, 290, 560], in: 'air-duct-floor-left' },
			'right floor duct': { at: [-268, 290, 560], in: 'air-duct-floor-right' }
		},
		links: [
			['intake', 'above the filter'], ['above the filter', 'below the filter'], ['below the filter', 'fan\'s outlet'], ['fan\'s outlet', 'in front of the evaporator'], ['in front of the evaporator', 'behind the evaporator'], ['behind the evaporator', 'mixing room'],
			['behind the evaporator', 'behind the heater core'], ['behind the heater core', 'mixing room'], ['mixing room', 'channel to the feet'], ['channel to the feet', 'duct to the left feet'], ['channel to the feet', 'duct to the right feet'], ['channel to the feet', 'left floor duct'], ['channel to the feet', 'right floor duct']
		],
		view: { from: [0.9, 1.5, -0.9], at: [-0.05, 0.75, 0.95], fov: 30 }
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
export const LATER = [];
