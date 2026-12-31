/**
 * Draws the course's pictures from the model as it is now, into `public/course/`: one per unit, and those of the children's track.
 * `pnpm course-pictures`, or only some: `pnpm course-pictures u4 u12`. After a model that they show changed a lot. Git keeps every version,
 * so not for each small change. Needs cwebp. `all.jpg` in `.shots/course/` has them side by side.
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright-core';
import { createServer } from 'vite';
import { browserPath } from './browser.mjs';

const CORNER = ['brakes-and-wheels', 'steering-and-suspension'];
const OFF = ['wheel', 'tire', 'cover'];
/**
 * `files` load alone (none: the whole car). `box`: the part or layer that fills the picture, seen `from` that direction, `far` times as far.
 * `at` and `eye` instead say it in meters. `off`: nodes whose names have one of these in them.
 */
const PICTURES = {
	car: { eye: [4.3, 1.5, 5.4], at: [0, 0.68, 0.05], size: [1300, 780] },
	u1: {
		files: [
			'engine-core',
			'engine-outside',
			'transaxle',
			'inverter',
			'hybrid-battery',
			'battery-12v',
			'fuel',
			'floor-cable',
			...CORNER
		],
		eye: [3.5, 2.3, 3.0],
		at: [0, 0.3, -0.05],
		off: ['steering-column', 'steering-wheel']
	},
	u2: { gears: true },
	u3: {
		files: ['hybrid-battery'],
		layer: 'battery',
		from: [1.2, 0.75, 1.3],
		far: 0.62,
		off: ['case-', 'plug-cover']
	},
	u4: {
		files: CORNER,
		part: 'front-brake-disc',
		from: [1.6, 0.35, 0.75],
		far: 0.92,
		layers: ['brakes'],
		off: [...OFF, 'rear-', '@right']
	},
	u5: {
		files: CORNER,
		eye: [1.5, 1.5, 4.1],
		at: [0, 0.42, 1.3],
		joints: { 'steering-wheel-turn': 420 },
		off: ['rear-']
	},
	u6: { eye: [0.75, 2.1, 3.2], at: [0, 0.78, 1.6], joints: { 'hood-turn': 66 } },
	u7: {
		files: ['engine-core', 'spark-plug-area'],
		eye: [-1.35, 0.95, 2.05],
		at: [-0.1, 0.58, 1.5],
		cut: { axis: 'x', at: -0.27, side: -1 },
		joints: { 'crankshaft-turn': 300 },
		off: ['cowl', 'wiper']
	},
	u8: {
		files: ['cooling', 'inverter', 'climate-cabin', 'climate-bay', 'exhaust'],
		eye: [2.0, 1.7, 3.5],
		at: [0, 0.6, 1.35]
	},
	u9: { eye: [7.6, 0.95, 0.1], at: [0, 0.72, 0] },
	u10: { files: ['exhaust', 'fuel', 'intake'], eye: [2.7, 1.7, 1.9], at: [0, 0.3, -0.25] },
	u11: {
		files: ['climate-cabin', 'climate-ducts'],
		layer: 'climate',
		from: [-1, 0.6, -1.2],
		far: 0.5
	},
	u12: {
		files: ['doors', 'glass'],
		layers: ['doors', 'glass'],
		eye: [-1.2, 1.1, 0.9],
		at: [0.75, 0.78, 0.3],
		off: ['lining', 'windshield', 'right']
	},
	u13: {
		files: ['front-seats', 'middle-row', 'rear-row'],
		eye: [2.6, 2.1, 2.3],
		at: [0, 0.65, -0.55]
	},
	u14: {
		files: ['wiring', 'computers', 'bay-electrics-and-fluids', 'sensors'],
		eye: [3.7, 2.2, 3.6],
		at: [0, 0.6, 0.2]
	},
	u15: { files: ['transaxle'], part: 'transaxle-case', from: [1.2, 0.4, 0.9], far: 0.72 },
	tire: {
		files: CORNER,
		eye: [1.3, 0.62, 2.15],
		at: [0.8, 0.42, 1.5],
		season: 'winter',
		layers: ['brakes'],
		off: ['rear-', '@right']
	},
	brake: {
		files: CORNER,
		part: 'front-brake-disc',
		from: [1.6, 0.25, 0.45],
		far: 0.92,
		layers: ['brakes'],
		off: [...OFF, 'rear-', '@right']
	},
	turned: {
		files: CORNER,
		eye: [0.3, 2.4, 3.2],
		at: [0, 0.35, 1.38],
		joints: { 'steering-wheel-turn': 480 },
		off: ['rear-']
	},
	latch: { files: ['doors'], part: 'front-door-lock', from: [0.5, 0.2, -1.1], far: 1.5 },
	belt: {
		files: ['front-seats'],
		eye: [0.55, 1.25, 1.6],
		at: [0.36, 0.72, -0.05],
		joints: { 'front-belt-left-pull': 100 }
	},
	engine: {
		files: ['engine-core', 'engine-outside', 'transaxle', 'intake', 'spark-plug-area'],
		eye: [1.1, 1.15, 2.9],
		at: [0.02, 0.53, 1.5],
		off: ['cowl', 'wiper']
	},
	wheel: {
		files: CORNER,
		eye: [2.2, 0.42, 1.62],
		at: [0.8, 0.33, 1.39],
		season: 'winter',
		layers: ['brakes'],
		off: ['rear-', '@right']
	},
	spokes: {
		files: CORNER,
		eye: [1.38, 0.5, 1.72],
		at: [0.8, 0.36, 1.46],
		season: 'winter',
		layers: ['brakes'],
		off: ['rear-', '@right']
	},
	pedals: { files: ['pedals'], part: 'brake-pedal-pad', from: [0.15, 0.55, -1], far: 3.6 }
};
/** The first stops of the lessons' journeys, which stand there until the car has loaded: beside the words, and above them on a phone. */
for (const [name, lesson] of [
	['egr', '/src/course/egr/en.ts'],
	['generator', '/src/course/generator/en.ts']
]) {
	PICTURES[name] = { lesson, size: [980, 780] };
	PICTURES[`${name}-tall`] = { lesson, size: [390, 422] };
}
const out = join(import.meta.dirname, '../public/course');
const raw = join(import.meta.dirname, '../.shots/course');
for (const one of [out, raw]) mkdirSync(one, { recursive: true });

