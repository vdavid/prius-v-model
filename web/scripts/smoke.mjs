/**
 * Opens the built site in headless Chromium, loads the whole car, and uses it: `pnpm build && pnpm smoke`. Fails on any error in the console and on
 * any request to elsewhere. `pnpm smoke lab`, `drive`, `course`, `words`, or `car`: only that. Pictures go to .shots/. It also says how long a frame takes, on this machine.
 */
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright-core';
import { preview } from 'vite';
import { browserPath } from './browser.mjs';

const out = join(import.meta.dirname, '../.shots');
mkdirSync(out, { recursive: true });
const server = await preview({ logLevel: 'error', preview: { strictPort: false } });
const site = server.resolvedUrls.local[0].replace(/\/$/, '');
const browser = await chromium.launch({
	executablePath: browserPath(),
	args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist']
});
const problems = [];

async function open(viewport, more = {}) {
	const context = await browser.newContext({ viewport, reducedMotion: 'reduce', ...more });
	const page = await context.newPage();
	page.on('pageerror', (error) => problems.push(String(error)));
	page.on(
		'console',
		(message) =>
			['error', 'warning'].includes(message.type()) &&
			!/GPU stall|swiftshader/i.test(message.text()) &&
			problems.push(message.text())
	);
	page.on(
		'request',
		(request) =>
			!/^(blob:|data:)/.test(request.url()) &&
			!request.url().startsWith(site) &&
			// David's own Umami. It counts only on the real address (`data-domains`).
			request.url() !== 'https://anal.veszelovszki.com/script.js' &&
			problems.push(`Left the site: ${request.url()}`)
	);
	page.on('requestfailed', (request) =>
		problems.push(`${request.url()}: ${request.failure()?.errorText}`)
	);
	return page;
}
const shot = (page, name) =>
	page.screenshot({ path: join(out, `${name}.jpg`), type: 'jpeg', quality: 82 });
/** Sizes at which the driver's seat gets checked. */
const SEATS = {
	desktop: [
		{ width: 1440, height: 860 },
		{ width: 1728, height: 1000 },
		{ width: 1180, height: 760 }
	],
	phone: [
		{ width: 412, height: 892 },
		{ width: 844, height: 390 },
		{ width: 740, height: 360 }
	]
};
const settle = (page, ms = 350) => page.waitForTimeout(ms);

/** Every stop of a lesson's journeys: it comes up while one scrolls, and its names stand inside the picture. */
async function journeys(page, path) {
	for (const journey of await page.locator('[data-journey]').all()) {
		await journey.scrollIntoViewIfNeeded();
		await journey.locator('.tags.here').waitFor({ state: 'attached', timeout: 60000 });
		for (const [k, stop] of (await journey.locator('section').all()).entries()) {
			await stop.evaluate((one) => {
				const height = one.closest('[data-journey]').querySelector('.picture').offsetHeight;
				const line = height > innerHeight * 0.7 ? innerHeight * 0.5 : height + 80;
				scrollBy(0, one.getBoundingClientRect().top - line);
			});
			await settle(page, 120);
			if ((await journey.getAttribute('data-journey')) !== String(k))
				problems.push(`${path}: stop ${k + 1} doesn't come up`);
			const lost = await journey.evaluate((one) => {
				const room = one.querySelector('.picture').getBoundingClientRect();
				return [...one.querySelectorAll('.tags span')]
					.filter((name) => {
						const { left, right, top, bottom } = name.getBoundingClientRect();
						return left < room.left || right > room.right || top < room.top || bottom > room.bottom;
					})
					.map((name) => name.textContent.trim());
			});
			if (lost.length) problems.push(`${path}, stop ${k + 1}: ${lost.join(', ')} is cut off`);
		}
	}
}
/** Every lesson that the course page links to, in each of its languages: it opens, loads its pictures, and fits. */
async function course(page, name) {
	const lessons = 'main a[href*="/course/"]';
	await page.goto(`${site}/course`);
	await page.waitForSelector(lessons);
	await settle(page);
	await page.locator('#u2 summary').click();
	for (const one of await page.locator('main img').all()) await one.scrollIntoViewIfNeeded();
	await settle(page, 500);
	await page.screenshot({
		path: join(out, `${name}-course.jpg`),
		type: 'jpeg',
		quality: 82,
		fullPage: true,
		// A phone's page is too long for a picture in its own sharpness.
		scale: 'css'
	});
	const links = [];
	for (const at of ['/course', '/hu/course']) {
		await page.goto(site + at);
		await page.waitForSelector(lessons);
		links.push(
			...(await page.locator(lessons).evaluateAll((all) => all.map(({ pathname }) => pathname)))
		);
	}
	for (const path of new Set(links)) {
		await page.goto(`${site}${path}`);
		await page.waitForSelector('main h1');
		const lang = await page.evaluate(() => document.documentElement.lang);
		if (lang !== (path.startsWith('/hu/') ? 'hu' : 'en'))
			problems.push(`${path} says it's in ${lang}`);
		const guess = page.locator('[data-guess] button');
		await page.waitForSelector('main ol > li, [data-next]');
		if (await guess.count()) {
			// All of it is there from the start. A page that ends at a question looks empty.
			if ((await page.locator('main ol > li').count()) < 5)
				problems.push(`${path}: it ends at the guess`);
			await guess.first().click();
		}
		// What's in 3D loads once it comes near, so it goes to whatever still waits.
		await page.waitForFunction(
			() => {
				const waits = document.querySelector('[data-waiting]');
				waits?.scrollIntoView({ block: 'center' });
				return !waits;
			},
			null,
			{ timeout: 60000, polling: 200 }
		);
		await journeys(page, path);
		await settle(page, 800);
		const wide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
		if (wide > 0) problems.push(`${path} is ${wide} px too wide on a ${name}`);
		// A lesson is too long for one picture in a phone's sharpness.
		const { long, across } = await page.evaluate(() => ({
			long: document.documentElement.scrollHeight,
			across: innerWidth
		}));
		for (let y = 0, k = 1; y < long; y += 4000, k++)
			await page.screenshot({
				path: join(out, `${name}${path.replaceAll('/', '-')}${k > 1 ? `-${k}` : ''}.jpg`),
				type: 'jpeg',
				quality: 82,
				fullPage: true,
				clip: { x: 0, y, width: across, height: Math.min(4000, long - y) }
			});
		console.log(`  ${path}`);
	}
	// The child's one goes thing by thing, and its brakes close while the button is held.
	await page.goto(`${site}/hu/course/stop`);
	for (let k = 0; k < 5; k++) {
		await page.locator('.way .main').click();
		await settle(page, 150);
		await shot(page, `${name}-stop-${k + 1}`);
	}
	await page.waitForSelector('[data-press]:not([disabled])', { timeout: 60000 });
	await settle(page, 400);
	await shot(page, `${name}-stop-5`);
	await page.locator('[data-press]').hover();
	await page.mouse.down();
	await settle(page, 600);
	await shot(page, `${name}-stop-6`);
	await page.mouse.up();
	await page.click('text=Mind a négy');
	await page.locator('[data-press]').focus();
	await page.keyboard.down('Space');
	await settle(page, 600);
	await shot(page, `${name}-stop-7`);
	await page.keyboard.up('Space');
	await page.goto(`${site}/course/generator`);
	await page.click('text=It turns backward, fast');
	await page.click('text=50, engine off');
	const said = await page.locator('.big').textContent();
	if (!said.includes('−4,044'))
		problems.push(`The generator turns at ${said}, and the lesson says −4,044`);
}

