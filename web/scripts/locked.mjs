// Asks for the gallery in all the ways that must not work: without a login and with made-up ones, by odd spellings of its paths, in pieces,
// and by other methods. `pnpm locked` asks the site. `pnpm locked http://127.0.0.1:8787` asks a Worker on this machine (`wrangler dev`), where
// no Access stands before it, so that shows whether the Worker holds alone.
//
// A spelling that isn't below /gallery/ may get the site's public page, which says nothing. So this looks at what comes: only a login, a no, or
// that page passes.
import { execFileSync } from 'node:child_process';
import { generateKeyPairSync, sign } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export const SITE = 'https://prius.veszelovszki.com';
const wrangler = readFileSync(join(import.meta.dirname, '../wrangler.jsonc'), 'utf8');
const TEAM = wrangler.match(/"ACCESS_TEAM": "([^"]+)"/)[1];
const AUD = wrangler.match(/"ACCESS_AUD": "([^"]+)"/)[1];

/** Everything right but the signature, with a key id that Access really has. */
function forgeries(kid) {
	const { privateKey } = generateKeyPairSync('rsa', { modulusLength: 2048 });
	const part = (data) => Buffer.from(JSON.stringify(data)).toString('base64url');
	const now = Math.floor(Date.now() / 1000);
	const claims = part({
		aud: [AUD],
		iss: TEAM,
		email: 'somebody@example.com',
		iat: now,
		nbf: now,
		exp: now + 3600
	});
	const signed = `${part({ alg: 'RS256', kid, typ: 'JWT' })}.${claims}`;
	return {
		'signed by us': `${signed}.${sign('sha256', Buffer.from(signed), privateKey).toString('base64url')}`,
		unsigned: `${part({ alg: 'none', kid })}.${claims}.`,
		nonsense: 'a.b.c'
	};
}

/** Throws at the first answer that gives something out. `file` is one that's in the bucket, or will be. `quick` asks only for the plain paths. */
export function checkLocked(file = 'index.json', site = SITE, quick = false) {
	const curl = (...args) =>
		execFileSync('curl', ['-s', '--path-as-is', '--max-time', '30', ...args], {
			encoding: 'latin1',
			maxBuffer: 1e8
		});
	// This machine may still remember that the host didn't exist.
	const host = new URL(SITE).host;
	const address =
		site === SITE &&
		execFileSync('dig', ['+short', '@1.1.1.1', host], { encoding: 'utf8' })
			.trim()
			.split('\n')
			.at(-1);
	const to = address ? ['--resolve', `${host}:443:${address}`] : [];
	const [{ kid }] = JSON.parse(curl(`${TEAM}/cdn-cgi/access/certs`)).keys;
	const paths = [
		...[
			'/gallery',
			'/gallery/',
			'/gallery/files/',
			'/gallery/nothing',
			'/gallery/files/index.json',
			`/gallery/files/${file}`
		],
		...[
			'//gallery/files/index.json',
			'/gallery//files/index.json',
			'/Gallery/files/index.json',
			'/GALLERY/FILES/index.json'
		],
		...[
			'/gallery%2Ffiles%2Findex.json',
			'/%67allery/files/index.json',
			'/gallery/files%2Findex.json',
			'/%2Fgallery/files/index.json'
		],
		...[
			'/./gallery/files/index.json',
			'/gallery/./files/index.json',
			'/car/../gallery/files/index.json',
			'/gallery/files/../files/index.json'
		],
		...[
			'/car/%2e%2e/gallery/files/index.json',
			'/gallery;x/files/index.json',
			'/gallery/files/index.json?x=1',
			'/gallery\\files\\index.json'
		],
		// The films' paths get to the same script, and past its lock.
		...[
			'/films/../gallery/files/index.json',
			'/films/%2e%2e/gallery/files/index.json',
			'/films/..%2Fgallery%2Ffiles%2Findex.json',
			'/films/gallery/files/index.json',
			'/films//gallery/files/index.json',
			'/films/index.json'
		],
		// The Hungarian pages have no gallery, so these are only the public page.
		...['/hu/gallery', '/hu/gallery/', '/hu/gallery/files/index.json'],
		...['/index.json', '/files/index.json', '/gallery.html', '/gallery/index.html']
	];
	const ways = {
		plain: [],
		HEAD: ['-I'],
		Range: ['-H', 'Range: bytes=0-99'],
		POST: ['-X', 'POST', '-d', 'x'],
		OPTIONS: [
			'-X',
			'OPTIONS',
			'-H',
			'Origin: https://example.com',
			'-H',
			'Access-Control-Request-Method: GET'
		],
		'another host': [
			'-H',
			'X-Forwarded-Host: example.com',
			'-H',
			'X-Original-URL: /gallery/files/index.json'
		],
		...Object.fromEntries(
			Object.entries(forgeries(kid)).flatMap(([name, token]) => [
				[`header ${name}`, ['-H', `Cf-Access-Jwt-Assertion: ${token}`]],
				[`cookie ${name}`, ['-H', `Cookie: CF_Authorization=${token}`]]
			])
		)
	};
	if (quick) paths.length = 6;
	const tally = {};
	for (const path of paths)
		for (const [way, args] of Object.entries(ways)) {
			const answer = curl(
				...to,
				...args,
				'-w',
				'\n%{http_code} %{redirect_url} %{content_type}',
				site + path
			);
			const at = answer.lastIndexOf('\n');
			const [code, onto, type] = answer.slice(at + 1).split(' ');
			const body = answer.slice(0, at);
			const inside = /^\/gallery\//.test(path);
			const kind =
				code === '302' && onto.startsWith(`${TEAM}/`)
					? 'login'
					: ['400', '403', '404', '405'].includes(code)
						? 'no'
						: code.startsWith('3') && onto.startsWith(site)
							? 'moved'
							: code === '200' &&
								  type?.startsWith('text/html') &&
								  (way === 'HEAD' || body.includes('<title>Prius Plus</title>')) &&
								  !inside
								? 'public page'
								: undefined;
			if (!kind || (site === SITE && path === '/gallery' && kind === 'public page'))
				throw new Error(`${path} (${way}) answers ${code} ${type}: ${body.slice(0, 80)}`);
			tally[kind] = (tally[kind] ?? 0) + 1;
		}
	return tally;
}

if (import.meta.main) console.log('Nothing comes out:', checkLocked(undefined, process.argv[2]));
