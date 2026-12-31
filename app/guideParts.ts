/**
 * The guides' parts on the detailed car: which of its own parts each one is, and how it moves there. What to call them, and where to look at
 * them from, is in `../guideParts.ts`, for both cars.
 */
import type { PartName } from '../../src/guides/parts';
import type { Turn } from '../../src/logic/guide';
import type { Season } from '../site/web/src/car/season';

interface Where {
	/** The parts' nodes. Those on the right side end in `@right`, or have their side in the name. */
	nodes: string[];
	/** The joint that a step loosens, lifts, or pulls it with, and how far it goes for that: degrees or millimeters. */
	joint?: [id: string, far: number];
	/** Nobody knows for sure where it is on the real car. */
	approximate?: boolean;
}

const pair = (name: string) => [`${name}-left`, `${name}-right`];
const five = [1, 2, 3, 4, 5];

/** Everything that's the same in each turn of a round, and on both kinds of wheels. */
const fixed: Partial<Record<PartName, Where>> = {
	'under-cover': { nodes: ['engine-under-cover', 'subframe-under-cover'] },
	'under-cover-flap': { nodes: ['engine-under-cover-flap'] },
	'drain-plug': { nodes: ['oil-drain-plug'], joint: ['oil-drain-plug-screw', 2160] },
	'oil-filter': { nodes: ['oil-filter'], joint: ['oil-filter-screw', 1440] },
	'transaxle-fill-plug': {
		nodes: ['transaxle-filler-plug'],
		joint: ['transaxle-filler-plug-screw', 1800]
	},
	'transaxle-drain-plug': {
		nodes: ['transaxle-drain-plug'],
		joint: ['transaxle-drain-plug-screw', 1800]
	},
	'inverter-coolant-drain-plug': {
		nodes: ['inverter-coolant-drain-plug'],
		joint: ['inverter-coolant-drain-plug-screw', 1800]
	},
	'radiator-drain-cock': { nodes: ['radiator-drain-cock'] },
	exhaust: { nodes: ['front-pipe', 'tail-pipe'] },

	'oil-dipstick': { nodes: ['oil-dipstick'], joint: ['oil-dipstick-slide', 260] },
	'oil-filler-cap': { nodes: ['oil-filler-cap'], joint: ['oil-filler-cap-turn', 90] },
	'engine-coolant-tank': { nodes: ['coolant-tank'] },
	'inverter-coolant-tank': { nodes: ['inverter-coolant-tank'] },
	'brake-fluid-tank': { nodes: ['brake-fluid-tank'] },
	'air-filter-box': { nodes: ['air-box-lid', 'air-box-case'] },
	'air-filter': { nodes: ['air-filter'] },
	engine: { nodes: ['engine-cover', 'head-cover', 'cylinder-head', 'cylinder-block'] },
	'engine-cover': { nodes: ['engine-cover'] },
	inverter: { nodes: ['inverter-housing', 'inverter-lid', 'inverter-guard', 'inverter-cooler'] },
	'orange-cables': { nodes: ['high-voltage-cable', 'generator-cable', 'motor-cable'] },
	transaxle: { nodes: ['transaxle-housing', 'transaxle-case', 'transaxle-generator-cover'] },
	radiator: { nodes: ['radiator'] },
	'radiator-hoses': { nodes: ['radiator-hose-1', 'radiator-hose-2', 'radiator-hose-3'] },

	'wiper-left': { nodes: ['wiper-arm-left'], joint: ['wiper-arm-left-lift', 60] },
	'wiper-right': { nodes: ['wiper-arm-right'], joint: ['wiper-arm-right-lift', 60] },
	'cowl-cover': { nodes: ['cowl-louver', 'cowl-side-cover-left', 'cowl-side-cover-right'] },
	'cowl-brace': { nodes: ['cowl-reinforcement'] },
	'cowl-tray': { nodes: ['cowl-tray'] },
	'wiper-motor': { nodes: ['wiper-link'] },

	'glove-box': { nodes: ['glove-door-lower'] },
	'cabin-filter-cover': { nodes: ['glove-filter-lid', 'cabin-filter-lid'] },
	'cabin-air-filter': { nodes: ['cabin-filter'] },
	// The manual says which side of the console, and nobody has measured where on it.
	'battery-vent': { nodes: ['console-side-right'], approximate: true },
	'hybrid-battery': { nodes: ['battery'] },
	dashboard: { nodes: ['dash-pad', 'dash-lower-frame', 'dash-driver-panel', 'dash-meter-hood'] },
	'air-vents': { nodes: ['dash-vent-center', ...pair('dash-side-vent')] },
	'brake-pedal': { nodes: ['brake-pedal'] },
	'parking-brake-pedal': { nodes: ['parking-brake-pedal'] },

	'battery-12v': { nodes: ['battery-12v'] },
	'battery-12v-minus': { nodes: ['battery-12v-negative-clamp'] },
	'boot-side-box-right': { nodes: ['deck-side-box'] },

	'lamps-front': { nodes: ['headlamp-cover', 'daytime-lamp-cover'].flatMap(pair) },
	'lamps-rear': {
		nodes: [
			...['tail-lamp-red-cover', 'tail-lamp-clear-cover', 'tail-lamp-corner-cover'].flatMap(pair),
			'high-stop-lamp'
		]
	},
	'lamps-plate': { nodes: ['license-plate-lamps'] },
	hood: { nodes: ['hood'] },
	body: {
		nodes: [
			...['front-door', 'rear-door', 'front-fender', 'side-panel'].flatMap(pair),
			...['hood', 'roof', 'tailgate', 'front-bumper', 'rear-bumper']
		]
	},
	windshield: { nodes: ['windshield'] }
};

