/**
 * The lab's data. The grids come out of the project's own tests in blender/, run here in processes of their own, and stay in `.cache-lab/` until a
 * model or a test changes. What those tests found comes from docs/, where they write it. A view whose test fails is left out with a warning, so
 * that a model in the middle of a change never stops the site.
 */
import { spawn } from 'node:child_process';
import {
	existsSync,
	mkdirSync,
	mkdtempSync,
	readFileSync,
	readdirSync,
	renameSync,
	rmSync
} from 'node:fs';
import { availableParallelism, totalmem } from 'node:os';
import { join } from 'node:path';
import { LOOPS } from '../src/lab/loops.ts';
import type {
	BalanceFound,
	Lab,
	LoopFound,
	RainFound,
	Spot,
	SpringFound
} from '../src/lab/types.ts';
import { hash } from './lab/pack.mjs';
import { assemblies, json, read, root, web, type RawPart } from './repo.ts';

const cache = join(web, '.cache-lab');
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

/** Runs what's missing, and gives each pack's file. */
async function packs(): Promise<Map<string, string>> {
	const files = new Map(assemblies());
	const recipe = [
		...SCRIPTS.map((name) => read(`blender/${name}.mjs`)),
		...['pack', 'rain', 'fluids'].map((name) => read(`web/prepare/lab/${name}.mjs`)),
		read('frame/points.json'),
		...[...files].map(([name]) => {
			const path = `assemblies/${name}/joins.json`;
			return existsSync(join(root, path)) ? read(path) : '';
		})
	];
	const of = (names: Iterable<string>) =>
		[...names].sort().map((name) => readFileSync(files.get(name)!));
	const moves = json<unknown>('parts/couplings.json');
	const { SYSTEMS } = await import('../../blender/leak-systems.mjs');
	const jobs = [
		{
			script: 'rain',
			args: [] as string[],
			makes: ['rain-front-door-slot', 'rain-cowl', 'rain-tailgate', 'rain-car'],
			key: hash(...recipe, JSON.stringify(moves), ...of(files.keys()))
		},
		...LOOPS.map(({ id }) => ({
			script: 'fluids',
			args: [id],
			makes: [`fluid-${id}`],
			key: hash(...recipe, ...of(SYSTEMS[id].assemblies.filter((name) => files.has(name))))
		}))
	];
	mkdirSync(cache, { recursive: true });
	const path = (name: string, key: string) => join(cache, `${name}-${key}.pack`);
	const queue = jobs.filter(
		({ makes, key }) => !makes.every((name) => existsSync(path(name, key)))
	);
	if (queue.length && !existsSync(join(root, 'blender/node_modules'))) {
		console.warn(
			'Careful: the lab needs `pnpm install` in blender/, so its new grids are left out'
		);
		queue.length = 0;
	}
	const start = performance.now();
	const work = async () => {
		for (let job = queue.shift(); job; job = queue.shift()) {
			const { script, args, makes, key } = job;
			const folder = mkdtempSync(join(cache, 'new-'));
			const child = spawn(
				process.execPath,
				[
					'--max-old-space-size=6000',
					join(import.meta.dirname, `lab/${script}.mjs`),
					folder,
					...args
				],
				{ stdio: ['ignore', 'ignore', 'pipe'] }
			);
			let said = '';
			child.stderr.on('data', (data) => (said += data));
			const code = await new Promise((done) => child.on('close', done));
			if (code)
				console.warn(
					`Careful: the lab goes without ${makes.join(', ')}: ${said.match(/^\w*Error: .+/m)?.[0] ?? said.slice(0, 300)}`
				);
			else for (const name of makes) renameSync(join(folder, `${name}.pack`), path(name, key));
			rmSync(folder, { recursive: true, force: true });
		}
	};
	const many = queue.length;
	// Each may take 2 GB.
	const lanes = Math.max(1, Math.min(4, availableParallelism(), Math.floor(totalmem() / 4e9)));
	await Promise.all(Array.from({ length: lanes }, work));
	if (many)
		console.log(
			`${many} of the lab's tests run, ${((performance.now() - start) / 1000).toFixed(0)} s`
		);
	const made = new Map(
		jobs.flatMap(({ makes, key }) =>
			makes.map((name) => [name, path(name, key)] as const).filter(([, file]) => existsSync(file))
		)
	);
	const wanted = new Set(made.values());
	for (const file of readdirSync(cache))
		if (!wanted.has(join(cache, file))) rmSync(join(cache, file), { recursive: true });
	return made;
}

