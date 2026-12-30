/**
 * The lab's recorded tests: which there are, what each depends on, and where their results lie. `record.ts` runs them on this laptop and commits
 * their results to `recorded/`. The build only reads those, and compares each test's inputs with those that it ran on.
 */
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { LOOPS } from '../src/lab/loops.ts';
import { hash } from './lab/pack.mjs';
import { assemblies, parts, read, root, web } from './repo.ts';

export const folder = join(web, 'recorded');
const index = join(folder, 'lab.json');
/** All results together, in bytes. Git keeps every version of them, so they have to stay small. */
export const MOST = 2e6;

export interface Test {
	id: string;
	/** In `prepare/lab/`. */
	script: string;
	args: string[];
	/** The packs that it writes. */
	makes: string[];
	/** A hash of all that its result depends on. */
	inputs: string;
}
/** By test: on which day, and on which inputs. */
export type Recorded = Record<string, { day: string; inputs: string }>;

export const recorded = (): Recorded =>
	existsSync(index) ? (JSON.parse(readFileSync(index, 'utf8')) as Recorded) : {};
export const indexFile = index;
/** Brotli, since that's a third smaller than the gzip that browsers unpack. */
export const fileOf = (pack: string) => join(folder, `${pack}.br`);

const SCRIPTS = [
	'cross',
	'couplings',
	'flow',
	'gltf',
	'leak-systems',
	'leaks',
	'matrix',
	'motions',
	'rain',
	'rain-systems',
	'scene',
	'voxels'
];

export async function tests(): Promise<Test[]> {
	const files = new Map(assemblies());
	const recipe = [
		...SCRIPTS.map((name) => read(`blender/${name}.mjs`)),
		...['pack', 'rain', 'fluids'].map((name) => read(`web/prepare/lab/${name}.mjs`)),
		read('frame/points.json')
	];
	/** An assembly's shapes, and what they hang on. */
	const model = new Map(
		[...files].map(([name, file]) => {
			const joins = join(root, `assemblies/${name}/joins.json`);
			const sum = createHash('sha256').update(readFileSync(file));
			if (existsSync(joins)) sum.update(readFileSync(joins));
			return [name, `${name} ${sum.digest('hex')}`];
		})
	);
	const of = (names: Iterable<string>) => [...names].sort().map((name) => model.get(name)!);
	// The rain falls on open doors too, so it depends on how they move.
	const moves = parts().flatMap(({ id, motion }) => (motion ? [[id, motion]] : []));
	const { SYSTEMS } = await import('../../blender/leak-systems.mjs');
	const words = (system: unknown) =>
		JSON.stringify(system, (_, value: unknown) =>
			typeof value === 'function' || value instanceof RegExp ? String(value) : value
		);
	return [
		{
			id: 'rain',
			script: 'rain',
			args: [],
			makes: ['rain-front-door-slot', 'rain-cowl', 'rain-tailgate', 'rain-car'],
			inputs: hash(
				...recipe,
				read('parts/couplings.json'),
				JSON.stringify(moves),
				...of(files.keys())
			)
		},
		...LOOPS.map(({ id }) => ({
			id: `fluid-${id}`,
			script: 'fluids',
			args: [id],
			makes: [`fluid-${id}`],
			inputs: hash(
				...recipe,
				words(SYSTEMS[id]),
				...of(SYSTEMS[id].assemblies.filter((name) => files.has(name)))
			)
		}))
	];
}
