/**
 * Drives for a long time in about a minute, in the built site: fast with much traffic, the police close by, both hours, both views, and slowly in the
 * other lane, where a crowd once came up behind. `pnpm build && pnpm soak`. Every few rounds it says how long a frame takes and what's there, and it
 * fails when any of that grows with the time one drives. `SITE=https://prius.veszelovszki.com pnpm soak` drives the live one.
 */
import { chromium } from 'playwright-core';
import { preview } from 'vite';
import { browserPath } from './browser.mjs';

const server = process.env.SITE
	? undefined
	: await preview({ logLevel: 'error', preview: { strictPort: false } });
const site = process.env.SITE ?? server.resolvedUrls.local[0].replace(/\/$/, '');
const browser = await chromium.launch({
	executablePath: browserPath(),
	args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist']
});
const page = await browser.newPage({ viewport: { width: 1440, height: 860 } });
const problems = [];
page.on('pageerror', (error) => problems.push(String(error)));
await page.goto(`${site}/drive`);
await page.waitForSelector('.card .pill', { timeout: 120000 });

/** Drives on for that long in one of these ways, and tells what's there then. */
const round = (how) =>
	page.evaluate((way) => {
		const { drive } = window;
		if (way.view) drive.look();
		if (way.start) {
			if (way.trip) drive.begin(true);
			else drive.again(way.seed);
			drive.auto(true, way.most ?? 125, 2);
		}
		if (way.police) drive.follow('police', 14);
		if (way.lane) {
			// Slowly along the wrong side.
			drive.auto(false);
			const { s } = drive.where();
			for (let k = 0; k < way.seconds * 2; k++) {
				drive.put(Math.max(s, 900) + k * 4, drive.laneAt(900), 8);
				drive.run(0.5, { gas: 0.1, brake: 0, steer: 0 });
				if (drive.where().things.length > 300) break;
			}
		} else {
			for (let k = 0; k < way.seconds; k += 5) {
				if (drive.stage() === 'waits') (drive.pickUp(), drive.goHome());
				if (drive.run(5).phase === 'over') drive.stage() ? drive.goOn() : drive.again(way.seed + k);
			}
		}
		const { middle, move, show, draw, calls, triangles } = drive.measure(3);
		return {
			frame: middle,
			move,
			show,
			draw,
			calls,
			triangles,
			things: drive.where().things.length,
			...drive.counts?.()
		};
	}, how);

const free = { start: true, seed: 5, seconds: 60 };
const ways = [
	['free, from behind', free],
	['free, police', { seconds: 60, seed: 6, police: true }],
	['free, from the seat', { seconds: 60, seed: 7, view: true }],
	['free, seat, police', { seconds: 60, seed: 8, police: true }],
	['there, from the seat', { start: true, trip: true, seconds: 90 }],
	['there and back', { seconds: 270 }],
	['back, from behind', { seconds: 90, view: true }],
	['there again', { start: true, trip: true, seconds: 60 }],
	['slow, in the other lane', { seconds: 40, lane: true }],
	['free again, police', { ...free, police: true }],
	['free, a new road', { ...free, seed: 11 }],
	['the first road again', free]
];
const rows = [];
for (const [name, how] of ways) {
	const row = await round(how);
	rows.push(row);
	console.log(`${name.padEnd(26)}${JSON.stringify(row)}`);
	if (row.things > 60) problems.push(`${name}: ${row.things} others on the road`);
	if (row.frame > 60) problems.push(`${name}: a frame takes ${row.frame} ms`);
}
const [first, last] = [rows[0], rows.at(-1)];
for (const what of ['textures', 'geometries', 'programs', 'objects'])
	if (last[what] > first[what] * 1.35 + 40)
		problems.push(`${what} grew from ${first[what]} to ${last[what]}`);
if (new Set(rows.map(({ lights }) => lights)).size > 1)
	problems.push('The number of lights changes');

await browser.close();
await server?.close();
console.log(problems.length ? problems.join('\n') : 'Nothing grows.');
process.exit(problems.length ? 1 : 0);
