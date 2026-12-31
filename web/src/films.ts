/** Our own films, made from the assemblies' files by blender/leaks.mjs and blender/planetary-film.mjs. `pnpm films` makes the web's copies. */
import type { Lang } from './course/types.ts';

export interface Film {
	id: string;
	/** Below private/videos/ in the main clone. */
	from: string;
	/** Second of the still. */
	still: number;
	/** Words in the picture, in this language. */
	captions?: Lang;
	/** Which film's name and words it has in src/texts/, if not its own. */
	of?: string;
	/** There's one with captions in each language, and people see only theirs. */
	instead?: true;
}
export const FILMS: Film[] = [
	{
		id: 'power-split',
		from: 'bolygomu/bolygomu.mp4',
		still: 20,
		captions: 'hu'
	},
	{
		id: 'engine-coolant',
		from: 'engine-coolant.mp4',
		still: 13,
		captions: 'en'
	},
	{
		id: 'hybrid-coolant',
		from: 'hybrid-coolant.mp4',
		still: 13,
		captions: 'en'
	},
	{
		id: 'engine-oil',
		from: 'engine-oil.mp4',
		still: 17,
		captions: 'en'
	},
	{
		id: 'brake-lines',
		from: 'brake-lines.mp4',
		still: 13,
		captions: 'en'
	},
	{
		id: 'cylinder-1',
		from: 'cylinder-1.mp4',
		still: 9,
		captions: 'en'
	},
	{
		id: 'intake-air',
		from: 'intake-air.mp4',
		still: 13,
		captions: 'en'
	},
	{
		id: 'egr',
		from: 'egr.mp4',
		still: 9.5,
		captions: 'en',
		instead: true
	},
	{
		id: 'egr-hu',
		from: 'egr-hu.mp4',
		still: 9.5,
		of: 'egr',
		captions: 'hu',
		instead: true
	},
	{
		id: 'exhaust',
		from: 'exhaust.mp4',
		still: 13,
		captions: 'en'
	},
	{
		id: 'airbags',
		from: 'airbags.mp4',
		still: 19,
		captions: 'en'
	}
];