/**
 * Every page in both languages at the two usual sizes, with the texts that one gets to by a tap: nothing is cut, and nothing is too wide. `pnpm smoke words`: only this.
 */
async function words(page, name) {
	const before = page.viewportSize();
	const phone = name === 'phone';
	await page.setViewportSize(phone ? { width: 390, height: 844 } : { width: 1440, height: 900 });
	const check = async (what) => {
		await settle(page);
		await shot(page, `${name}-words${what.replace(/[^a-z0-9]+/g, '-')}`);
		for (const one of await page.evaluate(() => {
			const cut = [];
			const wide = document.documentElement.scrollWidth - innerWidth;
			if (wide > 0) cut.push(`the page is ${wide} px too wide`);
			for (const one of document.querySelectorAll('header *, main *, dialog *')) {
				const own = [...one.childNodes].some(
					(node) => node.nodeType === 3 && node.textContent.trim().length > 1
				);
				const box = one.getBoundingClientRect();
				if (!own || !box.width || one.closest('[hidden], pre, .unseen, [aria-hidden=true]'))
					continue;
				const style = getComputedStyle(one);
				if (style.clipPath !== 'none') continue;
				const said = one.textContent.trim().slice(0, 50);
				if (style.overflowX !== 'visible' && one.scrollWidth > one.clientWidth + 1)
					cut.push(`“${said}” is cut`);
				// Rows that one can push sideways may go on beyond the edge.
				let scrolls = one.parentElement;
				while (scrolls && !/auto|scroll/.test(getComputedStyle(scrolls).overflowX))
					scrolls = scrolls.parentElement;
				if (!scrolls && (box.right > innerWidth + 1 || box.left < -1))
					cut.push(`“${said}” sticks out`);
				const button = one.closest('button, a.pill');
				if (button) {
					const outer = button.getBoundingClientRect();
					if (box.right > outer.right + 1 || box.bottom > outer.bottom + 2)
						cut.push(`“${said}” is bigger than its button`);
				}
			}
			return cut;
		}))
			problems.push(`${name}, ${what}: ${one}`);
	};
	for (const lang of ['', '/hu']) {
		await page.goto(`${site}${lang}/?show=front-left-brake`);
		await page.waitForFunction(() => window.car && !document.querySelector('.load'), null, {
			timeout: 90000
		});
		await check(`${lang}/thing`);
		await page.goto(`${site}${lang}/?pick=front-caliper`);
		await page.waitForSelector('main > section h2');
		await check(`${lang}/part`);
		if ((await page.evaluate(() => document.documentElement.lang)) !== (lang ? 'hu' : 'en'))
			problems.push(`${lang}/ says that it's in another language`);
		// The switch keeps the place.
		if (await page.locator('a.switch').count()) {
			await page.locator('a.switch').focus();
			const to = await page.locator('a.switch').getAttribute('href');
			if (!to.endsWith('/?pick=front-caliper') || to.startsWith('/hu') === !!lang)
				problems.push(`${lang}/: the switch goes to ${to}`);
			// By a real click: over the car, the header lets touches through.
			for (const one of ['.switch', '.offer a']) {
				if (one === '.offer a' && !lang) continue;
				await page.goto(`${site}${lang}/?pick=front-caliper`);
				await page.evaluate(() => localStorage.removeItem('language'));
				await page.reload();
				await page.waitForSelector('main > section h2');
				await page.click(one, { timeout: 5000 });
				await page.waitForURL(`${site}${lang ? '' : '/hu'}/?pick=front-caliper`);
			}
			await page.goto(`${site}${lang}/?pick=front-caliper`);
			await page.waitForSelector('main > section h2');
		} else problems.push(`${lang}/ has no switch`);
		await page.locator('main > section .close').click();
		if (phone) {
			// Pulling its handle makes the sheet as tall as one likes, and a tap opens it as tall again.
			const { x, y, width } = await page.locator('aside .handle').boundingBox();
			const tall = () => page.evaluate(() => document.querySelector('aside').offsetHeight);
			await page.mouse.move(x + width / 2, y + 10);
			await page.mouse.down();
			await page.mouse.move(x + width / 2, y - 190, { steps: 5 });
			await page.mouse.up();
			await settle(page);
			if (Math.abs((await tall()) - 370) > 3)
				problems.push(`The pulled sheet is ${await tall()} px tall`);
			await page.click('aside .handle');
			await settle(page);
			await page.click('aside .handle');
		}
		await check(`${lang}/layers`);
		await page.locator('[role=tab]').nth(1).click();
		await check(`${lang}/move`);
		// Both languages find a part by its English name, its number, and in Hungarian by that as well.
		for (const [asked, want] of [
			['front caliper', 'front-caliper'],
			...(lang ? [['első féknyereg', 'front-caliper']] : [])
		]) {
			await page.fill('#find', asked);
			await settle(page);
			if (!(await page.locator('.found .one').count()))
				problems.push(`${lang}/ finds nothing for ${asked} (${want})`);
		}
		await check(`${lang}/find`);
		if (!phone) {
			await page.fill('#find', '');
			await page.locator('.view button').last().click();
			await check(`${lang}/keys`);
		}
		for (const path of [
			'/course',
			'/films',
			'/progress',
			'/credits',
			'/nowhere',
			'/lab',
			'/lab/rain',
			'/lab/fluids',
			'/lab/open',
			'/lab/balance'
		]) {
			await page.goto(site + lang + path);
			await page.waitForSelector('main h1:not(.unseen)');
			if (path.startsWith('/lab/')) {
				await page.waitForFunction(
					() => window.lab && !document.querySelector('[data-loading]'),
					null,
					{
						timeout: 90000
					}
				);
				if (path === '/lab/fluids') await page.locator('.list button').first().click();
			}
			if (path === '/course') await page.locator('#u2 summary').click();
			await check(lang + path);
			if (path === '/lab/fluids') {
				await page.locator('aside .row .pill').nth(4).click();
				await page.waitForSelector('[data-wash]');
				await check(`${lang}${path}, washers`);
			}
			await page.screenshot({
				path: join(out, `${name}-words${(lang + path).replaceAll('/', '-')}.jpg`),
				type: 'jpeg',
				quality: 80,
				fullPage: true,
				scale: 'css'
			});
		}
	}
	await drives(page, check);
	await page.setViewportSize(before);
}
/** The drive's cards and lists in both languages, up to the end of the trip. */
async function drives(page, check) {
	for (const lang of ['', '/hu']) {
		await page.goto(`${site}${lang}/drive`);
		await page.waitForSelector('.card .main', { timeout: 90000 });
		await check(`${lang}/drive`);
		await page.click('.card .main');
		await check(`${lang}/drive-hints`);
		await page.click('.tools button >> nth=-1');
		await check(`${lang}/drive-help`);
		await page.click('[role=dialog] header button');
		await page.evaluate(() => window.drive.crash('front', 12));
		await page.evaluate(() => {
			for (let k = 0; k < 60; k++)
				if (window.drive.run(0.25, { gas: 0, brake: 0, steer: 0 }).phase === 'over') break;
		});
		await page.waitForSelector('.card');
		await check(`${lang}/drive-end`);
		await page.evaluate(() => window.drive.begin(true));
		await page.evaluate(() => window.drive.puncture(0));
		await check(`${lang}/drive-tire`);
		await page.evaluate(() => window.drive.begin(true));
		const leg = () =>
			page.evaluate(() => {
				window.drive.auto(true, 100, 0.45);
				for (let k = 0; k < 400 && window.drive.stage() === 'driving'; k++)
					if (window.drive.run(3).phase === 'over') break;
			});
		await leg();
		await page.waitForSelector('.met');
		await check(`${lang}/drive-kids`);
		await page.click('.met .main');
		await page.waitForFunction(() => window.drive.stage() === 'driving');
		await leg();
		await page.waitForSelector('.home h2');
		await check(`${lang}/drive-home`);
	}
}

