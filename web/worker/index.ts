/**
 * Serves the gallery's files from a private bucket, and nothing else: all other paths are static files that never get here. Cloudflare Access
 * guards /gallery on its own. This checks its token once more, so the files stay shut even if somebody removes that rule, or gets a request
 * past it: signature, audience, issuer, time, and whose it is. Anything missing or odd is a no.
 */
interface Found {
	body?: ReadableStream;
	size: number;
	range?: { offset?: number; length?: number; suffix?: number };
	httpEtag: string;
	httpMetadata?: { contentType?: string };
}
export interface Env {
	ASSETS: { fetch(request: Request): Promise<Response> };
	GALLERY: {
		get(key: string, options: { range: Headers; onlyIf: Headers }): Promise<Found | null>;
	};
	/** `https://….cloudflareaccess.com`, and the audience tag of the gallery's own Access app. */
	ACCESS_TEAM: string;
	ACCESS_AUD: string;
	/** The one who may see it. A Worker secret, so that no address is in git. Without it, nobody may. */
	GALLERY_EMAIL?: string;
}

type Key = JsonWebKey & { kid?: string };
let keys: { from: string; until: number; list: Key[] } | undefined;
async function keyOf(team: string, kid: string, now: number): Promise<Key | undefined> {
	const known =
		keys?.from === team && now < keys.until ? keys.list.find((one) => one.kid === kid) : undefined;
	if (known) return known;
	// A made-up id mustn't make us ask each time.
	if (keys?.from === team && now < keys.until - 3540000) return undefined;
	const response = await fetch(`${team}/cdn-cgi/access/certs`);
	if (!response.ok) return undefined;
	const { keys: list } = (await response.json()) as { keys: Key[] };
	keys = { from: team, until: now + 3600000, list };
	return list.find((one) => one.kid === kid);
}

const bytes = (text: string) =>
	Uint8Array.from(atob(text.replaceAll('-', '+').replaceAll('_', '/')), (one) => one.charCodeAt(0));
const open = (text: string) =>
	JSON.parse(new TextDecoder().decode(bytes(text))) as Record<string, unknown>;

export async function allowed(token: string | null, env: Env, now = Date.now()): Promise<boolean> {
	const { ACCESS_TEAM: team, ACCESS_AUD: audience, GALLERY_EMAIL: email } = env;
	if (!token || !team || !audience || !email) return false;
	try {
		const [head, body, signature, ...more] = token.split('.');
		if (!head || !body || !signature || more.length) return false;
		const { alg, kid } = open(head);
		if (alg !== 'RS256' || typeof kid !== 'string') return false;
		const jwk = await keyOf(team, kid, now);
		if (!jwk) return false;
		const key = await crypto.subtle.importKey(
			'jwk',
			{ kty: jwk.kty, n: jwk.n, e: jwk.e },
			{ name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' },
			false,
			['verify']
		);
		const signed = new TextEncoder().encode(`${head}.${body}`);
		if (!(await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, bytes(signature), signed)))
			return false;
		const { aud, iss, exp, nbf, email: whose } = open(body);
		const seconds = now / 1000;
		return (
			(Array.isArray(aud) ? aud : [aud]).includes(audience) &&
			iss === team &&
			typeof exp === 'number' &&
			exp > seconds &&
			(nbf === undefined || (typeof nbf === 'number' && nbf <= seconds + 60)) &&
			typeof whose === 'string' &&
			whose.toLowerCase() === email.trim().toLowerCase()
		);
	} catch {
		return false;
	}
}

const HEADERS = {
	'X-Robots-Tag': 'noindex',
	'X-Content-Type-Options': 'nosniff',
	'Referrer-Policy': 'no-referrer',
	'Cross-Origin-Resource-Policy': 'same-origin',
	'Content-Security-Policy':
		"default-src 'none'; img-src 'self'; media-src 'self'; style-src 'unsafe-inline'"
};
const say = (status: number) =>
	new Response(status === 403 ? 'This needs a login.' : 'Not here.', {
		status,
		headers: { ...HEADERS, 'Cache-Control': 'no-store' }
	});

export default {
	async fetch(request: Request, env: Env): Promise<Response> {
		if (!(await allowed(request.headers.get('Cf-Access-Jwt-Assertion'), env))) return say(403);
		const { pathname } = new URL(request.url);
		// The page itself is one of the static ones, and has nothing private in it.
		if (pathname === '/gallery/') return env.ASSETS.fetch(request);
		if (!['GET', 'HEAD'].includes(request.method)) return say(405);
		const name = pathname.match(/^\/gallery\/files\/([\w-]+\.\w+)$/)?.[1];
		if (!name) return say(404);
		const found = await env.GALLERY.get(name, { range: request.headers, onlyIf: request.headers });
		if (!found) return say(404);
		const headers = new Headers({
			...HEADERS,
			'Content-Type': found.httpMetadata?.contentType ?? 'application/octet-stream',
			'Accept-Ranges': 'bytes',
			ETag: found.httpEtag,
			// A file's name has its content's hash in it. The index changes.
			'Cache-Control':
				name === 'index.json' ? 'private, no-cache' : 'private, max-age=31536000, immutable'
		});
		if (!found.body) return new Response(null, { status: 304, headers });
		let status = 200;
		if (request.headers.has('Range') && found.range) {
			const { offset, length, suffix } = found.range;
			const from = suffix === undefined ? (offset ?? 0) : Math.max(0, found.size - suffix);
			const long = suffix === undefined ? (length ?? found.size - from) : found.size - from;
			headers.set('Content-Range', `bytes ${from}-${from + long - 1}/${found.size}`);
			headers.set('Content-Length', String(long));
			status = 206;
		} else headers.set('Content-Length', String(found.size));
		return new Response(request.method === 'HEAD' ? null : found.body, { status, headers });
	}
};
