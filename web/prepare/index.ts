/**
 * Everything the site needs from the rest of the repo: the car's shapes into `public/car/`, and its data into `src/generated/`. Neither is in
 * git. A shape that didn't change since the last run comes from `.cache/`, so a run takes seconds. Fails when the lists and the files disagree.
 */
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { availableParallelism } from 'node:os';
import { join } from 'node:path';
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import { JOURNEYS } from '../src/course/journey/groups.ts';
import { LAYERS, layerOfFile, type LayerId } from '../src/car/layers.ts';
import type { CarFile, Manifest } from '../src/facts.ts';
import { childrensTrack, course, motionData, partFacts, progress } from './facts.ts';
import {
	hungarianCourse,
	hungarianFacts,
	hungarianNames,
	hungarianThings,
	missing
} from './hungarian.ts';
import { bake, type Baked } from './journeys.ts';
import { lab, namesOf } from './lab.ts';
import { assemblies, joins, json, parts, root, web } from './repo.ts';
import type { Made } from './shapes.ts';
import { findThings } from './things.ts';

const hash = (...data: (string | Buffer)[]) => {
	const sum = createHash('sha256');
	for (const one of data) sum.update(one);
	return sum.digest('hex').slice(0, 12);
};
const cache = join(web, '.cache');

if (!isMainThread) {
	const { thin } = await import('./shapes.ts');
	parentPort!.on('message', async ({ file, key }: { file: string; key: string }) => {
		const { bytes, ...rest } = await thin(file);
		writeFileSync(join(cache, `${key}.pack`), bytes);
		writeFileSync(join(cache, `${key}.json`), JSON.stringify(rest));
		parentPort!.postMessage(key);
	});
} else await main();

