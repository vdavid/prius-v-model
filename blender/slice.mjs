/**
 * A cut through the car as a drawing, with every part's name: to find room for something new, or to see what lies in what.
 *
 *   node blender/slice.mjs x=0 --with dashboard,climate-cabin,body-shell --from 700,400 --to 1200,1150        # seen from the car's left: front on the right
 *   node blender/slice.mjs y=780 --with climate-cabin --from -500,850 --to 200,1200                          # from above: x across, front on top
 *   node blender/slice.mjs z=1000 …                                                                          # from the rear: the car's right on the right
 *
 * In the car's millimeters, with a grid of 100. `--from` and `--to` are two corners of the piece to show: (z, y), (x, z), or (x, y).
 * `--pose '{"joint": 30}'` moves joints, and what follows. It writes `.out/slice.png`.
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { scene } from './scene.mjs';

const args = process.argv.slice(2);
const given = (flag) => (args.includes(flag) ? args[args.indexOf(flag) + 1] : undefined);
const [axis, at] = args[0].split('=');
const cut = 'xyz'.indexOf(axis), depth = Number(at);
const [across, up] = { x: [2, 1], y: [0, 2], z: [0, 1] }[axis];
const [a0, b0] = (given('--from') ?? '-2300,0').split(',').map(Number), [a1, b1] = (given('--to') ?? '2300,1700').split(',').map(Number);
const flip = axis === 'z' || axis === 'y' ? -1 : 1;
const scale = Number(given('--scale') ?? Math.min(3, 1500 / Math.max(a1 - a0, b1 - b0)));
const wide = (a1 - a0) * scale, high = (b1 - b0) * scale;
const px = (a) => (flip > 0 ? a - a0 : a1 - a) * scale, py = (b) => (b1 - b) * scale;
const pieces = (await scene(given('--with').split(','))).parts(JSON.parse(given('--pose') ?? '{}'));
const hue = (name) => [...name].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 360, 7);
const out = [], labels = [];
for (const { name, points, index: faces } of pieces) {
	const lines = [];
	for (let i = 0; i < faces.length; i += 3) {
		const p = [0, 1, 2].map((k) => points.subarray(faces[i + k] * 3, faces[i + k] * 3 + 3));
		const hits = [];
		for (let k = 0; k < 3; k++) {
			const [s, e] = [p[k], p[(k + 1) % 3]];
			if (s[cut] > depth === e[cut] > depth) continue;
			const t = (depth - s[cut]) / (e[cut] - s[cut]);
			hits.push([s[across] + (e[across] - s[across]) * t, s[up] + (e[up] - s[up]) * t]);
		}
		if (hits.length === 2 && hits.some(([a, b]) => a > a0 && a < a1 && b > b0 && b < b1)) lines.push(hits);
	}
	if (!lines.length) continue;
	const color = `hsl(${hue(name)},75%,32%)`;
	out.push(`<path d="${lines.map(([[a, b], [c, d]]) => `M${px(a).toFixed(1)} ${py(b).toFixed(1)}L${px(c).toFixed(1)} ${py(d).toFixed(1)}`).join('')}" stroke="${color}" stroke-width="1.4" fill="none"/>`);
	const mid = lines.flat().reduce((s, [a, b]) => [s[0] + a, s[1] + b], [0, 0]).map((v) => v / lines.length / 2);
	labels.push(`<text x="${Math.min(Math.max(px(mid[0]), 40), wide - 40)}" y="${Math.min(Math.max(py(mid[1]), 12), high - 4)}" fill="${color}" font-size="11" text-anchor="middle">${name}</text>`);
}
const grid = [];
for (let a = Math.ceil(a0 / 100) * 100; a <= a1; a += 100) grid.push(`<path d="M${px(a)} 0V${high}" stroke="#ccc"/><text x="${px(a) + 2}" y="${high - 3}" font-size="11" fill="#777">${a}</text>`);
for (let b = Math.ceil(b0 / 100) * 100; b <= b1; b += 100) grid.push(`<path d="M0 ${py(b)}H${wide}" stroke="#ccc"/><text x="2" y="${py(b) - 2}" font-size="11" fill="#777">${b}</text>`);
const folder = join(import.meta.dirname, '.out');
mkdirSync(folder, { recursive: true });
const file = join(folder, given('--name') ?? 'slice');
writeFileSync(`${file}.svg`, `<svg xmlns="http://www.w3.org/2000/svg" width="${wide}" height="${high}" font-family="Helvetica"><rect width="100%" height="100%" fill="#fff"/>${grid.join('')}${out.join('')}${labels.join('')}</svg>`);
try {
	execFileSync('rsvg-convert', ['-o', `${file}.png`, `${file}.svg`]);
} catch {
	const { chromium } = await import('playwright');
	const browser = await chromium.launch();
	const page = await browser.newPage({ viewport: { width: Math.ceil(wide), height: Math.ceil(high) } });
	await page.goto(`file://${file}.svg`);
	await page.screenshot({ path: `${file}.png` });
	await browser.close();
}
console.log(`${file}.png`);
