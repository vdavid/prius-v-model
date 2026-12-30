// Fills the site's gallery: `pnpm gallery`. It takes all pictures and films that we made (renders/ with their versions in git, and the private
// folders of the main clone), makes web sizes, uploads what's new to the private bucket, and writes the index there. The site shows it at once,
// without a deploy. `--dry` stops before the upload. Needs ffmpeg, ImageMagick, and `secret`.
//
// Others' photos are in some of them. So it uploads only after it has seen that the site gives nobody a file without a login, and that the
// bucket has no address of its own. What it says about the private pictures: private/gallery/texts.mjs. How the page reads the index: src/gallery.ts.
import { execFile, execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
	existsSync,
	mkdirSync,
	readFileSync,
	readdirSync,
	renameSync,
	rmSync,
	statSync,
	writeFileSync
} from 'node:fs';
import { availableParallelism } from 'node:os';
import { dirname, extname, join, relative } from 'node:path';
import { promisify } from 'node:util';
import { AREAS, renderTexts, tools } from './gallery-texts.mjs';
import { checkLocked, SITE } from './locked.mjs';

const run = promisify(execFile);
const dry = process.argv.includes('--dry');
const BUCKET = 'prius-gallery';
const wrangler = readFileSync(join(import.meta.dirname, '../wrangler.jsonc'), 'utf8');
const ACCOUNT = wrangler.match(/"account_id": "(\w+)"/)[1];
/** Raise it when the sizes below change. */
const RECIPE = 1;
const SMALL = '640x1000>';
const LARGE = 2000;
/** Less than this share of pixels that differ isn't a new version, only a render made once more. */
const REAL = 0.004;

const git = (...args) =>
	execFileSync('git', args, { cwd: import.meta.dirname, encoding: 'utf8', maxBuffer: 1e9 });
const main = dirname(git('rev-parse', '--path-format=absolute', '--git-common-dir').trim());
const cache = join(main, 'web/.cache-gallery');
mkdirSync(cache, { recursive: true });
const textsOf = (await import(join(main, 'private/gallery/texts.mjs'))).texts(tools);

const hash = (data) => createHash('sha256').update(data).digest('hex').slice(0, 20);
async function each(list, work, most = availableParallelism()) {
	const queue = [...list.entries()];
	const out = [];
	await Promise.all(
		Array.from({ length: most }, async () => {
			for (let next; (next = queue.shift());) out[next[0]] = await work(next[1]);
		})
	);
	return out;
}
const making = new Map();
/** Makes a file once. It only gets its name when it's whole. */
function make(name, work) {
	if (!making.has(name))
		making.set(
			name,
			(async () => {
				const path = join(cache, name);
				if (!existsSync(path)) {
					const draft = join(cache, `draft-${name}`);
					await work(draft);
					renameSync(draft, path);
				}
				return name;
			})()
		);
	return making.get(name);
}

// ---------------------------------------------------------------- What there is

const COPY = 'copies of others that are here';
const left = new Map();
const leave = (why) => left.set(why, (left.get(why) ?? 0) + 1);
const same = (one, other) => {
	let off = 0;
	for (let k = 0; k < one.length; k++) if (Math.abs(one[k] - other[k]) > 10) off++;
	return off / one.length < REAL;
};
/** The picture as 400 x 300 gray dots, to compare versions. */
const dots = async (path) =>
	(
		await run(
			'magick',
			[path, '-resize', '400x300!', '-colorspace', 'Gray', '-depth', '8', 'gray:-'],
			{ encoding: 'buffer', maxBuffer: 1e7 }
		)
	).stdout;

/** Every version of each of our renders, as `main` has them. */
async function renders() {
	const files = git('ls-tree', '-r', '--name-only', '--full-tree', 'main', 'renders')
		.trim()
		.split('\n');
	return each(
		files.filter((one) => /\.(webp|png|jpg)$/.test(one)),
		async (path) => {
			const log = git(
				'log',
				'main',
				'--format=%H%x09%aI%x09%s',
				'--diff-filter=AM',
				'--',
				`:/${path}`
			);
			const versions = [];
			let before;
			for (const line of log.trim().split('\n').reverse()) {
				const [commit, time, text] = line.split('\t');
				const data = execFileSync('git', ['cat-file', 'blob', `${commit}:${path}`], {
					cwd: main,
					maxBuffer: 1e9
				});
				const key = hash(data);
				const name = await make(`${key}${extname(path)}`, (to) => writeFileSync(to, data));
				const source = join(cache, name);
				const now = await dots(source);
				if (before && same(before, now)) {
					leave('renders made once more, with hardly any change');
					continue;
				}
				before = now;
				versions.push({ key, source, time, text });
			}
			const name = path.slice('renders/'.length).replace(/\.\w+$/, '');
			return { id: path, ...renderTexts(name), versions };
		}
	);
}

