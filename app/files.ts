/**
 * The detailed car's files, and which of them a picture needs.
 */
import type { Season } from '../site/web/src/car/season';
import type { Pose } from '../../src/car/scene';

const found = import.meta.glob<string>('../packs/*.pack', {
	query: '?url',
	import: 'default',
	eager: true
});
const urls = new Map(
	Object.entries(found).map(([path, url]) => [path.replace(/^.*\/|\.pack$/g, ''), url])
);
export const urlOf = (name: string) => {
	const url = urls.get(name);
	if (!url) throw new Error(`There’s no car/${name}.pack. Run car/app/build.mjs`);
	return url;
};

/** Those in one entry only work together. */
export type Steps = readonly (readonly string[])[];

/** What one sees from outside. The first picture waits for all of it, so that no car without wheels ever shows. */
export const outside = (season: Season): Steps => [
	['body', 'glass'],
	// The wheels hang on the suspension, and the right side is a mirrored copy of the left.
	['steering-and-suspension', 'brakes-and-wheels', `wheels-${season}`],
	['lamps', 'door-mirrors', 'outside-fittings', 'license-plates', 'rear-wiper', 'front-wipers']
];
const inside: Steps = [
	['body-shell', 'doors', 'tailgate', 'door-labels'],
	['dashboard', 'steering-wheel', 'front-seats'],
	['middle-row', 'rear-row', 'console', 'cabin-trim', 'load-floor', 'pedals']
];
const shafts: Steps = [['engine-core', 'transaxle']];
const bay: Steps = [
	['engine-core', 'spark-plug-area', 'inverter'],
	['intake', 'cooling', 'engine-outside', 'bay-electrics-and-fluids'],
	['transaxle', 'oil']
];
const energy: Steps = [
	['engine-core', 'transaxle', 'spark-plug-area', 'inverter'],
	['hybrid-battery', 'fuel', 'floor-cable'],
	['engine-outside', 'exhaust']
];
const under: Steps = [['under-covers', 'exhaust', 'fuel', 'oil', 'engine-core', 'transaxle']];

export interface Need {
	pose: Pose;
	/** Only the parts that turn. */
	alone: boolean;
	hood: boolean;
	/** For a guide: the files its parts are in, and where it looks. */
	files?: readonly string[];
	camera?: string;
}

/** What has to be there before a picture shows, and what may come after. */
export function needed(need: Need, season: Season): { first: Steps; then: Steps } {
	const shell = outside(season);
	switch (need.pose) {
		case 'drive':
			return { first: shell, then: [] };
		case 'car':
			return { first: shell, then: need.hood ? [...bay, ...inside] : inside };
		case 'cabin':
			return { first: [...shell, ...inside], then: [] };
		case 'energy':
			return need.alone
				? { first: [shell[1], ...shafts], then: [] }
				: { first: [...shell, ...energy], then: [] };
		case 'guide': {
			const camera = need.camera ?? '';
			return {
				first: [
					...shell,
					...(need.files?.length ? [need.files] : []),
					...(need.hood || camera === 'bay' ? bay : []),
					...(camera.startsWith('under') ? under : [])
				],
				then: inside
			};
		}
	}
}
