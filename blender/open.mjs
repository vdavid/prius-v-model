/**
 * Opens a door, window, hood, or tailgate through its whole travel, and lists what runs through what on the way, with all the car's insides:
 *
 *   node blender/open.mjs                          # all of them, a line per pair (about four minutes)
 *   node blender/open.mjs tailgate-turn            # one of them. --steps 12 for more places on the way
 *   node blender/open.mjs front-door-turn --with front-door-window-turn=15.48    # with something else moved too
 *
 * Both sides are looked at. It prints each pair once, where it's deepest, and from which step to which it lasts: `at rest` ones are cross.mjs's
 * business and left out. sweep.py finds open sheets that cut each other, but only knows what hangs on the body. This one takes finished files.
 * Ends with 1 when something is found.
 */
import { availableParallelism } from 'node:os';
import { spawn } from 'node:child_process';
import { cross } from './cross.mjs';
import { motions } from './motions.mjs';

const OUTSIDE = ['body', 'body-shell', 'outside-fittings', 'door-mirrors', 'glass', 'lamps', 'small-lamps', 'license-plates', 'door-labels'];
const CABIN = ['doors', 'cabin-trim', 'middle-row', 'front-seats', 'dashboard', 'climate-cabin'];
const REAR = ['tailgate', 'rear-wiper', 'washer-lines', 'cabin-trim', 'load-floor', 'rear-row', 'sensors', 'wiring'];
const BAY = ['spark-plug-area', 'cooling', 'intake', 'inverter', 'bay-electrics-and-fluids', 'battery-12v', 'washer-lines', 'steering-and-suspension', 'engine-outside', 'glass'];
/** What to open, what's near it, and which parts have to be one of a pair. */
export const WAYS = {
	'front-door-turn': [...OUTSIDE, ...CABIN, 'sensors', 'wiring'],
	'rear-door-turn': [...OUTSIDE, ...CABIN, 'sensors', 'wiring'],
	'front-door-window-turn': [...OUTSIDE, ...CABIN, 'wiring'],
	'rear-door-window-turn': [...OUTSIDE, ...CABIN, 'wiring'],
	'hood-turn': [...OUTSIDE, ...BAY],
	'tailgate-turn': [...OUTSIDE, ...REAR],
	'fuel-lid-turn': ['body', 'body-shell', 'outside-fittings', 'fuel'],
};

const given = process.argv.slice(2);
const after = (flag, or) => (given.includes(flag) ? given[given.indexOf(flag) + 1] : or);

if (given[0] === '--one') {
	const [, id, pose] = given;
	const { said } = await cross([...new Set(WAYS[id])], { pose: JSON.parse(pose) });
	console.log(said);
} else if (import.meta.filename === process.argv[1]) {
	const steps = +after('--steps', 7);
	const extra = Object.fromEntries((after('--with', '') || '').split(',').filter(Boolean).map((one) => one.split('=')).map(([id, at]) => [id, +at]));
	const asked = given.filter((one) => WAYS[one]);
	const jobs = (asked.length ? asked : Object.keys(WAYS)).flatMap((id) => {
		const { limits } = motions().get(id);
		// Small angles first: a door hits its neighbor in the first few degrees.
		return Array.from({ length: steps + 1 }, (_, k) => ({ id, k, at: +(limits.max * (k / steps) ** 1.5).toFixed(2), said: '' }));
	});
	const queue = [...jobs];
	const work = async () => {
		for (let job = queue.shift(); job; job = queue.shift()) {
			const pose = { ...extra, [job.id]: job.at, [`${job.id}@right`]: job.at };
			const child = spawn(process.execPath, [import.meta.filename, '--one', job.id, JSON.stringify(pose)], { stdio: ['ignore', 'pipe', 'inherit'] });
			child.stdout.on('data', (data) => { job.said += data; });
			await new Promise((done) => child.on('close', done));
			if (!/overlaps that/.test(job.said)) throw new Error(`${job.id} at ${job.at}: ${job.said.slice(0, 500)}`);
		}
	};
	await Promise.all(Array.from({ length: Math.min(4, Math.ceil(availableParallelism() / 2)) }, work));
	let all = 0;
	for (const id of new Set(jobs.map((job) => job.id))) {
		const mine = jobs.filter((job) => job.id === id);
		const pairs = new Map();
		for (const { k, at, said } of mine) for (const line of said.split('\n').filter((one) => / mm  /.test(one))) {
			const depth = parseFloat(line.match(/([\d.]+) mm  /)[1]);
			const text = line.slice(line.indexOf(' mm  ') + 5).trim();
			const key = text.replace(/\[.*|\(.*|,? (near|at) .*/, '').trim();
			const one = pairs.get(key) ?? { depth: 0, from: at, rest: false };
			pairs.set(key, one);
			if (k === 0) one.rest = true;
			one.to = at;
			if (!depth) { pairs.delete(key); continue; }
			if (depth > one.depth) Object.assign(one, { depth, at, text });
		}
		const found = [...pairs.values()].filter((one) => !one.rest).sort((a, b) => b.depth - a.depth);
		all += found.length;
		console.log(`${id}, 0 to ${mine.at(-1).at} in ${steps} steps: ${found.length || 'nothing'} found${pairs.size - found.length ? `, ${pairs.size - found.length} more already at rest` : ''}`);
		for (const { depth, at, from, to, text } of found) console.log(`  ${depth.toFixed(1).padStart(6)} mm at ${at} (${from} to ${to})  ${text}`);
	}
	process.exit(all ? 1 : 0);
}