/** What lies in the private folders. A file has two times: when it was first there, and when it was last written. */
function ours() {
	const items = new Map();
	const seen = new Set();
	for (const folder of ['videos', 'compare', 'posts']) {
		const files = readdirSync(join(main, 'private', folder), {
			recursive: true,
			withFileTypes: true
		})
			.filter((one) => one.isFile() && !one.name.startsWith('.'))
			.map((one) => join(one.parentPath, one.name))
			.sort();
		for (const source of files) {
			const path = relative(join(main, 'private'), source);
			const { out, series, stage, still, text = '', ...rest } = textsOf(path);
			if (out) {
				leave(out);
				continue;
			}
			const key = hash(readFileSync(source));
			if (seen.has(key)) {
				leave(COPY);
				continue;
			}
			seen.add(key);
			const { birthtimeMs, mtimeMs } = statSync(source);
			const version = { key, source, time: new Date(mtimeMs).toISOString(), text, still, stage };
			// Written again later: with changes, or only once more. Nothing says which, so the time is a guess.
			if (Math.abs(mtimeMs - birthtimeMs) > 120000)
				version.first = new Date(birthtimeMs).toISOString();
			const id = `private/${series ?? path}`;
			const item = items.get(id) ?? { id, ...rest, versions: [] };
			items.set(id, item);
			item.versions.push({ ...version, path: `private/${path}` });
			item.versions.sort((a, b) => a.stage - b.stage);
		}
	}
	return [...items.values()];
}

// ---------------------------------------------------------------- Web sizes

const resize = (source, size, quality) => (to) =>
	run('magick', [source, '-strip', '-resize', size, '-quality', quality, `webp:${to}`]);