const spot = (text: string, by = 1) => text.split(',').map((one) => Math.round(+one * by)) as Spot;
const named = (text: string) => [...text.matchAll(/`([^`]+)`/g)].map(([, name]) => name);

/** docs/rain.md, by the tests' ids. */
export function rainFound(text = read('docs/rain.md')): Record<string, RainFound> {
	const out: Record<string, RainFound> = {};
	for (const section of text.split('\n## ').slice(1)) {
		const id = section.match(/^`([\w-]+)`, cubes of/m)?.[1];
		if (!id) continue;
		const found: RainFound = { stands: [], into: [], dry: [] };
		out[id] = found;
		let where = '';
		for (const line of section.split('\n')) {
			const pool = line.match(
				/^- ([\d.]+) (m?l), up to (\d+) mm deep\. Lowest at \(([^)]+)\), on (.+?)\.(?: Spills|$)/
			);
			const way = line.match(/^- through a gap of about ([\d.]+) mm between (.+), at \(([^)]+)\)/);
			where = line.match(/^\*\*Gets into (.+?)\*\* in/)?.[1] ?? where;
			const dry = line.match(/^\*\*Stays dry\*\*: (.+)\.$/);
			if (pool)
				found.stands.push({
					ml: +pool[1] * (pool[2] === 'l' ? 1000 : 1),
					deep: +pool[3],
					at: spot(pool[4]),
					on: named(pool[5])
				});
			if (way) found.into.push({ where, wide: +way[1], between: named(way[2]), at: spot(way[3]) });
			if (dry) found.dry.push(dry[1]);
		}
	}
	return out;
}

/** docs/leaks.md, by the headings that the tests have. */
export function loopsFound(text = read('docs/leaks.md')): Record<string, LoopFound> {
	return Object.fromEntries(
		text
			.split('\n## ')
			.slice(1)
			.map((section) => [
				section.split('\n')[0],
				{
					full:
						Number(section.match(/, and ([\d.]+) l with the tank filled/)?.[1]) ||
						Number(section.match(/closed rooms hold ([\d.]+) l/)?.[1]) ||
						undefined,
					published: section.match(/Published: ([\d.]+ l)/)?.[1],
					air: section.match(/filler, ([\d.]+ m?l) of its room keep air/)?.[1],
					leaks: [
						...section.matchAll(
							/^- A (?:slit|hole) ([\d.]+) mm wide at \(([^)]+)\), (?:in|between) (.+?)(?:, the widest|\. It)/gm
						)
					].map(([, wide, at, between]) => ({
						wide: +wide,
						at: spot(at, 1000),
						between: named(between)
					}))
				}
			])
	);
}

/** docs/balance.md. `undefined`, with a warning, once its sentences are others. */
export function balanceFound(text = read('docs/balance.md')): BalanceFound | undefined {
	const { curb, front } = json<{ car: { curb: [number, number]; front: [number, number] } }>(
		'blender/weights.json'
	).car;
	const sizes = read('docs/measurements/car.md');
	const most = sizes.match(/kg, ([\d,]+) kg at most/)?.[1];
	const axle = sizes.match(/Each axle carries up to ([\d,]+)/)?.[1];
	const spring = (id: string): SpringFound => {
		const [, lever, a, b, c, d, free, solid] = text
			.match(
				new RegExp(
					`- \`${id}\`: .*?by a lever of ([\\d.]+)\\)\\. Stiffness ([\\d.]+) to ([\\d.]+) N/mm .*?\\*\\*(\\d+) to (\\d+) mm\\*\\* long, of (\\d+) free.*?touch at about (\\d+) mm`
				)
			)!
			.map(Number);
		return { lever, rate: [a, b], length: [c, d], free, solid };
	};
	try {
		return {
			curb,
			front,
			most: Number(most!.replace(',', '')),
			axle: Number(axle!.replace(',', '')),
			high: +text.match(/Middle of the weight: (\d+) mm above/)![1],
			springs: { front: spring('front-spring'), rear: spring('rear-spring') },
			gate: {
				kg: +text.match(/It weighs ([\d.]+) kg here/)![1],
				steps: [...text.matchAll(/^- (\d+)°: (\d+) Nm, (\d+) Nm/gm)].map(
					([, ...one]) => one.map(Number) as [number, number, number]
				)
			},
			hood: {
				kg: +text.match(/## The hood\n\n([\d.]+) kg/)![1],
				edge: +text.match(/front edge lifts (\d+) N/)![1],
				rod: +text.match(/in front of the hinge carries ([\d.]+) kg/)![1]
			}
		};
	} catch {
		console.warn(
			"Careful: docs/balance.md reads differently, so the lab's balance is left out. See prepare/lab.ts"
		);
	}
}

export async function lab(
	put: (name: string, data: Buffer) => string,
	list: RawPart[]
): Promise<Lab> {
	const made = await packs();
	return {
		packs: Object.fromEntries(
			[...made].map(([name, file]) => {
				const data = readFileSync(file);
				return [name, { url: put(`lab-${name}`, data), bytes: data.length }];
			})
		),
		rain: rainFound(),
		loops: loopsFound(),
		balance: balanceFound(),
		names: Object.fromEntries(
			list.flatMap(({ name, nodes = [] }) =>
				nodes.map((node) => [node.replace(/^look-/, ''), name])
			)
		)
	};
}
