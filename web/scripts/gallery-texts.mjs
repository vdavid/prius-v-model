/**
 * What the gallery says about our renders, and its parts of the car. What it says about the private pictures is private too, and lies beside
 * them: private/gallery/texts.mjs in the main clone, which gets the tools below. This file is in git, so nothing about those goes here.
 */
import { layerOfFile, layerOfPart } from '../src/car/layers.ts';
import { FILMS } from '../src/films.ts';
import en from '../src/texts/en/pages.ts';
import { parts } from '../prepare/repo.ts';

export const AREAS = {
	outside: 'Outside',
	cabin: 'Cabin',
	bay: 'Under the hood',
	engine: 'Engine',
	hybrid: 'Hybrid drive and battery',
	cooling: 'Cooling and climate',
	brakes: 'Brakes and wheels',
	chassis: 'Suspension and underside',
	exhaust: 'Exhaust and fuel',
	electrics: 'Electrics',
	rest: 'Materials, labels, and tests'
};
const OF_LAYER = {
	body: 'outside',
	doors: 'outside',
	glass: 'outside',
	interior: 'cabin',
	seats: 'cabin',
	engine: 'engine',
	hybrid: 'hybrid',
	battery: 'hybrid',
	cooling: 'cooling',
	climate: 'cooling',
	brakes: 'brakes',
	chassis: 'chassis',
	exhaust: 'exhaust',
	fuel: 'exhaust',
	electrics: 'electrics'
};
/** Where a render's name says more than its layer. */
const OF_NAME = {
	'engine-bay': 'bay',
	'engine-bay-maintenance': 'bay',
	'spark-plug-area': 'bay',
	'bay-electrics-and-fluids': 'bay',
	'battery-12v': 'bay',
	pedals: 'cabin',
	'brake-system': 'brakes',
	'under-covers': 'chassis',
	materials: 'rest',
	details: 'rest',
	hardware: 'rest',
	labels: 'rest',
	'labels-on-battery': 'rest',
	'labels-on-engine-cover': 'rest',
	'labels-on-visor': 'rest',
	leaks: 'rest',
	frame: 'rest'
};
const RENDERS = {
	'battery-12v': '12 V battery',
	'bay-electrics-and-fluids': 'Electrics and fluids under the hood',
	'climate-bay': 'Air conditioning under the hood',
	'climate-cabin': 'Air conditioning behind the dashboard',
	details: 'Board of details',
	'engine-bay-maintenance': 'Engine bay, what one opens for service',
	'engine-core': 'Inside of the engine',
	'engine-outside': 'What sits around the engine',
	frame: 'Where the big things sit',
	hardware: 'Bolts and clips',
	leaks: 'Leak test',
	materials: 'Board of materials'
};

const areaOf = (name) => OF_NAME[name] ?? OF_LAYER[layerOfFile(name)];
const say = (name) => {
	const words = name.replace(/[-_]+/g, ' ').trim();
	return words[0].toUpperCase() + words.slice(1);
};
const known = new Map(parts().map((one) => [one.id, one]));
/** `front-strut-front-subframe` as the parts that it names, or nothing if some of it is no part. */
function partsIn(name) {
	if (!name) return [];
	for (let end = name.length; end > 0; end = name.lastIndexOf('-', end - 1)) {
		const part = known.get(name.slice(0, end));
		const rest = part && partsIn(name.slice(end + 1));
		if (rest) return [part, ...rest];
	}
	return undefined;
}
/** A title and a part of the car, for a file that's named after parts of the list. */
function ofParts(name) {
	const list = partsIn(name);
	if (!list) return { title: say(name), area: areaOf(name) };
	const names = list.map(({ name }, k) => (k ? name[0].toLowerCase() + name.slice(1) : name));
	const last = names.pop();
	const [{ system, assembly }] = list;
	return {
		title: names.length ? `${names.join(', ')}${names.length > 1 ? ',' : ''} and ${last}` : last,
		area: OF_LAYER[layerOfPart(system, assembly)]
	};
}
export const tools = {
	FILMS: FILMS.map((one) => ({ ...one, ...en.films.all[one.of ?? one.id] })),
	areaOf,
	say,
	ofParts
};
export const renderTexts = (name) => ({
	kind: 'render',
	area: areaOf(name),
	title: RENDERS[name] ?? say(name)
});