/** Every view of the lab: it has to move, count, and stay without errors. */
async function lab(page, name) {
	await page.goto(`${site}/lab`);
	await page.waitForSelector('main h1');
	await settle(page);
	await shot(page, `${name}-lab`);
	const loaded = () =>
		page.waitForFunction(() => window.lab && !document.querySelector('[data-loading]'), null, {
			timeout: 90000
		});
	const speed = async (what) =>
		console.log(
			`  lab, ${what}: ${await page.evaluate(() => `${window.lab.fps} fps, ${window.lab.measure().toFixed(1)} ms a picture`)}`
		);
	const water = () =>
		page.evaluate(() => Number(document.querySelector('[data-water]').dataset.water));

	await page.goto(`${site}/lab/rain`);
	await loaded();
	await page.locator('#mm').fill('150');
	await page.locator('#faster').fill('4');
	await settle(page, 5000);
	if (!(await water())) problems.push('No rain falls in the lab');
	await speed('rain');
	await shot(page, `${name}-lab-rain`);
	await page.click('text=Driver’s door');
	await settle(page, 4000);
	await shot(page, `${name}-lab-rain-open`);
	// A hose falls where one taps.
	await page.click('text=Use a hose');
	await page.click('text=Dry the car');
	const stage = await page.locator('canvas').boundingBox();
	await page.mouse.click(stage.x + stage.width * 0.45, stage.y + stage.height * 0.5);
	await settle(page, 2500);
	if (!(await water())) problems.push('The hose in the lab gives no water');
	await shot(page, `${name}-lab-hose`);
	for (const one of ['Inside the door', 'Under the wipers', 'Tailgate']) {
		// The last one is also a lid of the whole car, further down.
		await page.locator('.pill', { hasText: one }).first().click();
		await settle(page, 200);
		await loaded();
		await page.locator('#faster').fill('6');
		await settle(page, 5000);
		if (!(await water())) problems.push(`No water in the lab: ${one}`);
		await speed(one);
		await shot(page, `${name}-lab-rain-${one.split(' ').at(-1)}`);
	}

	await page.goto(`${site}/lab/fluids`);
	await loaded();
	for (const [k, one] of (await page.locator('aside .row .pill').all()).entries()) {
		await one.click();
		await page.waitForSelector('[data-full]');
		await settle(page, 2500);
		if (k < 2) await shot(page, `${name}-lab-fluid-${k}`);
		if (!k) await speed('fluids');
		const parts = page.locator('.list').first().locator('button');
		if (!(await parts.count())) problems.push(`Nothing to take off: ${await one.textContent()}`);
		await parts.first().click();
		await settle(page, 1800);
		if (k < 6) await shot(page, `${name}-lab-fluid-${k}-off`);
	}

	// Both washers get water onto their glass, and with a hose off, nothing gets there.
	await page.click('text=Washer fluid');
	await page.waitForSelector('[data-wash]');
	await loaded();
	const washing = (state) =>
		page
			.waitForSelector(`[data-washing=${state}]`, { state: 'attached', timeout: 15000 })
			.catch(() => problems.push(`The washers in the lab never got to: ${state}`));
	for (const side of ['front', 'rear']) {
		const button = page.locator(`[data-wash=${side}]`);
		await button.scrollIntoViewIfNeeded();
		await button.focus();
		await page.keyboard.down('Space');
		await washing('spraying');
		await settle(page, 900);
		await shot(page, `${name}-lab-washer-${side}`);
		if (side === 'rear') await speed('washers');
		await page.keyboard.up('Space');
		await washing('rest');
	}
	await page.locator('.list button', { hasText: 'right sill' }).click();
	await page.locator('[data-wash=rear]').click();
	await washing('leaking');
	await shot(page, `${name}-lab-washer-off`);
	await washing('rest');

	await page.goto(`${site}/lab/open`);
	await loaded();
	for (const one of await page.locator('aside .row .pill').all()) {
		await one.click();
		await page
			.locator('aside input[type=range]')
			.evaluate(
				(input) => (
					(input.value = input.max),
					input.dispatchEvent(new Event('input', { bubbles: true }))
				)
			);
		await settle(page, 250);
	}
	await page.click('text=Front doors');
	await page.locator('aside input[type=range]').fill('8.7');
	await settle(page, 400);
	await shot(page, `${name}-lab-open`);

	await page.goto(`${site}/lab/balance`);
	await loaded();
	for (const one of ['Middle left', 'Back left', 'Back right']) await page.click(`text=${one}`);
	await page.locator('#luggage').fill('150');
	await settle(page, 500);
	await shot(page, `${name}-lab-balance`);
	await page.locator('#gate').fill('50');
	await page.click('text=Let go of it');
	await settle(page, 2500);
	const angle = Number(await page.locator('#gate').inputValue());
	if (angle < 80) problems.push(`The tailgate was let go at 50° and stands at ${angle}°`);
	await speed('balance');
}

