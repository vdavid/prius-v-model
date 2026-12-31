/**
 * The lab's data. The grids are results of the project's own tests in blender/, recorded in `recorded/` by `pnpm lab`, so the build runs no test.
 * It only says which ones ran on an older version of the model. What the full tests found comes from docs/, where they write it.
 */
import { existsSync, readFileSync } from 'node:fs';
import { brotliDecompressSync, gzipSync } from 'node:zlib';
import type {
	BalanceFound,
	Lab,
	LoopFound,
	RainFound,
	Spot,
	SpringFound
} from '../src/lab/types.ts';
import { fileOf, recorded, tests } from './lab-tests.ts';
import { json, read, type RawPart } from './repo.ts';
import { washers } from './washers.ts';

/** Each result, as browsers can unpack it. */
async function packs(put: (name: string, data: Buffer) => string): Promise<Lab['packs']> {
	const out: Lab['packs'] = {};
	const known = recorded();
	const older: string[] = [];
	for (const { id, inputs, makes } of await tests()) {
		const run = known[id];
		if (!run || !makes.every((name) => existsSync(fileOf(name)))) {
			console.warn(`Careful: the lab goes without ${id}, which has no result yet: \`pnpm lab\``);
			continue;
		}
		const old = run.inputs !== inputs;
		if (old) older.push(id);
		for (const name of makes) {
			const data = gzipSync(brotliDecompressSync(readFileSync(fileOf(name))), { level: 9 });
			out[name] = { url: put(`lab-${name}`, data), bytes: data.length, day: run.day, old };
		}
	}
	if (older.length)
		console.warn(
			`Careful: the model changed since these lab tests ran, and the site says so: ${older.join(', ')}. \`pnpm lab\` runs them`
		);
	return out;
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

/** The model may be in the middle of a change. Then the lab only shows the tank, and the build says so. */
async function washing(put: (name: string, data: Buffer) => string) {
	try {
		return put('lab-washers', gzipSync(JSON.stringify(await washers()), { level: 9 }));
	} catch (error) {
		console.warn(`Careful: the lab goes without the washers' hoses: ${String(error)}`);
	}
}

export async function lab(put: (name: string, data: Buffer) => string): Promise<Lab> {
	return {
		packs: await packs(put),
		rain: rainFound(),
		loops: loopsFound(),
		balance: balanceFound(),
		washers: await washing(put)
	};
}
/** What each node is called in the parts list. */
export const namesOf = (list: RawPart[]): Record<string, string> =>
	Object.fromEntries(
		list.flatMap(({ name, nodes = [] }) => nodes.map((node) => [node.replace(/^look-/, ''), name]))
	);