async function main() {
	const start = performance.now();
	mkdirSync(cache, { recursive: true });
	const recipe =
		readFileSync(join(import.meta.dirname, 'shapes.ts')) +
		readFileSync(join(web, 'pnpm-lock.yaml'), 'utf8');
	const files = assemblies().map(([name, file]) => ({
		name,
		file,
		key: `${name}-${hash(recipe, readFileSync(file))}`
	}));

	const todo = files.filter(({ key }) => !existsSync(join(cache, `${key}.json`)));
	const queue = [...todo];
	await Promise.all(
		Array.from(
			{ length: Math.min(queue.length, availableParallelism()) },
			() =>
				new Promise<void>((done, fail) => {
					const worker = new Worker(import.meta.filename);
					const next = () => {
						const one = queue.shift();
						if (one) worker.postMessage(one);
						else void worker.terminate().then(() => done());
					};
					worker.on('message', next);
					worker.on('error', fail);
					next();
				})
		)
	);

	const list = parts();
	const facts = partFacts(list);
	const made = new Map(
		files.map(({ name, key }) => [
			name,
			JSON.parse(readFileSync(join(cache, `${key}.json`), 'utf8')) as Omit<Made, 'bytes'>
		])
	);
	const layerOf = new Map<string, LayerId>(
		facts.flatMap(({ nodes, layer }) => nodes.map((node) => [node, layer] as const))
	);
	const nodes = new Set([...made.values()].flatMap((one) => one.nodes));
	const things = findThings(list);
	const problems = [
		...things.problems.map((one) => `prepare/things-list.ts, ${one}`),
		...facts.flatMap((part) =>
			part.nodes
				.filter((node) => !nodes.has(node))
				.map((node) => `${part.id} has a node ${node} that's in no .glb`)
		),
		...joins()
			.flat()
			.filter((node) => !nodes.has(node))
			.map((node) => `joins.json names ${node}, which is in no .glb`)
	];
	// Others may be in the middle of a change. The site shows the rest, and says so here.
	for (const one of problems) console.warn(`Careful: ${one}`);

	const out = join(web, 'public/car');
	rmSync(out, { recursive: true, force: true });
	mkdirSync(out, { recursive: true });
	/** `.pack` is a gzipped file that nobody unpacks on the way, so the page can count its bytes. */
	const put = (name: string, data: Buffer) => {
		const url = `/car/${name}-${hash(data)}.pack`;
		writeFileSync(join(web, 'public', url), data);
		return url;
	};
	const { gzipSync } = await import('node:zlib');
	const pack = (name: string, data: unknown) =>
		put(name, gzipSync(JSON.stringify(data), { level: 9 }));

	const carFiles: CarFile[] = files.map(({ name, key }) => {
		const bytes = readFileSync(join(cache, `${key}.pack`));
		const { raw, nodes } = made.get(name)!;
		const found = new Set(nodes.flatMap((node) => layerOf.get(node) ?? []));
		found.add(layerOfFile(name));
		return {
			name,
			url: put(name, bytes),
			bytes: bytes.length,
			raw,
			layers: LAYERS.map(({ id }) => id).filter((id) => found.has(id))
		};
	});
	// The lessons' journeys: many files' parts in one small one. A second or two each, so they're kept as well.
	const journeyRecipe = ['journeys.ts', '../src/course/journey/groups.ts'].map((file) =>
		readFileSync(join(import.meta.dirname, file))
	);
	const journeyKeys: string[] = [];
	const journeys: [string, unknown][] = [];
	for (const [name, groups] of Object.entries(JOURNEYS)) {
		const used = ['hardware', ...new Set(groups.flatMap(({ from }) => from))];
		const key = `journey-${name}-${hash(recipe, ...journeyRecipe, ...used.map((one) => files.find((file) => file.name === one)!.key))}`;
		journeyKeys.push(key);
		const [shape, about] = [join(cache, `${key}.pack`), join(cache, `${key}.json`)];
		if (!existsSync(about)) {
			const { bytes, ...rest }: Baked = await bake(
				groups,
				(one) => files.find((file) => file.name === one)!.file
			);
			writeFileSync(shape, bytes);
			writeFileSync(about, JSON.stringify(rest));
		}
		const bytes = readFileSync(shape);
		const { groups: baked } = JSON.parse(readFileSync(about, 'utf8')) as Baked;
		journeys.push([
			name,
			{ url: put(`journey-${name}`, bytes), bytes: bytes.length, groups: baked }
		]);
	}
	const bags = readFileSync(join(root, 'assemblies/airbags/open.bin'));
	const battery = json<{ points: { id: string; at: number[] }[] }>('frame/points.json').points.find(
		({ id }) => id === 'hybrid-battery-floor'
	)!;
	const manifest: Manifest = {
		files: carFiles,
		facts: { en: pack('facts', facts), hu: pack('facts-hu', hungarianFacts(facts)) },
		things: {
			en: pack('things', things.data),
			hu: pack('things-hu', hungarianThings(things.data))
		},
		motion: pack('motion', motionData(list)),
		airbags: { url: put('airbags', bags), bytes: bags.length },
		joins: joins(),
		battery: battery.at.map((v) => v / 1000) as Manifest['battery']
	};
	const generated = join(web, 'src/generated');
	mkdirSync(generated, { recursive: true });
	const write = (name: string, data: unknown) =>
		writeFileSync(join(generated, `${name}.json`), JSON.stringify(data));
	write('journeys', Object.fromEntries(journeys));
	write('manifest', manifest);
	const plan = { groups: course(), children: childrensTrack() };
	write('course.en', plan);
	write('course.hu', hungarianCourse(plan.groups, plan.children));
	write('progress', progress(list, facts));
	write('lab', await lab(put));
	const names = namesOf(list);
	write('names.en', names);
	write('names.hu', hungarianNames(names));
	const lacking = [...missing].flatMap(([file, all]) =>
		all.size ? [`${all.size} in ${file}`] : []
	);
	if (lacking.length)
		console.warn(
			`Careful: no Hungarian for ${lacking.join(', ')}, so /hu shows those in English. \`pnpm words\` lists them`
		);

	// Old results pile up otherwise.
	const wanted = new Set([...files.map(({ key }) => key), ...journeyKeys]);
	for (const file of readdirSync(cache))
		if (!wanted.has(file.replace(/\.\w+$/, ''))) rmSync(join(cache, file));

	const sum = (pick: (one: Omit<Made, 'bytes'>) => number) =>
		([...made.values()].reduce((all, one) => all + pick(one), 0) / 1e6).toFixed(2);
	const loaded = carFiles.reduce((all, one) => all + one.bytes, 0) / 1e6;
	console.log(
		`${files.length} files (${todo.length} made anew), ${loaded.toFixed(1)} MB to load. Triangles in millions: ${sum((one) => one.triangles.ours)} ours, ${[0, 1, 2].map((level) => sum((one) => one.triangles.levels[level])).join(', ')} in the three versions. ${((performance.now() - start) / 1000).toFixed(1)} s`
	);
}