/** The start: one sentence, one button, and nothing over anything else, at the usual sizes. */
async function start(page, name) {
	const before = page.viewportSize();
	const sizes =
		name === 'phone'
			? [
					{ width: 360, height: 640 },
					{ width: 390, height: 844 },
					{ width: 844, height: 390 },
					{ width: 640, height: 360 }
				]
			: [before];
	const over = (names) =>
		page.evaluate((all) => {
			const boxes = all
				.flatMap((one) => [...document.querySelectorAll(one)].map((it) => [one, it]))
				.map(([one, it]) => [one, it.getBoundingClientRect()])
				.filter(([, { width }]) => width);
			return boxes.flatMap(([a, p], k) =>
				boxes
					.slice(k + 1)
					.filter(
						([, q]) => p.left < q.right && q.left < p.right && p.top < q.bottom && q.top < p.bottom
					)
					.map(([b]) => `${a} lies on ${b}`)
			);
		}, names);
	for (const size of sizes) {
		await page.setViewportSize(size);
		await settle(page);
		await shot(page, `${name}-drive-start-${size.width}`);
		const said = await over(['.card', '.tools', '.pedals']);
		for (const one of said) problems.push(`${size.width} x ${size.height}, start: ${one}`);
	}
	await page.click('.card .main');
	for (const size of sizes) {
		await page.setViewportSize(size);
		await settle(page, 600);
		await shot(page, `${name}-drive-hints-${size.width}`);
		for (const one of await over(['.steer', '.pedals button', '.tools', '.dash']))
			problems.push(`${size.width} x ${size.height}, first seconds: ${one}`);
	}
	await page.setViewportSize(before);
}

/** What shows the way, and what happens to whoever takes another one: into the tunnel, and into a side road. */
async function astray(page, name) {
	const put = (s, d, speed, seconds, gas = 0.3) =>
		page.evaluate(
			([a, b, c, time, pedal]) => {
				window.drive.put(a, b, c);
				return window.drive.run(time, { gas: pedal, brake: 0, steer: 0 });
			},
			[s, d, speed, seconds, gas]
		);
	const { guide } = await put(1500, -1.85, 10, 0.2);
	if (guide.arrows || guide.mark) problems.push(`On a plain road: ${JSON.stringify(guide)}`);
	const corner = await put(4838, -1.85, 3, 0.4, 0);
	if (!corner.guide.arrows) problems.push('No arrows before the corner to the preschool');
	await shot(page, `${name}-way-arrows`);
	const lot = await put(5222, -1.35, 1, 0.4, 0);
	if (!lot.guide.mark) problems.push('No mark on the parking lot');
	await shot(page, `${name}-way-mark`);
	for (const [what, s, d, speed, seconds] of [
		['tunnel', 4470, -2.75, 25, 6],
		['side-road', 4855, -1.85, 14, 11]
	]) {
		const now = await put(s, d, speed, seconds);
		if (!now.astray || now.end)
			problems.push(`Into the ${what}: ${now.s} m, ${now.d}, ${now.end}, astray ${now.astray}`);
		await settle(page, 1200);
		await shot(page, `${name}-way-${what}`);
		await page.click('text=Take me back');
		await settle(page, 1200);
		const back = await page.evaluate(() => window.drive.where());
		if (back.astray || back.s > s) problems.push(`Back from the ${what}: at ${back.s} m`);
	}
	await page.evaluate(() => window.drive.begin(true));
}

/** The trip to the preschool and back, by a script, with a crash on the way there. */
async function school(page, name) {
	const drive = (to) =>
		page.evaluate((until) => {
			let now = window.drive.where();
			for (let k = 0; k < 250 && now.s < until; k++) {
				now = window.drive.run(3);
				if (window.drive.stage() !== 'driving' || now.phase === 'over') break;
			}
			return { ...now, stage: window.drive.stage() };
		}, to);
	await page.evaluate(() => window.drive.auto(true, 100, 0.45));
	const { liters } = await drive(1300);
	await page.waitForSelector('.way');
	await shot(page, `${name}-trip-there`);
	// Times are never cut, however long a clock writes them.
	const cut = await page.evaluate(() =>
		[...document.querySelectorAll('.way b, .way .whole')]
			.filter((one) => one.scrollWidth > one.clientWidth + 1 && one.clientWidth)
			.map((one) => one.textContent.trim())
	);
	for (const one of cut) problems.push(`The trip's bar cuts “${one}”`);
	// Into the woods, and on from where that stretch began. The petrol stays counted.
	await page.evaluate(() => {
		window.drive.auto(false);
		for (let k = 0; k < 40; k++)
			if (window.drive.run(1, { gas: 1, brake: 0, steer: -1 }).phase === 'over') break;
	});
	await page.click('text=Go on from');
	await settle(page);
	const on = await page.evaluate(() => window.drive.where());
	if (on.end || on.s > 1300 || on.liters < liters)
		problems.push(`After a crash, the trip went on at ${on.s} m with ${on.liters} l and ${on.end}`);
	await page.evaluate(() => window.drive.auto(true, 100, 0.45));
	const there = await drive(1e9);
	if (there.stage !== 'waits')
		throw new Error(`On the way there: ${there.end} at ${there.s} m, ${JSON.stringify(there)}`);
	await page.waitForSelector('.met');
	await settle(page, 900);
	await shot(page, `${name}-trip-kids`);
	/** Who stands in the lot: the same before and after. */
	const lot = () => page.evaluate(() => window.drive.lot());
	const before = await lot();
	await page.click('text=Drive home');
	await page.waitForFunction(() => window.drive.stage() === 'driving');
	const after = await lot();
	if (before.length < 2 || String(before) !== String(after))
		problems.push(`Others in the lot changed: ${before.join(' ')}, then ${after.join(' ')}`);
	await page.waitForSelector('text=Hold the brake to back out', { timeout: 5000 });
	await settle(page, 900);
	await shot(page, `${name}-trip-leaving`);
	await drive(1500);
	await page.keyboard.press('k');
	await page.waitForSelector('.glimpse');
	await settle(page);
	await shot(page, `${name}-trip-back`);
	console.log(
		`  the kids in view: ${JSON.stringify(await page.evaluate(() => window.drive.measure()))}`
	);
	// The same from the driver's seat, where a mirror and a door mirror are, at the usual sizes.
	const usual = page.viewportSize();
	await page.click('[aria-label="Look from the driver’s seat"]');
	// Dirty windows bring up the washer's button, which has to have a place of its own at all sizes.
	await page.waitForFunction(() => window.drive.washing, undefined, { timeout: 60000 });
	for (const size of SEATS[name]) {
		await page.evaluate(() => window.drive.soil(1));
		await page.setViewportSize(size);
		if (!(await page.locator('.glimpse').count())) await page.keyboard.press('k');
		await settle(page, 500);
		await covered(page, ', with the kids');
		await shot(page, `${name}-trip-seat-${size.width}`);
	}
	await page.setViewportSize(usual);
	await washes(page, name);
	// The steering turns the car, and never the driver's eyes in it.
	const gazes = await page.evaluate(() =>
		[0, 0.3, -0.3].map((steer) => {
			window.drive.auto(false);
			window.drive.run(0.4, { gas: 0.1, brake: 0, steer });
			return window.drive.gaze();
		})
	);
	await page.evaluate(() => window.drive.auto(true, 100, 0.45));
	const lefts = gazes.map(({ left }) => left);
	if (
		Math.max(...lefts) - Math.min(...lefts) > 0.5 ||
		gazes.some(({ leans }) => Math.abs(leans) > 2)
	)
		problems.push(`The driver’s view goes with the steering: ${JSON.stringify(gazes)}`);
	await page.click('[aria-label="Look from behind"]');
	const back = await drive(1e9);
	if (back.stage !== 'home') problems.push(`On the way home: ${back.end} at ${back.s} m`);
	await page.waitForSelector('text=Everyone’s home');
	await settle(page);
	await shot(page, `${name}-trip-end`);
	const said = await page.locator('.home .main').textContent();
	console.log(`  the trip: ${said.replace(/\s+/g, ' ')}`);
	const points = Number(said.match(/(\d+) of 100/)?.[1]);
	if (!(points > 55 && points <= 100)) problems.push(`A calm trip got ${points} points`);
	await page.evaluate(() => window.drive.auto(false));
	await page.click('text=Free drive');
	await page.waitForSelector('text=Out into the evening');
	await page.click('.card .main');
}

