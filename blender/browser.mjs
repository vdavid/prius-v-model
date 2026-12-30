/** The headless Chromium that Playwright keeps, and a page in it that serves only what it's given, three.js, and `materials/`. */
import { createServer } from 'node:http';
import { readFileSync, readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import puppeteer from 'puppeteer-core';

const three = dirname(dirname(createRequire(import.meta.url).resolve('three')));

function browserPath() {
	const cache = join(homedir(), 'Library/Caches/ms-playwright');
	const newest = readdirSync(cache).filter((d) => d.startsWith('chromium_headless_shell-')).sort((a, b) => a.split('-')[1] - b.split('-')[1]).at(-1);
	if (!newest) throw new Error('No headless Chromium: run `npx playwright install chromium-headless-shell`');
	const folder = join(cache, newest);
	const inner = readdirSync(folder).find((d) => d.startsWith('chrome'));
	return join(folder, inner, readdirSync(join(folder, inner)).find((f) => /^(chrome-)?headless[-_]shell$/.test(f)));
}

/** Opens `html`, which sets `window.ready` when it is, and hands its tab to `work`. `files`: address to path on disk. */
export async function withPage(html, files, work) {
	const server = createServer((request, response) => {
		const path = request.url.split('?')[0];
		if (path === '/') return response.setHeader('content-type', 'text/html').end(html);
		try {
			if (Object.hasOwn(files, path)) return response.end(readFileSync(files[path]));
			if (/^\/materials\/[\w-]+\.(mjs|glb)$/.test(path)) {
				if (path.endsWith('.mjs')) response.setHeader('content-type', 'text/javascript');
				return response.end(readFileSync(join(import.meta.dirname, '..', path)));
			}
			if (/^\/three\/[\w./-]+\.js$/.test(path) && !path.includes('..')) {
				response.setHeader('content-type', 'text/javascript');
				return response.end(readFileSync(join(three, path.slice('/three/'.length))));
			}
		} catch (error) {
			console.error(`${path}: ${error.message}`);
		}
		response.writeHead(404).end();
	});
	await new Promise((done) => server.listen(0, '127.0.0.1', done));
	const browser = await puppeteer.launch({ executablePath: browserPath(), headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
	try {
		const tab = await browser.newPage();
		let failed;
		tab.on('pageerror', (error) => console.error((failed = error)));
		tab.on('console', (m) => m.type() === 'error' && !m.text().includes('404') && console.error(m.text()));
		await tab.goto(`http://127.0.0.1:${server.address().port}/`);
		await tab.waitForFunction('window.ready').catch((error) => {
			throw failed ?? error;
		});
		return await work(tab);
	} finally {
		await browser.close();
		server.close();
	}
}
