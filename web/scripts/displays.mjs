/**
 * Puts David's photos of his car's displays beside ours: `pnpm displays`. Photos and sheet stay in the main clone's private/photos/dash-display/,
 * since they're his. Each photo is laid flat by four corners that were read off it. Needs ImageMagick.
 * `pnpm displays labels` writes what the model shows while nobody drives instead: labels/screen-speed, -display, and -clock, as the drive paints them.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { chromium } from 'playwright-core';
import { createServer } from 'vite';
import { browserPath } from './browser.mjs';

const git = execFileSync('git', ['rev-parse', '--path-format=absolute', '--git-common-dir']);
const home = join(dirname(String(git).trim()), 'private/photos/dash-display');
const labels = process.argv.includes('labels');
if (!labels && !existsSync(home)) throw new Error(`No photos in ${home}`);
const out = join(home, 'compare');
if (!labels) mkdirSync(out, { recursive: true });

/** The color display's corners in each photo, clockwise from the top left, in its own pixels. */
const FLAT = {
	energy: ['PXL_20261203_140511504', [414, 1450, 2501, 1371, 2538, 2576, 454, 2714]],
	score: ['2025-01-17_15.37.13-518', [228, 882, 1941, 803, 2010, 1785, 297, 1899]],
	sign: ['2024-10-21_14.53.49-156', [1889, 1452, 2519, 1437, 2520, 1813, 1894, 1856]],
	eco: ['PXL_20260925_132347911', [520, 990, 1458, 1015, 1436, 1540, 522, 1530]]
};
/** Which part of the instruments' plane to show, in mm from the display's middle: its left, top, width, and height. */
const GLASS = [-42, -24, 84, 48];
const LEFT = [-184, -32, 122, 62];
const RIGHT = [50, -31, 110, 62];
const FINE = 12;

function photo(which, [left, top, wide, high], name, more = []) {
	const [file, corners] = FLAT[which];
	const [x, y] = [-left, -top];
	const to = [
		[x - 42, y - 24],
		[x + 42, y - 24],
		[x + 42, y + 24],
		[x - 42, y + 24]
	];
	const pairs = to.map(
		([u, v], k) => `${corners[k * 2]},${corners[k * 2 + 1]} ${u * FINE},${v * FINE}`
	);
	// These phones' photos make it warn about their metadata, which doesn't matter.
	execFileSync(
		'magick',
		[
			join(home, `${file}.MP.jpg`),
			'-auto-orient',
			...more,
			'-virtual-pixel',
			'black',
			'-define',
			`distort:viewport=${wide * FINE}x${high * FINE}+0+0`,
			'-distort',
			'perspective',
			pairs.join('  '),
			'+repage',
			'-strip',
			join(out, `${name}.jpg`)
		],
		{ stdio: ['ignore', 'ignore', 'ignore'] }
	);
}

const server = await createServer({ logLevel: 'error', server: { port: 0 } });
await server.listen();
const site = server.resolvedUrls.local[0];
const browser = await chromium.launch({ executablePath: browserPath() });
const page = await browser.newPage();
page.on('pageerror', (error) => console.error(error));
await page.goto(`${site}credits`);