/** One tap on the washer's button clears the windshield, and then it's about the rear window. */
async function washes(page, name) {
	const dirt = () => page.evaluate(() => window.drive.washing.dirt);
	await page.evaluate(() => window.drive.soil(1));
	await shot(page, `${name}-wash-dirty`);
	for (const side of ['Front', 'Rear']) {
		const button = page.locator('.wash', { hasText: side });
		await button.click();
		await page.evaluate(() => window.drive.run(9));
		await settle(page);
		await shot(page, `${name}-wash-${side.toLowerCase()}`);
		const left = (await dirt())[side.toLowerCase()];
		if (left > 0.12) problems.push(`${side} window after a wash: ${left}`);
	}
}

/**
 * From the driver's seat, nothing of the page lies on the wheel, the car's displays, or the mirrors. Upright, a phone's pedals have to lie on the wheel,
 * and half of each mirror is cut off, so there it's only about what shows of them. `still`: the car looks straight ahead, so the mirrors have to be in the picture.
 */
async function covered(page, what = '', still = false) {
	const { width, height } = page.viewportSize();
	const on = await page.evaluate(
		([upright, straight]) => {
			const main = document.querySelector('main').getBoundingClientRect();
			const over = [
				...document.querySelectorAll(
					'.dash, .display, .pedals button, .top p, .way, .tools, .helps, .tire, .glimpse, .says, .road, .wash, .note:not(.tire)'
				)
			]
				.map((one) => [one.className || one.ariaLabel, one.getBoundingClientRect()])
				.filter(([, { width }]) => width);
			const [bar, tools] = ['.dash', '.tools'].map((one) =>
				document.querySelector(one).getBoundingClientRect()
			);
			if (bar.right > tools.left && bar.top < tools.bottom && tools.top < bar.bottom)
				return ['the bar lies on the buttons'];
			const way = document.querySelector('.way')?.getBoundingClientRect();
			if (way && way.right > tools.left && way.top < tools.bottom)
				return ['the trip’s bar lies on the buttons'];
			return window.drive
				.spots()
				.filter(({ name }) => !upright || ['look-inner-mirror', 'mirror-glass-left'].includes(name))
				.flatMap((spot) => {
					if (!(spot.right > spot.left)) return [`${spot.name} is gone`];
					// Upright, a third of each has to show.
					const most = upright ? (spot.right - spot.left) * 0.67 : 0;
					const out = spot.left < -most || spot.right > main.width + most || spot.top < 0;
					if (straight && spot.name.includes('mirror') && out)
						return [`${spot.name} isn’t all in the picture`];
					return over
						.filter(
							([, { left, right, top, bottom }]) =>
								left < main.left + spot.right &&
								right > main.left + spot.left &&
								top < main.top + spot.bottom &&
								bottom > main.top + spot.top
						)
						.map(([one]) => `${one} lies on ${spot.name}`);
				});
		},
		[height > width, still]
	);
	for (const one of on) problems.push(`${width} x ${height}, driver’s seat${what}: ${one}`);
}