async function picture({ key, source }) {
	const { stdout } = await run('magick', ['identify', '-format', '%w %h', `${source}[0]`]);
	const [w, h] = stdout.split(' ').map(Number);
	const small = await make(`${key}-s${RECIPE}.webp`, resize(source, SMALL, '80'));
	const full = await make(`${key}${extname(source).toLowerCase()}`, (to) =>
		writeFileSync(to, readFileSync(source))
	);
	const light = Math.max(w, h) <= LARGE && statSync(source).size < 700000;
	const large = light
		? full
		: await make(`${key}-l${RECIPE}.webp`, resize(source, `${LARGE}x${LARGE}>`, '86'));
	return { w, h, small, large, full };
}
const ffmpeg = (...args) => run('ffmpeg', ['-v', 'error', '-y', ...args]);
async function film({ key, source, still }) {
	const { stdout } = await run('ffprobe', [
		...['-v', 'error', '-select_streams', 'v:0', '-of', 'json'],
		...['-show_entries', 'stream=width,height:format=duration', source]
	]);
	const { streams, format } = JSON.parse(stdout);
	const [{ width: w, height: h }] = streams;
	const seconds = Number(format.duration);
	const full = await make(`${key}-v${RECIPE}.mp4`, (to) =>
		ffmpeg(
			...['-i', source, '-an', '-map_metadata', '-1', '-c:v', 'libx264', '-preset', 'slow'],
			...['-crf', '25', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-f', 'mp4', to]
		)
	);
	const at = String(still ?? seconds * 0.7);
	const shot = (name, size) =>
		make(name, async (to) => {
			await ffmpeg(
				'-ss',
				at,
				'-i',
				source,
				'-frames:v',
				'1',
				'-f',
				'image2',
				'-c:v',
				'png',
				`${to}.png`
			);
			await resize(`${to}.png`, size, '82')(to);
			rmSync(`${to}.png`);
		});
	const small = await shot(`${key}-s${RECIPE}.webp`, SMALL);
	return { w, h, seconds, small, large: await shot(`${key}-l${RECIPE}.webp`, '1920x'), full };
}

const items = [...(await renders()), ...ours()];
await each(
	items.flatMap(({ kind, versions }) => versions.map((one) => ({ kind, one }))),
	async ({ kind, one }) => Object.assign(one, await (kind === 'video' ? film : picture)(one)),
	Math.ceil(availableParallelism() / 2)
);
for (const item of items)
	item.versions = item.versions.map(({ key, source: _, still: __, stage: ___, ...rest }) => ({
		v: key.slice(0, 8),
		...rest
	}));
const when = ({ versions }) => Date.parse(versions.at(-1).time);
items.sort((a, b) => when(b) - when(a));
const index = {
	made: new Date().toISOString(),
	areas: AREAS,
	items,
	left: [...left].filter(([why]) => why !== 'not a picture').map(([why, count]) => ({ why, count }))
};
writeFileSync(join(cache, 'index.json'), JSON.stringify(index));

const wanted = new Set(
	items.flatMap(({ versions }) =>
		versions.flatMap(({ small, large, full }) => [small, large, full])
	)
);
const size = [...wanted].reduce((sum, name) => sum + statSync(join(cache, name)).size, 0);
const count = (kind) => items.filter((one) => one.kind === kind).length;
const all = items.reduce((sum, { versions }) => sum + versions.length, 0);
console.log(
	`${items.length} in the gallery: ${count('video')} films, ${count('photo')} beside photos, ${count('render')} renders. With their versions ${all}.`
);
console.log(`Left out: ${[...left].map(([why, n]) => `${n} ${why}`).join('; ')}.`);
console.log(`${wanted.size} files, ${(size / 1e6).toFixed(0)} MB`);
for (const name of readdirSync(cache))
	if (!wanted.has(name) && name !== 'index.json' && !making.has(name)) rmSync(join(cache, name));
if (dry) process.exit();

// ---------------------------------------------------------------- Is it shut?

const token = execFileSync('secret', ['CLOUDFLARE_API_TOKEN'], { encoding: 'utf8' }).trim();
const api = `https://api.cloudflare.com/client/v4/accounts/${ACCOUNT}/r2/buckets/${BUCKET}`;
/** Cloudflare takes 1,200 calls in five minutes, and others need some of them too. */
async function call(path, options = {}) {
	for (let wait = 5; ; wait *= 2) {
		const headers = { Authorization: `Bearer ${token}`, ...options.headers };
		const response = await fetch(`${api}${path}`, { ...options, headers });
		if (response.ok) return response.json();
		if ((response.status !== 429 && response.status < 500) || wait > 200)
			throw new Error(
				`${options.method ?? 'GET'} ${path}: ${response.status} ${(await response.text()).slice(0, 200)}`
			);
		await new Promise((go) => setTimeout(go, wait * 1000));
	}
}
const { result: open } = await call('/domains/managed');
const { result: own } = await call('/domains/custom');
if (open.enabled || own.domains.length)
	throw new Error(
		'The bucket has a public address. Take it away first: infra repo, cloudflare/access-apps.tf.'
	);

checkLocked([...wanted][0], SITE, true);
console.log('Without a login, and with a made-up one, the site gives nothing out');

// ---------------------------------------------------------------- To the bucket

const TYPES = {
	'.webp': 'image/webp',
	'.png': 'image/png',
	'.jpg': 'image/jpeg',
	'.jpeg': 'image/jpeg',
	'.mp4': 'video/mp4',
	'.json': 'application/json'
};
const there = new Set();
for (let cursor = ''; ;) {
	const next = cursor && `&cursor=${encodeURIComponent(cursor)}`;
	const { result, result_info } = await call(`/objects?per_page=1000${next}`);
	for (const { key } of result) there.add(key);
	cursor = result_info?.is_truncated ? result_info.cursor : '';
	if (!cursor) break;
}
const put = (name) =>
	call(`/objects/${name}`, {
		method: 'PUT',
		body: readFileSync(join(cache, name)),
		headers: { 'Content-Type': TYPES[extname(name)] }
	});
const fresh = [...wanted].filter((name) => !there.has(name));
await each(fresh, put, 5);
await put('index.json');
// Only now, since the page needs them for as long as the old index is there.
const old = [...there].filter((name) => name !== 'index.json' && !wanted.has(name));
await each(old, (name) => call(`/objects/${name}`, { method: 'DELETE' }), 5);
console.log(`Uploaded ${fresh.length}, deleted ${old.length}. ${SITE}/gallery`);