const server = await createServer({ logLevel: 'error', server: { port: 0 } });
await server.listen();
const site = server.resolvedUrls.local[0];
const browser = await chromium.launch({
	executablePath: browserPath(),
	args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist']
});
const page = await browser.newPage({ deviceScaleFactor: 2, reducedMotion: 'reduce' });
page.on('pageerror', (error) => console.error(String(error)));
await page.goto(`${site}credits`);
await page.waitForSelector('main h1');

const wanted = process.argv.slice(2);
for (const [name, one] of Object.entries(PICTURES)) {
	if (wanted.length && !wanted.includes(name)) continue;
	const [width, height] = one.size ?? [640, 400];
	await page.setViewportSize({ width, height });
	await page.evaluate(
		async ({ one, width, height }) => {
			document.body.innerHTML = `<canvas style="position:fixed;inset:0;width:${width}px;height:${height}px"></canvas>`;
			const canvas = document.querySelector('canvas');
			if (one.gears) {
				const { GearScene } = await import('/src/car/gears.ts');
				const manifest = (await import('/src/generated/manifest.json')).default;
				canvas.style.cssText = `position:fixed;top:0;left:${(width - height) / 2}px;width:${height}px;height:${height}px`;
				await new Promise((done, fail) => {
					window.stage = new GearScene(canvas, manifest, done, fail);
				});
				window.stage.setSize(height);
				return;
			}
			if (one.lesson) {
				const { JourneyScene } = await import('/src/course/journey/scene.ts');
				const files = (await import('/src/generated/journeys.json')).default;
				const { steps } = (await import(one.lesson)).default;
				const { journey } = steps.flatMap(({ blocks }) => blocks).find((block) => block.journey);
				window.stage = new JourneyScene(canvas, true);
				await window.stage.load(files[journey.map]);
				window.stage.go(journey.stops[0]);
				window.stage.setSize(width, height);
				return;
			}
			const { Stage } = await import('/src/lab/stage.ts');
			const look = { from: one.eye ?? [3, 2, 3], at: one.at ?? [0, 0.5, 0] };
			const stage = await new Promise((done, fail) => {
				const made = new Stage(
					canvas,
					look,
					{ onload: (share) => share === 1 && done(made), onfail: () => fail(new Error('No car')) },
					one.files
				);
			});
			window.stage = stage;
			stage.car.setSeason(one.season ?? 'summer');
			stage.setSize(width, height);
			stage.show(one.layers);
			stage.pose(one.joints ?? {}, true);
			stage.cut(one.cut);
			const off = [];
			for (const node of stage.car.names())
				if (one.off?.some((bit) => node.includes(bit))) off.push(node);
			stage.car.setOff(off);
			const { Vector3 } = await import('/node_modules/three/build/three.module.js');
			const from = one.from && new Vector3(...one.from).normalize();
			const box = one.part
				? stage.car.boxOf(one.part, from.clone().multiplyScalar(5))
				: one.layer && stage.car.boxOfLayer(one.layer);
			if (box) {
				const at = box.getCenter(new Vector3());
				const far = (box.getSize(new Vector3()).length() / 2 / Math.sin(Math.PI / 12)) * one.far;
				stage.go({ at: at.toArray(), from: at.clone().addScaledVector(from, far).toArray() });
			}
		},
		{ one, width, height }
	);
	await page.waitForTimeout(700);
	const png = join(raw, `${name}.png`);
	await page.screenshot({ path: png });
	const webp = join(out, `${name}.webp`);
	execFileSync('cwebp', ['-quiet', '-q', '76', png, '-o', webp]);
	console.log(`${name}: ${Math.round(statSync(webp).size / 1000)} kB`);
	await page.evaluate(() => window.stage.dispose());
}
const sheet = Object.keys(PICTURES).filter((name) => name !== 'car' && !PICTURES[name].lesson);
await page.setViewportSize({ width: 1500, height: 1000 });
await page.setContent(
	`<body style="margin:0;background:#333;color:#fff;font:14px sans-serif;display:grid;grid-template-columns:repeat(5,1fr);gap:6px">${sheet
		.map((name) => `<div>${name}<img width="100%" src="${site}course/${name}.webp"></div>`)
		.join('')}`
);
await page.waitForTimeout(800);
await page.screenshot({ path: join(raw, 'all.jpg'), type: 'jpeg', quality: 85, fullPage: true });
await browser.close();
await server.close();
process.exit(0);
