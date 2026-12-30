/** Who gets at the gallery's files: only a token that Access signed, for this app, for the one person. */
import { beforeAll, expect, test, vi } from 'vitest';
import worker, { allowed, type Env } from './index.ts';

const team = 'https://team.example';
const now = Date.now();
const good = {
	aud: ['gallery'],
	iss: team,
	email: 'me@example.com',
	exp: now / 1000 + 600,
	nbf: now / 1000 - 5
};
const get = vi.fn(async () => ({ body: new Response('secret').body!, size: 6, httpEtag: '"x"' }));
const env: Env = {
	ASSETS: { fetch: async () => new Response('page') },
	GALLERY: { get },
	ACCESS_TEAM: team,
	ACCESS_AUD: 'gallery',
	GALLERY_EMAIL: 'me@example.com'
};
const algorithm = {
	name: 'RSASSA-PKCS1-v1_5',
	hash: 'SHA-256',
	modulusLength: 2048,
	publicExponent: new Uint8Array([1, 0, 1])
};
const text = (data: Uint8Array | string) => Buffer.from(data).toString('base64url');
let real: CryptoKeyPair;
let other: CryptoKeyPair;

async function sign(
	claims: object,
	key = real.privateKey,
	head: object = { alg: 'RS256', kid: 'k1' }
) {
	const body = `${text(JSON.stringify(head))}.${text(JSON.stringify(claims))}`;
	const signature = await crypto.subtle.sign(algorithm.name, key, new TextEncoder().encode(body));
	return `${body}.${text(new Uint8Array(signature))}`;
}
beforeAll(async () => {
	real = await crypto.subtle.generateKey(algorithm, true, ['sign', 'verify']);
	other = await crypto.subtle.generateKey(algorithm, true, ['sign', 'verify']);
	const jwk = await crypto.subtle.exportKey('jwk', real.publicKey);
	vi.stubGlobal('fetch', async () => Response.json({ keys: [{ ...jwk, kid: 'k1' }] }));
});

test('the right token opens it, and the right one only', async () => {
	expect(await allowed(await sign(good), env)).toBe(true);
	const { exp: _, ...endless } = good;
	const { email: __, ...nameless } = good;
	const wrong: Record<string, string | null> = {
		none: null,
		empty: '',
		'not a token': 'a.b.c',
		'signed by somebody else': await sign(good, other.privateKey),
		'of a key nobody knows': await sign(good, real.privateKey, { alg: 'RS256', kid: 'k2' }),
		unsigned: `${text('{"alg":"none","kid":"k1"}')}.${text(JSON.stringify(good))}.`,
		'signed another way': await sign(good, real.privateKey, { alg: 'HS256', kid: 'k1' }),
		'for the site and not the gallery': await sign({ ...good, aud: ['site'] }),
		'of another team': await sign({ ...good, iss: 'https://other.example' }),
		'of somebody else': await sign({ ...good, email: 'you@example.com' }),
		'without a name': await sign(nameless),
		'run out': await sign({ ...good, exp: now / 1000 - 1 }),
		'without an end': await sign(endless),
		'not yet': await sign({ ...good, nbf: now / 1000 + 600 })
	};
	const [head, , signature] = (await sign({ ...good, email: 'you@example.com' })).split('.');
	wrong['changed after signing'] = `${head}.${text(JSON.stringify(good))}.${signature}`;
	for (const [name, token] of Object.entries(wrong))
		expect(await allowed(token, env), name).toBe(false);
});
test('without its settings it lets nobody in', async () => {
	const token = await sign(good);
	for (const one of ['GALLERY_EMAIL', 'ACCESS_AUD', 'ACCESS_TEAM'] as const)
		expect(await allowed(token, { ...env, [one]: undefined } as unknown as Env), one).toBe(false);
});
test('the bucket isn’t even asked without a token', async () => {
	const ask = (path: string, token?: string) =>
		worker.fetch(
			new Request(`https://site.example${path}`, {
				headers: token ? { 'Cf-Access-Jwt-Assertion': token } : {}
			}),
			env
		);
	for (const path of [
		'/gallery/',
		'/gallery/files/index.json',
		'/gallery/files/a.webp',
		'/gallery/nothing'
	]) {
		expect((await ask(path)).status, path).toBe(403);
		expect((await ask(path, await sign(good, other.privateKey))).status, path).toBe(403);
	}
	expect(get).not.toHaveBeenCalled();
	const token = await sign(good);
	const response = await ask('/gallery/files/a.webp', token);
	expect([response.status, await response.text()]).toEqual([200, 'secret']);
	expect((await ask('/gallery/files/../a', token)).status).toBe(404);
});