const minutes = [9.8, 8.1, 7.4, 6.2, 7.0, 5.8, 6.6, 5.1, 4.4, 3.9, 4].map((now, k) => ({
	liters: now / 100,
	meters: 1000,
	back: Math.max(0, 5 - k) * 0.031
}));
const usual = {
	page: 2,
	state: 'standing',
	engine: false,
	power: 0,
	charge: 0.52,
	average: 5.6,
	now: 5,
	line: 'odo',
	odometer: 379631,
	trip: 0,
	minutes,
	speed: 40,
	range: 520,
	eco: [5, 3, 2],
	score: 70,
	limit: 80,
	kmh: 0,
	backward: false,
	low: false,
	lights: true,
	burnt: 0,
	// It's on in his photos.
	flat: true
};
/** What each photo shows, and the same from us. */
const SHOWS = [
	{ name: 'energy', of: ['energy', GLASS], set: { page: 0 }, part: 'middle' },
	{
		name: 'energy-both',
		set: { page: 0, state: 'both', charge: 0.6 },
		part: 'middle',
		note: 'No photo has arrows. Shapes and places are from the owner’s manual, color and motion are guessed.'
	},
	{
		name: 'score',
		of: ['score', GLASS],
		set: { engine: true, odometer: 360002, average: 9.4, limit: 0 },
		part: 'middle'
	},
	{
		name: 'score-sign',
		of: ['sign', GLASS],
		set: {
			eco: [5, 3, 0],
			score: 73,
			odometer: 357197,
			average: 3.5,
			limit: 30,
			kmh: 35,
			charge: 0.63,
			power: 14
		},
		part: 'middle'
	},
	{
		name: 'score-charging',
		of: ['eco', GLASS],
		set: {
			eco: [5, 2, 0],
			score: 70,
			odometer: 377484,
			average: 6.1,
			limit: 0,
			power: -0.6,
			charge: 0.58
		},
		part: 'middle'
	},
	{
		name: 'indicator',
		set: { page: 1, power: 10 },
		part: 'middle',
		note: 'No photo of David’s car. From a Japanese dealer’s picture and the manual.'
	},
	{
		name: 'minutes',
		set: { page: 3 },
		part: 'middle',
		note: 'No photo. From the manual, which is gray: the colors are guessed.'
	},
	{
		name: 'range',
		set: { page: 4 },
		part: 'middle',
		note: 'No photo. From the manual, which is gray: the colors are guessed.'
	},
	{ name: 'left', of: ['sign', LEFT, ['-level', '0,70%']], set: { kmh: 35 }, part: 'speed' },
	{ name: 'right', of: ['eco', RIGHT], set: { lights: false }, part: 'clock' },
	{
		name: 'left-back',
		set: { kmh: 6, backward: true, burnt: 16 },
		part: 'speed',
		note: 'R is orange in the photo of 2024-04-30, 21:50, which shows it at too much of a slant to lay flat.'
	}
];
/** What the model's still displays show: a car that's ready and stands. */
const STILL = [
	{ name: 'screen-speed', set: {}, part: 'speed' },
	{ name: 'screen-display', set: { page: 0 }, part: 'middle' },
	{ name: 'screen-clock', set: { flat: false }, part: 'clock' }
];
const cells = [];
for (const { name, of, set, part, note } of labels ? STILL : SHOWS) {
	if (of) photo(of[0], of[1], `${name}-photo`, of[2]);
	const data = await page.evaluate(
		async ([looks, which, whole]) => {
			const { Screens } = await import('/src/drive/view/screens.ts');
			const { CanvasTexture, Mesh, MeshStandardMaterial, PlaneGeometry } =
				await import('/scripts/three.mjs');
			if (!window.lettered) {
				const face = new FontFace('Open Sans', 'url(/src/fonts/OpenSans.woff2)');
				document.fonts.add(await face.load());
				window.lettered = true;
			}
			const sheets = {};
			const sheetOf = (label) =>
				(sheets[label] ??= new Mesh(
					new PlaneGeometry(0.11, 0.062),
					new MeshStandardMaterial({
						map: new CanvasTexture(document.createElement('canvas'))
					})
				));
			const screens = new Screens({ sheetOf, labelOf: (label) => sheetOf(label).material });
			screens.show(() => looks, 100.2, true, false);
			const name = { middle: 'screen-display', speed: 'screen-speed', clock: 'screen-clock' }[
				which
			];
			const from = sheets[name].material.map.image;
			if (whole) return from.toDataURL('image/webp', 0.92);
			if (which !== 'middle') return from.toDataURL('image/png');
			const glass = document.createElement('canvas');
			[glass.width, glass.height] = [84 * 12, 48 * 12];
			glass.getContext('2d').drawImage(from, -48, -48);
			return glass.toDataURL('image/png');
		},
		[{ ...usual, ...set }, part, labels]
	);
	if (labels) {
		const file = join(import.meta.dirname, '../../labels', `${name}.svg`);
		const was = readFileSync(file, 'utf8');
		const [wide, high] = { middle: [92, 56], speed: [122, 62], clock: [110, 62] }[part];
		const about = was.match(/<metadata>[\s\S]*?<\/metadata>/)[0];
		writeFileSync(
			file,
			`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${wide} ${high}">\n\t${about}\n\t<image width="${wide}" height="${high}" href="${data}"/>\n</svg>\n`
		);
		continue;
	}
	const ours = Buffer.from(data.split(',')[1], 'base64');
	writeFileSync(join(out, `${name}.png`), ours);
	cells.push({ name, note, photo: Boolean(of) });
}
if (labels) {
	await browser.close();
	await server.close();
	process.exit();
}
const picture = (path, type) =>
	`data:image/${type};base64,${execFileSync('base64', ['-i', join(out, path)], { maxBuffer: 1e9 })
		.toString()
		.replace(/\s/g, '')}`;
await page.setViewportSize({ width: 1560, height: 900 });
await page.setContent(
	`<style>body{margin:24px;background:#0b0d10;color:#f3f5f6;font:16px system-ui;display:grid;grid-template-columns:1fr 1fr;gap:10px 24px}
	h2{grid-column:1/-1;margin:14px 0 0;font-size:18px}img{width:100%;display:block}p{align-self:center;color:#a1aab2}b{grid-column:auto;color:#a1aab2}</style>
	<b>David’s car</b><b>Ours</b>` +
		cells
			.map(
				({ name, note, photo }) =>
					`<h2>${name}</h2>${photo ? `<img src="${picture(`${name}-photo.jpg`, 'jpeg')}">` : `<p>${note}</p>`}<img src="${picture(`${name}.png`, 'png')}">`
			)
			.join('')
);
await page.screenshot({ path: join(out, 'sheet.jpg'), type: 'jpeg', quality: 86, fullPage: true });
await browser.close();
await server.close();
console.log(join(out, 'sheet.jpg'));