/** A part where a step means it. `undefined`: it's one of the props, under its own name. */
export function whereIs(name: PartName, { x, z, cylinder = 1 }: Turn, season: Season): Where {
	const own = fixed[name];
	if (own) return own;
	const wheel = name.match(/^wheel-([fr])([lr])$/);
	const right = (wheel ? wheel[2] === 'r' : x) ? '@right' : '';
	const rear = wheel ? wheel[1] === 'r' : /-(front|rear)$/.test(name) ? name.endsWith('-rear') : z;
	const end = rear ? 'rear' : 'front';
	const at = (...nodes: string[]) => ({ nodes: nodes.map((node) => node + right) });
	if (wheel) return at(`wheel-${season}-${end}`);
	const winter = season === 'winter' ? '-winter' : '';
	switch (name) {
		case 'wheel-nuts':
			return {
				...at(...five.map((k) => `wheel-nut-${end}-${k}`)),
				joint: [`wheel-nut-screw`, 1440]
			};
		case 'wheel-hub':
			return at(`look-${end}-hub`);
		case 'tire-valve':
			return at(`tire-valve${winter}-${end}`, `tire-valve-cap${winter}-${end}`);
		case 'brake-disc-front':
		case 'brake-disc-rear':
			return at(`${end}-brake-disc`);
		case 'brake-caliper-front':
		case 'brake-caliper-rear':
			return at(`${end}-caliper`);
		case 'brake-bracket-rear':
			return at('rear-caliper-bracket');
		case 'brake-pads-front':
		case 'brake-pads-rear':
			return at(`${end}-brake-pad-outer`, `${end}-brake-pad-inner`);
		case 'brake-slide-pins-rear':
			return at('rear-slide-pin-1', 'rear-slide-pin-2');
		case 'ignition-coil':
			return {
				nodes: [`ignition-coil-${cylinder}`],
				joint: [`ignition-coil-slide/ignition-coil-${cylinder}`, 150]
			};
		case 'spark-plug':
			return {
				nodes: [`spark-plug-${cylinder}`],
				joint: [`spark-plug-screw/spark-plug-${cylinder}`, 2880]
			};
		default:
			return { nodes: [name] };
	}
}
/** Not on the car, but beside or under it: jacks, stands, and the marks of the jack points. */
export const isProp = (name: string) => /^(jack-|floor-jack-)/.test(name);