/** A look around the slow car: by mouse, or by fingers, which still steer once a pedal is down. And what the camera shows of a wreck. */
async function around(page, name) {
	const phone = name === 'phone';
	const { width, height } = page.viewportSize();
	const [x, y] = [width / 2, height * 0.42];
	const still = { gas: 0, brake: 0, steer: 0 };
	const now = () => page.evaluate(() => ({ ...window.drive.where(), ...window.drive.gaze() }));
	const is = async (what, want) => {
		const { look } = await now();
		if (look !== want) problems.push(`${name}, ${what}: the camera is ${look}, and not ${want}`);
	};
	const cdp = phone && (await page.context().newCDPSession(page));
	/** One finger or two, or the mouse, by so many pixels to the right. */
	const drag = async (by, two) => {
		if (!phone) {
			await page.mouse.move(x, y);
			await page.mouse.down();
			await page.mouse.move(x + by, y, { steps: 6 });
			await page.mouse.up();
			return settle(page, 200);
		}
		const at = (on) => [{ x: x + on, y, id: 0 }, ...(two ? [{ x: x + on, y: y - 90, id: 1 }] : [])];
		await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: at(0) });
		for (let k = 1; k <= 6; k++)
			await cdp.send('Input.dispatchTouchEvent', {
				type: 'touchMove',
				touchPoints: at((by * k) / 6)
			});
		await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
		await settle(page, 200);
	};
	await page.evaluate((input) => {
		window.drive.auto(false);
		window.drive.again(5);
		window.drive.put(100, -1.85);
		window.drive.run(0.5, input);
	}, still);
	const before = await now();
	await drag(120);
	await is('a drag beside the standing car', 'free');
	const after = await now();
	if (Math.abs(after.left - before.left) < 20) problems.push(`${name}: a drag turned nothing`);
	await shot(page, `${name}-around`);
	await page.click('.tools .back');
	await is('the way back', 'usual');
	if (phone) {
		await drag(100, true);
		await is('two fingers', 'free');
		await page.click('.tools .back');
		// With a foot on the gas, the same finger steers.
		await page.evaluate(() => window.drive.setPedal('gas', true));
		await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
		await cdp.send('Input.dispatchTouchEvent', {
			type: 'touchMove',
			touchPoints: [{ x: x + 60, y }]
		});
		await settle(page, 500);
		await is('a finger with the gas down', 'usual');
		if (!((await now()).wheels < -1)) problems.push('A finger with the gas down doesn’t steer');
		await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
		await page.evaluate(() => window.drive.setPedal('gas', false));
	}
	await page.evaluate(() => {
		window.drive.put(100, -1.85, 15);
		window.drive.run(0.1, { gas: 0.2, brake: 0, steer: 0 });
	});
	await drag(40);
	await is('a drag at 54 km/h', 'usual');
	// In reverse, its camera shows what's behind, and that covers nothing else, also with the car's display large.
	for (const size of SEATS[name]) {
		await page.setViewportSize(size);
		await page.evaluate((input) => {
			window.drive.again(5);
			window.drive.put(300, -1.85);
			window.drive.follow('car', 9);
			window.drive.run(0.3, { ...input, brake: 1 });
			window.drive.run(0.2, input);
			window.drive.run(0.8, { ...input, brake: 0.5 });
		}, still);
		await page.waitForSelector('.reverse');
		for (const large of [false, true]) {
			if (large) await page.keyboard.press('z');
			await settle(page, 400);
			const on = await page.evaluate(() => {
				const box = document.querySelector('.reverse').getBoundingClientRect();
				return [
					...document.querySelectorAll('.dash, .tools, .pedals button, .steer, .display, .top p')
				]
					.filter((one) => {
						const { left, right, top, bottom, width } = one.getBoundingClientRect();
						return (
							width && left < box.right && right > box.left && top < box.bottom && bottom > box.top
						);
					})
					.map((one) => one.className || one.ariaLabel);
			});
			for (const one of on)
				problems.push(`${size.width} x ${size.height}: the reversing picture lies on ${one}`);
			await shot(page, `${name}-reverse-${size.width}${large ? '-large' : ''}`);
		}
		await page.keyboard.press('z');
		await page.evaluate((input) => window.drive.run(2, { ...input, gas: 0.3 }), still);
		await settle(page);
		if (await page.locator('.reverse').count())
			problems.push('Forward, the reversing picture stays');
	}
	await page.setViewportSize({ width, height });
	for (const side of ['front', 'roll']) {
		await page.evaluate(
			([one, input]) => {
				window.drive.crash(one);
				for (let k = 0; k < 80; k++) if (window.drive.run(0.25, input).phase === 'over') break;
				window.drive.run(1, input);
			},
			[side, still]
		);
		await settle(page);
		await is(`after a crash, ${side}`, 'tour');
		await shot(page, `${name}-wreck-${side}`);
		await drag(80);
		await is('a drag after a crash', 'free');
	}
	await page.click('.fold');
	await page.click('text=Drive again');
}

