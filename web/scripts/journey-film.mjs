/**
 * The opening of the EGR's film: from the whole car under the hood and to the EGR, drawn by the lesson's own journey (`src/course/journey/`), into
 * `blender/.out/films/egr-opening.mp4` and `egr-hu-opening.mp4`. `node blender/egr-film.mjs` makes the rest and joins them.
 *
 *   node web/scripts/journey-film.mjs             # about two minutes
 *   node web/scripts/journey-film.mjs --look 9.5  # one picture, at that second
 *
 * The page's clock is ours, so each picture is where it has to be, however long it takes to draw. Someone has to judge the motion by eye.
 */
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright-core';
import { createServer } from 'vite';
import { browserPath } from './browser.mjs';

const [WIDE, HIGH, FPS] = [1920, 1080, 30];
const root = join(import.meta.dirname, '..');
const out = join(root, '../blender/.out/films');
mkdirSync(out, { recursive: true });
/** When each begins, which stop of the journey it shows, or a look of its own, and what it says. */
const SCENES = [
	{
		at: 0,
		look: { from: [4.4, 1.5, 5.6], at: [0, 0.68, 0.1] },
		rest: 'solid',
		show: {},
		en: ['Where’s the EGR in a Prius?', 'In front, under the hood'],
		hu: ['Hol van az EGR a Priusban?', 'Elöl, a motorháztető alatt']
	},
	{
		at: 3.2,
		stop: 1,
		en: ['Open the hood', 'From here, you can hardly see any of it'],
		hu: ['Nyisd fel a motorháztetőt', 'Innen szinte semmi se látszik belőle']
	},
	{
		at: 7.2,
		stop: 2,
		en: ['It hides behind the engine cover', 'Violet: at the engine’s end, beside the inverter'],
		hu: ['A burkolat mögött bújik meg', 'Lila: a motor végénél, az inverter mellett']
	},
	{
		at: 11,
		stop: 5,
		show: { 'air-box': 'ghost' },
		streams: ['air', 'out', 'egr', 'shared'],
		en: [
			'It links the exhaust with the intake',
			'Blue: air goes in at the front. Orange: burned gas leaves at the back, and a little goes back in'
		],
		hu: [
			'A kipufogót köti össze a szívósorral',
			'Kék: elöl bejön a levegő. Narancs: hátul kimegy az elégett gáz, és egy kis része visszamegy'
		]
	}
];
const LONG = 17;

const server = await createServer({ root, logLevel: 'error', server: { port: 0 } });
await server.listen();
const browser = await chromium.launch({
	executablePath: browserPath(),
	args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist']
});
const page = await browser.newPage({ viewport: { width: WIDE, height: HIGH } });
page.on('pageerror', (error) => console.error(String(error)));
await page.goto(`${server.resolvedUrls.local[0]}credits`);
await page.waitForSelector('main h1');
await page.evaluate(
	async ({ SCENES, WIDE, HIGH }) => {
		document.body.innerHTML = `<canvas style="position:fixed;inset:0;width:${WIDE}px;height:${HIGH}px"></canvas>`;
		const canvas = document.querySelector('canvas');
		// From here on, time passes only when we say so.
		let [now, line] = [1000, []];
		performance.now = () => now;
		window.requestAnimationFrame = (call) => line.push(call);
		window.cancelAnimationFrame = () => {};
		const { JourneyScene } = await import('/src/course/journey/scene.ts');
		const files = (await import('/src/generated/journeys.json')).default;
		const { steps } = (await import('/src/course/egr/en.ts')).default;
		const { journey } = steps.flatMap(({ blocks }) => blocks).find((block) => block.journey);
		const scene = new JourneyScene(canvas, false);
		scene.flight = 2600;
		for (const [id, stream] of Object.entries(journey.streams)) scene.addStream(id, stream);
		await scene.load(files[journey.map]);
		const flat = Object.assign(document.createElement('canvas'), { width: WIDE, height: HIGH });
		const pen = flat.getContext('2d');
		const print = (text, y, size, color, weight) => {
			pen.font = `${weight} ${size}px system-ui`;
			pen.fillStyle = color;
			pen.fillText(text, 64, y);
		};
		const step = (ms) => {
			now += ms;
			const calls = line;
			line = [];
			for (const call of calls) call(now);
		};
		let on = -1;
		window.frame = (time) => {
			const next = SCENES.findLastIndex(({ at }) => at <= time);
			if (next !== on) {
				on = next;
				const { stop, at, en, hu, show, ...own } = SCENES[on];
				const from = stop === undefined ? {} : journey.stops[stop];
				scene.go({ ...from, ...own, show: { ...from.show, ...show } });
				if (!on) scene.setSize(WIDE, HIGH);
			}
			// A little life while the camera rests.
			if (time - SCENES[on].at > 2.7 || !on) scene.orbit(on === 3 ? -0.05 : 0.07, 0);
			// Two short steps a picture: a long one looks like a slow device to the scene.
			step(1000 / 60);
			step(1000 / 60);
			scene.setSize(WIDE, HIGH);
			const fade = Math.min((time - SCENES[on].at) / 0.4, 1);
			return ['en', 'hu'].map((lang) => {
				pen.globalAlpha = 1;
				pen.drawImage(canvas, 0, 0, WIDE, HIGH);
				const dark = pen.createLinearGradient(0, 0, 0, 230);
				dark.addColorStop(0, 'rgba(8,12,16,.8)');
				dark.addColorStop(1, 'rgba(8,12,16,0)');
				pen.fillStyle = dark;
				pen.fillRect(0, 0, WIDE, 230);
				pen.globalAlpha = fade;
				print(SCENES[on][lang][0], 98, 52, '#ffffff', 700);
				print(SCENES[on][lang][1], 160, 38, '#dbe2e8', 500);
				return flat.toDataURL('image/jpeg', 0.95).slice(23);
			});
		};
	},
	{ SCENES, WIDE, HIGH }
);

const look = process.argv[2] === '--look' ? +process.argv[3] : undefined;
const names = ['egr', 'egr-hu'].map((name) => join(out, `${name}-opening.mp4`));
const makers =
	look === undefined
		? names.map((file) =>
				spawn(
					'ffmpeg',
					`-y -loglevel error -f image2pipe -framerate ${FPS} -c:v mjpeg -i - -c:v libx264 -threads 4 -preset medium -crf 16 -pix_fmt yuv420p`
						.split(' ')
						.concat(file),
					{ stdio: ['pipe', 'inherit', 'inherit'] }
				)
			)
		: [];
for (let k = 0; k < (look ?? LONG) * FPS; k++) {
	const pictures = await page.evaluate((time) => window.frame(time), k / FPS);
	for (const [n, data] of pictures.entries()) {
		const bytes = Buffer.from(data, 'base64');
		if (look !== undefined) writeFileSync(names[n].replace('.mp4', '.jpg'), bytes);
		else if (!makers[n].stdin.write(bytes)) await once(makers[n].stdin, 'drain');
	}
}
for (const maker of makers) {
	maker.stdin.end();
	await once(maker, 'exit');
}
console.log(names.join(', '));
await browser.close();
await server.close();
process.exit(0);
