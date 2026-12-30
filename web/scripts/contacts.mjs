/**
 * What touches what while something opens or moves, for the lab: `pnpm contacts [joint …]`, a few minutes each, since Blender measures every pose
 * (blender/cross.mjs). It writes `src/lab/contacts.json`, which is in git, with the day of each. What already touches at rest isn't in it.
 */
import { spawn } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { motions } from '../../blender/motions.mjs';
import { cross } from '../../blender/cross.mjs';
import { WAYS } from '../../blender/open.mjs';

const file = join(import.meta.dirname, '../src/lab/contacts.json');
const CABIN = [
	'front-seats',
	'middle-row',
	'rear-row',
	'console',
	'cabin-trim',
	'dashboard',
	'steering-wheel',
	'doors',
	'body-shell',
	'load-floor'
];
const WHEELS = [
	'steering-and-suspension',
	'brakes-and-wheels',
	'brake-lines',
	'body',
	'body-shell',
	'under-covers',
	'engine-mounts',
	'exhaust'
];
const ALL = {
	...WAYS,
	'steering-wheel-turn': [...WHEELS, 'steering-wheel', 'dashboard', 'pedals'],
	'front-lower-arm-swing': WHEELS,
	'rear-axle-arm-swing': [...WHEELS, 'fuel'],
	'front-seat-left-slide': CABIN,
	'front-seat-left-recline': CABIN,
	'middle-seat-left-slide': CABIN,
	'middle-seat-left-fold': CABIN,
	'third-seat-left-fold': CABIN
};
/** Doors, lids, and wheels move on both sides at once here. */
const both = (id) => id in WAYS || /-swing$/.test(id);

if (process.argv[2] === '--pose') {
	const [, , , id, at] = process.argv;
	const pose = { [id]: +at, ...(both(id) && { [`${id}@right`]: +at }) };
	console.log((await cross([...new Set(ALL[id])], { pose })).said);
	process.exit(0);
}

const asked = process.argv.slice(2);
for (const id of asked)
	if (!ALL[id]) throw new Error(`No ${id}: there's ${Object.keys(ALL).join(', ')}`);
for (const id of asked.length ? asked : Object.keys(ALL)) {
	const { min, max } = motions().get(id).limits;
	// Close together where it leaves its rest, since most happens there.
	const side = (end) => (end ? [0.15, 0.4, 0.7, 1].map((k) => +(end * k ** 1.3).toFixed(2)) : []);
	const poses = [...side(min).reverse(), 0, ...side(max)];
	const said = new Map();
	const queue = [...poses];
	const work = async () => {
		for (let at = queue.shift(); at !== undefined; at = queue.shift()) {
			const child = spawn(process.execPath, [import.meta.filename, '--pose', id, String(at)], {
				stdio: ['ignore', 'pipe', 'inherit']
			});
			let text = '';
			child.stdout.on('data', (data) => (text += data));
			await new Promise((done) => child.on('close', done));
			if (!/overlaps that/.test(text)) throw new Error(`${id} at ${at}: ${text.slice(0, 400)}`);
			said.set(at, text);
		}
	};
	await Promise.all([1, 2, 3, 4].map(work));
	const pairs = new Map();
	for (const at of poses)
		for (const line of said.get(at).split('\n')) {
			const found = line.match(
				/([\d.]+) mm {2}(.+?) \/ (.+?)(?: \[.*?\])?,? (?:near|at) \((-?\d+), (-?\d+), (-?\d+)\)/
			);
			if (!found || !+found[1]) continue;
			const [, mm, a, b, ...spot] = found;
			const names = [a, b].map((one) => one.trim().replace(/^look-/, ''));
			const key = names.join(' / ');
			const one = pairs.get(key) ?? { parts: names, seen: [] };
			pairs.set(key, one);
			one.seen.push([at, +mm, ...spot.map(Number)]);
		}
	const found = [...pairs.values()].filter(({ seen }) => !seen.some(([at]) => at === 0));
	const all = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : {};
	all[id] = {
		day: new Date().toISOString().slice(0, 10),
		poses,
		rest: pairs.size - found.length,
		found
	};
	writeFileSync(file, JSON.stringify(all, null, '\t') + '\n');
	console.log(`${id}: ${found.length} found, ${pairs.size - found.length} already at rest`);
}