/** The drive: a script drives for some minutes, and then into the woods. */
async function wheel(page, name) {
	const phone = name === 'phone';
	// A script drives for some minutes, and then into the woods.
	await page.goto(`${site}/drive`);
	await page.waitForSelector('text=Time to pick up the kids', { timeout: 60000 });
	await start(page, name);
	await around(page, name);
	await page.evaluate(() => window.drive.begin(true));
	await page.click('.card .main');
	await astray(page, name);
	await school(page, name);
	const drive = (seconds, input) =>
		page.evaluate(([time, given]) => window.drive.run(time, given), [seconds, input]);
	await page.evaluate(() => (window.drive.again(5), window.drive.auto(true)));
	let far = await drive(5);
	for (let k = 0; k < 30 && far.phase === 'driving'; k++) {
		far = await drive(5);
		if (Math.max(...far.hubs) > 350 || Math.min(...far.hubs) < 300)
			problems.push(`The wheels left the road: ${far.hubs} mm`);
		if (k === 9) await shot(page, `${name}-drive`);
	}
	if (far.end || far.distance < 1500)
		problems.push(`The drive ended after ${Math.round(far.distance)} m: ${far.end}`);
	console.log(`  drove ${(far.distance / 1000).toFixed(1)} km`);
	console.log(`  ${JSON.stringify(await page.evaluate(() => window.drive.measure()))}`);
	// The way to the preschool and back: a short part of each. All of it is driven by `route.test.ts`, without a picture.
	for (const [leg, seconds, least] of [
		['there', 75, 520],
		// It has to turn around in the lot first.
		['back', 65, 280]
	]) {
		await page.evaluate((one) => (window.drive.again(5, one), window.drive.auto(true, 100)), leg);
		await page.evaluate(() => window.drive.run(0.2, { gas: 0.2, brake: 0, steer: 0 }));
		const now = await drive(seconds);
		if (now.end || now.distance < least)
			problems.push(
				`On the way ${leg}, the drive got ${Math.round(now.distance)} m far: ${now.end}`
			);
		await shot(page, `${name}-drive-${leg}`);
	}
	await page.evaluate(() => window.drive.again(5));
	await drive(100);
	await page.click('[aria-label="Look from the driver’s seat"]');
	await settle(page);
	await shot(page, `${name}-drive-seat`);
	const clear = (large) => covered(page, large ? ', large display' : '');
	const before = page.viewportSize();
	const sizes = SEATS[name].filter(({ width, height }) => width > height);
	// Beside the road and standing, there's a way back onto it. Both mirrors show, or upright the inner one, with somebody behind.
	await page.evaluate(() => window.drive.auto(false));
	for (const size of SEATS[name]) {
		await page.setViewportSize(size);
		await page.evaluate(() => {
			window.drive.put(300, -5, 1);
			window.drive.follow('car', 16);
		});
		await drive(3, { gas: 0, brake: 0, steer: 0 });
		await page.waitForSelector('.road');
		await settle(page, 500);
		await covered(page, ', beside the road', true);
		await shot(page, `${name}-drive-lost-${size.width}`);
		if (phone) await page.click('.road');
		else await page.keyboard.press('r');
		await page.waitForSelector('.road', { state: 'detached' });
		await settle(page, 900);
		const { d, end } = await page.evaluate(() => window.drive.where());
		if (Math.abs(d + 1.85) > 0.3 || end) problems.push(`Back on the road, it’s at ${d}: ${end}`);
	}
	await page.setViewportSize(before);
	for (const size of sizes) {
		await page.setViewportSize(size);
		await settle(page);
		await clear(false);
		await page.keyboard.press('z');
		await settle(page);
		await clear(true);
		await page.click('text=Next page');
		await settle(page);
		await shot(page, `${name}-drive-display-${size.width}`);
		await page.keyboard.press('z');
		// What turns inside has the same corner.
		await page.keyboard.press('g');
		await page.waitForFunction(() => window.drive.inside, null, { timeout: 30000 });
		await settle(page);
		await covered(page, ', what turns inside');
		await shot(page, `${name}-drive-inside-${size.width}`);
		await page.keyboard.press('g');
	}
	await page.setViewportSize(before);
	await settle(page);
	const uses = await page.locator('.dash dd').first().textContent();
	if (!/^\d+\.\d/.test(uses)) problems.push(`The average says ${uses}`);
	const km = await page.evaluate(() => JSON.parse(localStorage.getItem('drive-odometer'))?.meters);
	if (!(km > 1500)) problems.push(`The odometer kept ${km} m`);
	await page.click('[aria-label="Sound on"]');
	await page.click('[aria-label="Pause"]');
	await page.click('text=Drive on');
	await page.evaluate(() => window.drive.auto(false));
	// Its lights by button and key, all the way around, and a slide without stability control.
	await page.click('[aria-label="All controls"]');
	await page.click('[aria-label="Lights: low beams"]');
	await page.keyboard.press('l');
	await page.waitForSelector('[aria-label="Lights: off"]');
	await page.keyboard.press('l');
	await page.keyboard.press('l');
	await page.waitForSelector('[aria-label="Lights: low beams"]');
	await page.click('[aria-label^="Gear: D"]');
	await page.waitForSelector('[aria-label^="Gear: B"]');
	await page.keyboard.press('b');
	await page.waitForSelector('[aria-label^="Gear: D"]');
	await shot(page, `${name}-drive-controls`);
	await page.click('[role=dialog] [aria-label="Close"]');
	await page.keyboard.press('t');
	await page.waitForSelector('text=Stability control is off');
	// A hedgehog punctures a tire: the lamp comes on, and goes out with the spare. All that the page says about it stays off the displays.
	const flat = async () => {
		await page.evaluate(() => {
			window.drive.again(5);
			window.drive.put(60, -1.9, 15);
			window.drive.drop('hedgehog', 12);
		});
		return drive(4.5, { gas: 0, brake: 0, steer: 0 });
	};
	for (const size of [before, ...sizes]) {
		await page.setViewportSize(size);
		const { tire, lamp } = await flat();
		if (tire?.by !== 'hedgehog' || !lamp)
			problems.push(`A hedgehog met a wheel, and that made ${JSON.stringify(tire)}, lamp ${lamp}`);
		await page.waitForSelector('.tire');
		await settle(page);
		await clear(false);
		await shot(page, `${name}-drive-flat-${size.width}`);
	}
	await page.setViewportSize(before);
	await drive(8, { gas: 0, brake: 0.6, steer: 0 });
	if (phone) await page.click('text=Put the spare on');
	else await page.keyboard.press('f');
	await page.waitForSelector('text=on the spare wheel now');
	const { lamp, end } = await drive(0.1, { gas: 0, brake: 0, steer: 0 });
	if (lamp || end) problems.push(`With the spare on, the lamp is ${lamp}, and the end ${end}`);
	await page.click('[aria-label="Look from behind"]');
	await settle(page, 2500);
	await shot(page, `${name}-drive-spare`);
	await page.click('[aria-label="Look from the driver’s seat"]');
	// Thrown into the ditch sideways, it tips over, and the run ends.
	await page.evaluate(() => (window.drive.again(3), window.drive.put(140, -2.5, 3, -18)));
	let lowest = 1;
	for (let k = 0; k < 60 && far.phase !== 'over'; k++) {
		far = await drive(0.25, { gas: 0, brake: 0, steer: 0 });
		lowest = Math.min(lowest, far.upright);
		if (k === 2) await shot(page, `${name}-drive-tips`);
	}
	if (lowest > 0.2) problems.push(`The car didn’t tip in the ditch: ${lowest}`);
	if (far.end !== 'roll' || !far.hits.length)
		problems.push(`Tipping over told ${far.end} and ${far.hits.length} hits`);
	await page.keyboard.press('t');
	await page.click('text=Drive again');
	await page.waitForSelector('text=Out into the evening');
	// Airbags: in front, on the left only, and none for a light hit. The next drive has them folded.
	const still = { gas: 0, brake: 0, steer: 0 };
	for (const [side, kmh, opens] of [
		['front', 50, 'driver,passenger,knee'],
		['left', 50, 'side,curtain'],
		['front', 15, ''],
		['rear', 60, '']
	]) {
		await page.evaluate(([one, fast]) => window.drive.crash(one, fast), [side, kmh]);
		let now = await drive(0.1, still);
		for (let k = 0; k < 80 && !now.hits.length; k++) now = await drive(0.05, still);
		now = await drive(0.2, still);
		if (now.airbags.join() !== opens)
			problems.push(`${side} at ${kmh} km/h opened ${now.airbags}, and not ${opens}`);
		if (opens) await shot(page, `${name}-drive-airbags-${side}`);
		for (let k = 0; k < 40 && now.phase !== 'over'; k++) now = await drive(0.25, still);
		await page.waitForSelector(opens ? 'text=doors are unlocked' : 'text=The airbags didn’t open');
		if (opens) await shot(page, `${name}-drive-airbags-${side}-over`);
	}
	console.log(
		`  with airbags: ${JSON.stringify(await page.evaluate(() => window.drive.measure()))}`
	);
	await page.evaluate(() => window.drive.again(7));
	const { airbags } = await drive(0.1, still);
	if (airbags.length) problems.push(`A new drive begins with ${airbags} open`);
	await drive(30, { gas: 0.6, brake: 0, steer: -0.5 });
	await page.click('text=Drive again');
	await page.waitForSelector('text=Out into the evening');
	await shot(page, `${name}-drive-start`);
}

