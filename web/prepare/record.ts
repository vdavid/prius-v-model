/**
 * `pnpm lab`: runs the rain and leak tests whose models changed since their last run, on this machine, and writes their results to `recorded/`,
 * which is in git. About a minute after a change, and a second without one. A test that fails keeps its last result, and the site then says
 * that it's from an older version of the model.
 */
import { spawn } from 'node:child_process';
import {
	existsSync,
	mkdirSync,
	mkdtempSync,
	readFileSync,
	readdirSync,
	rmSync,
	statSync,
	writeFileSync
} from 'node:fs';
import { availableParallelism, tmpdir, totalmem } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';
import { brotliCompress, constants, gunzipSync } from 'node:zlib';
import { fileOf, folder, indexFile, MOST, recorded, tests, type Test } from './lab-tests.ts';
import { root } from './repo.ts';

const start = performance.now();
const all = await tests();
const before = recorded();
const queue = all.filter(
	({ id, inputs, makes }) =>
		before[id]?.inputs !== inputs || !makes.every((name) => existsSync(fileOf(name)))
);
if (!queue.length) {
	console.log('Nothing changed since the last run');
	process.exit();
}
if (!existsSync(join(root, 'blender/node_modules')))
	throw new Error('The tests need `pnpm install` in blender/ first');
mkdirSync(folder, { recursive: true });

const smaller = promisify(brotliCompress);
const done: Test[] = [];
const failed: string[] = [];
const day = new Date().toLocaleDateString('sv-SE');

async function run(test: Test) {
	const out = mkdtempSync(join(tmpdir(), 'lab-'));
	try {
		const child = spawn(
			process.execPath,
			[
				'--max-old-space-size=6000',
				join(import.meta.dirname, `lab/${test.script}.mjs`),
				out,
				...test.args
			],
			{ stdio: ['ignore', 'ignore', 'pipe'] }
		);
		let said = '';
		child.stderr.on('data', (data) => (said += data));
		const code = await new Promise((close) => child.on('close', close));
		if (code) throw new Error(said.match(/^\w*Error: .+/m)?.[0] ?? said.slice(0, 300));
		const packs = await Promise.all(
			test.makes.map(async (name) => {
				const data = gunzipSync(readFileSync(join(out, `${name}.pack`)));
				const params = {
					[constants.BROTLI_PARAM_LGWIN]: constants.BROTLI_MAX_WINDOW_BITS,
					[constants.BROTLI_PARAM_SIZE_HINT]: data.length
				};
				return [name, await smaller(data, { params })] as const;
			})
		);
		for (const [name, data] of packs) writeFileSync(fileOf(name), data);
		done.push(test);
	} catch (error) {
		failed.push(`${test.id}: ${error instanceof Error ? error.message : String(error)}`);
	} finally {
		rmSync(out, { recursive: true, force: true });
	}
}
// Each may take 2 GB.
const lanes = Math.max(1, Math.min(4, availableParallelism(), Math.floor(totalmem() / 4e9)));
await Promise.all(
	Array.from({ length: lanes }, async () => {
		for (let test = queue.shift(); test; test = queue.shift()) await run(test);
	})
);

// A model that changed while its test ran has another hash by now, so its result counts as older at once.
const fresh = new Map(done.map(({ id, inputs }) => [id, { day, inputs }]));
const now = all.flatMap(({ id }) => {
	const one = fresh.get(id) ?? before[id];
	return one ? [[id, one] as const] : [];
});
writeFileSync(indexFile, JSON.stringify(Object.fromEntries(now), null, '\t') + '\n');
const known = new Set(all.flatMap(({ makes }) => makes.map(fileOf)));
let bytes = 0;
for (const name of readdirSync(folder).filter((name) => name.endsWith('.br'))) {
	const file = join(folder, name);
	if (known.has(file)) bytes += statSync(file).size;
	else rmSync(file);
}
console.log(
	`${done.length} tests run in ${((performance.now() - start) / 1000).toFixed(0)} s, all results are ${(bytes / 1e6).toFixed(2)} MB. Commit web/recorded/`
);
for (const one of failed) console.error(`Failed, so its last result stays: ${one}`);
if (bytes > MOST)
	console.error(`That's over ${MOST / 1e6} MB. Git keeps each version, so make them smaller first`);
process.exit(failed.length || bytes > MOST ? 1 : 0);
