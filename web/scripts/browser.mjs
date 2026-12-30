/** The newest headless Chromium that Playwright has put on this machine, or the one in CHROME. */
import { readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

export function browserPath() {
	if (process.env.CHROME) return process.env.CHROME;
	const cache = join(homedir(), 'Library/Caches/ms-playwright');
	const newest = readdirSync(cache)
		.filter((name) => name.startsWith('chromium_headless_shell-'))
		.sort((a, b) => a.split('-')[1] - b.split('-')[1])
		.at(-1);
	const inner = readdirSync(join(cache, newest)).find((name) => name.startsWith('chrome'));
	return join(
		cache,
		newest,
		inner,
		readdirSync(join(cache, newest, inner)).find((name) =>
			/^(chrome-)?headless[-_]shell$/.test(name)
		)
	);
}