for (const [name, viewport, more] of [
	['desktop', { width: 1440, height: 860 }, { deviceScaleFactor: 1 }],
	['phone', { width: 412, height: 892 }, { deviceScaleFactor: 2, isMobile: true, hasTouch: true }]
]) {
	const page = await open(viewport, more);
	const only = { lab, drive: wheel, course, words }[process.argv[2]];
	if (only) {
		await only(page, name);
		await page.context().close();
		continue;
	}
	const start = performance.now();
	await page.goto(site);
	await page.waitForSelector('.load');
	await page.waitForFunction(
		() => document.querySelectorAll('.layers .wait').length < 15 && window.car,
		null,
		{ timeout: 60000 }
	);
	await page.waitForFunction(
		() => !document.querySelector('.load') && !document.querySelector('.wait'),
		null,
		{ timeout: 90000 }
	);
	console.log(`${name}: whole car after ${((performance.now() - start) / 1000).toFixed(1)} s`);
	await settle(page);
	await shot(page, `${name}-car`);
	console.log(`  ${JSON.stringify(await page.evaluate(() => window.car.measure()))}`);

	const phone = name === 'phone';
	const panel = async (to) =>
		phone &&
		(await page.locator('aside .handle').getAttribute('aria-expanded')) !== String(to) &&
		(await page.click('aside .handle'), await settle(page));
	await page.click('[aria-label="See through the body"]');
	await settle(page);
	await shot(page, `${name}-through`);
	console.log(`  see-through ${JSON.stringify(await page.evaluate(() => window.car.measure()))}`);
	await page.click('[aria-label="See through the body"]');
	await page.locator('#apart').fill('1');
	await settle(page);
	await shot(page, `${name}-apart`);
	await page.locator('#apart').fill('0');

	await panel(true);
	await page.click('role=tab[name="Move"]');
	for (const one of ['Driver’s door', 'Rear left door', 'Hood', 'Tailgate'])
		await page.click(`role=switch[name="${one}"]`);
	await page.locator('#steer').fill('400');
	await panel(false);
	await settle(page, 500);
	await shot(page, `${name}-open`);
	await panel(true);
	await page.click('text=With the engine, at 50 km/h');
	await settle(page, 700);
	await page.click('text=With the engine, at 50 km/h');
	await page.click('role=tab[name="Layers"]');
	await panel(false);
	await page.click('[aria-label="Put everything back"]');
	await settle(page);

	await panel(true);
	await page.click('role=button[name="Show only: Hybrid drive"]');
	await panel(false);
	await settle(page);
	await shot(page, `${name}-hybrid`);
	await page.click('[aria-label="Put everything back"]');
	await settle(page);

	await page.fill('#find', 'front caliper');
	await page.keyboard.press('Enter');
	await page.waitForSelector('section[aria-label="Front caliper"]');
	await settle(page);
	await shot(page, `${name}-part`);
	await page.click('[aria-label="Close"]');
	await page.click('[aria-label="Put everything back"]');
	await settle(page);
	// One thing alone, by its chip, and taken apart. Back shows the car again.
	const now = () => page.evaluate(() => location.search);
	const says = async (what, want) => {
		await settle(page, 450);
		const is = await now();
		if (is !== want) problems.push(`${name}, ${what}: the address says ${is}, and not ${want}`);
	};
	await panel(true);
	await page.click('.chips >> text=Left mirror');
	await says('left mirror', '?show=left-mirror');
	if (!(await page.title()).startsWith('Left mirror'))
		problems.push('The title has no left mirror');
	await shot(page, `${name}-mirror`);
	await page.locator('#apart').fill('1');
	await says('left mirror, apart', '?show=left-mirror&apart=1');
	await shot(page, `${name}-mirror-apart`);
	await page.goBack();
	await says('back', '');
	await page.goForward();
	await says('forward', '?show=left-mirror&apart=1');
	await page.click('text=Show the whole car');
	if (await page.locator('.now p').count()) problems.push('Something is still alone or hidden');
	await page.click('[aria-label="Put everything back"]');
	// Its glass: the card has its place, hiding takes it off, and undo and keys put it back.
	await page.goto(`${site}/?pick=door-mirror-glass@left-mirror`);
	await page.waitForFunction(() => window.car && !document.querySelector('.load'), null, {
		timeout: 90000
	});
	const steps = await page.locator('main > section nav li').allTextContents();
	if (steps.join() !== 'Car,Driver’s door,Left mirror') problems.push(`The path is ${steps}`);
	await settle(page);
	await shot(page, `${name}-path`);
	await page.click('main > section nav >> text=Left mirror');
	await page.click('main > section .do >> text=Hide');
	await page.waitForSelector('text=hidden 36 parts');
	await says('hidden', '?hide=left-mirror');
	await shot(page, `${name}-hidden`);
	await page.click('.now >> text=Undo');
	await says('undone', '');
	if (!phone) {
		await page.keyboard.press('l');
		await says('all layers off', '?layers=none');
		await page.keyboard.press('l');
		await page.keyboard.press('?');
		await page.waitForSelector('dialog[open]');
		await shot(page, `${name}-keys`);
		await page.keyboard.press('Escape');
		await page.waitForSelector('dialog', { state: 'detached' });
		await page.keyboard.press('/');
		await page.keyboard.type('steering wheel');
		await page.keyboard.press('Enter');
		await page.keyboard.press('o');
		await says('steering wheel', '?show=steering-wheel');
		await page.keyboard.press('Backspace');
		await says('steering wheel, hidden', '?hide=steering-wheel');
		await page.keyboard.press('z');
		await says('steering wheel, back', '');
	}
	await panel(true);
	await page.click('.all button');
	await page.click('role=switch[name="Engine"]');
	await says('engine only', '?layers=engine');
	await shot(page, `${name}-panel`);
	await page.fill('#find', 'side mirror');
	await settle(page);
	await shot(page, `${name}-find`);
	await page.fill('#find', '');
	await page.click('.all button');
	await panel(false);
	await page.goto(`${site}/?show=nonsense`);
	await page.waitForSelector('text=a part called “nonsense”');
	await page.goto(site);
	await page.waitForFunction(() => window.car && !document.querySelector('.load'), null, {
		timeout: 90000
	});
	await settle(page);
	// A tap on the hood finds a part, and a key the thing around it.
	const stage = await page.locator('canvas').boundingBox();
	await page.mouse.click(stage.x + stage.width * 0.5, stage.y + stage.height * 0.52);
	const tapped = await page.locator('main > section h2').textContent({ timeout: 5000 });
	console.log(`  tapped in the middle: ${tapped}`);
	await page.keyboard.press('b');
	const around = await page.locator('main > section h2').textContent();
	if (!/hood|fender/i.test(around)) problems.push(`The thing around ${tapped} is ${around}`);

	for (const path of ['course', 'films', 'progress', 'credits', 'nowhere']) {
		await page.goto(`${site}/${path}`);
		await page.waitForSelector('main h1:not(.unseen)');
		await settle(page);
		const wide = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
		if (wide > 0) problems.push(`/${path} is ${wide} px too wide on a ${name}`);
		await shot(page, `${name}-${path}`);
	}
	// Only where `pnpm gallery` has run: on other machines the page says that it's private.
	await page.goto(`${site}/gallery`);
	await page.waitForSelector('main li, .login');
	if (await page.locator('main li').count()) {
		await settle(page, 1200);
		await shot(page, `${name}-gallery`);
		await page.locator('main li button').first().click();
		await page.waitForSelector('dialog img, dialog video');
		await page.keyboard.press('ArrowRight');
		await settle(page, 600);
		await shot(page, `${name}-gallery-one`);
		await page.keyboard.press('Escape');
		await settle(page);
		if (await page.locator('dialog').count()) problems.push('The gallery’s full view stays open');
	} else console.log('  no gallery on this machine');
	if (process.argv[2] === 'car') {
		await page.context().close();
		continue;
	}
	await words(page, name);
	await lab(page, name);
	await course(page, name);

	await wheel(page, name);
	await page.context().close();
}
await browser.close();
await server.close();
for (const one of new Set(problems)) console.error(`Problem: ${one}`);
process.exit(problems.length ? 1 : 0);
