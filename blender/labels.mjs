/**
 * Draws the labels: `node labels.mjs [word]` turns each labels/<id>.svg whose name has the word (or all that changed) into
 * labels/made/<id>.webp, puts it into the .glb files that already have that label, and draws the board, renders/labels.webp.
 * This car's plate, VIN, and model code come from labels/car.json, their only place. See labels/CLAUDE.md.
 */
import { createHash } from 'node:crypto';
import { existsSync, globSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { TextureInfo } from '@gltf-transform/core';
import { EXTTextureWebP } from '@gltf-transform/extensions';

const root = join(import.meta.dirname, '..');
const folder = join(root, 'labels');
const made = join(folder, 'made');
const car = JSON.parse(readFileSync(join(folder, 'car.json'), 'utf8'));

/** What a label's file says: its size in mm, and the facts in its <metadata>. */
export function read(id) {
	const svg = readFileSync(join(folder, `${id}.svg`), 'utf8');
	const [, , wide, high] = svg.match(/viewBox="([^"]+)"/)[1].split(/[ ,]+/).map(Number);
	const about = JSON.parse(svg.match(/<metadata>([\s\S]*?)<\/metadata>/)[1]);
	return { id, svg, wide, high, ...about };
}

export const ids = () => globSync(join(folder, '*.svg')).map((file) => basename(file, '.svg')).filter((id) => id !== 'symbols').sort();

/** The drawing with its placeholders filled in, the shared signs in it, and what nobody could read as blurred bars. */
export function drawing({ svg, id }) {
	let seed = parseInt(createHash('md5').update(id).digest('hex').slice(0, 8), 16);
	const random = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
	const values = (tag) => Object.fromEntries([...tag.matchAll(/(\w+)="([^"]*)"/g)].map(([, name, value]) => [name, Number.isNaN(Number(value)) ? value : Number(value)]));
	const signs = readFileSync(join(folder, 'symbols.svg'), 'utf8').replace(/<svg[^>]*>|<\/svg>/g, '');
	return svg
		.replace(/<metadata>[\s\S]*?<\/metadata>/, () => `<defs>${signs}<filter id="blur" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="0.28"/></filter></defs>`)
		.replace(/\{\{(\w+)\}\}/g, (_, name) => car[name])
		// Rows that can't be read in any photo: words' lengths only, out of focus.
		.replace(/<unread [^>]*\/>/g, (tag) => {
			const { x, y, width, size = 1.6, lines = 1, step = size * 1.35, color = '#1a1a1a' } = values(tag);
			let bars = '';
			for (let row = 0; row < lines; row++) {
				const stop = x + width * (row === lines - 1 && lines > 1 ? 0.6 : 0.92 + random() * 0.08);
				for (let at = x; at < stop - size * 0.4; ) {
					const long = Math.min(stop - at, size * (1 + random() * 3.2));
					bars += `<rect x="${at.toFixed(2)}" y="${(y + row * step - size * 0.62).toFixed(2)}" width="${long.toFixed(2)}" height="${(size * 0.55).toFixed(2)}"/>`;
					at += long + size * 0.45;
				}
			}
			return `<g fill="${color}" opacity="0.6" filter="url(#blur)">${bars}</g>`;
		})
		// A square code of dots. What it says isn't known, so it can't be scanned.
		.replace(/<code [^>]*\/>/g, (tag) => {
			const { x, y, size, color = '#1a1a1a' } = values(tag);
			const dot = size / 21;
			let dots = '';
			for (let i = 0; i < 441; i++) if (random() < 0.48) dots += `M${(x + (i % 21) * dot).toFixed(2)} ${(y + Math.floor(i / 21) * dot).toFixed(2)}h${dot.toFixed(2)}v${dot.toFixed(2)}h-${dot.toFixed(2)}z`;
			return `<path fill="${color}" d="${dots}" filter="url(#blur)"/>`;
		});
}

/** Pixels per mm: the smallest letters get 15 pixels, and no picture is longer than 2,048. */
export function sharpness({ svg, wide, high, sharp }) {
	const sizes = [...svg.matchAll(/font-size="([\d.]+)"/g)].map(([, value]) => Number(value));
	return Math.min(sharp ?? 15 / Math.min(2.5, ...sizes), 2048 / Math.max(wide, high));
}

/** Gives a glTF material the picture of its label. `label:<id>` is its name, in every model. */
export function stick(document, material, name) {
	const id = name.slice('label:'.length);
	const { metal, clear, gloss = 0.45 } = read(id);
	const image = readFileSync(join(made, `${id}.webp`));
	document.createExtension(EXTTextureWebP).setRequired(true);
	material.setBaseColorTexture(document.createTexture(name).setMimeType('image/webp').setImage(image)).setBaseColorFactor([1, 1, 1, 1]);
	material.getBaseColorTextureInfo().setWrapS(TextureInfo.WrapMode.CLAMP_TO_EDGE).setWrapT(TextureInfo.WrapMode.CLAMP_TO_EDGE);
	return material.setMetallicFactor(metal ? 1 : 0).setRoughnessFactor(gloss).setDoubleSided(false).setAlphaMode(clear ? 'BLEND' : 'OPAQUE');
}

async function draw(labels, out) {
	const { withPage } = await import('./browser.mjs');
	const files = Object.fromEntries(globSync(join(folder, 'fonts/*.woff2')).map((file) => [`/labels/fonts/${basename(file)}`, file]));
	const css = readFileSync(join(folder, 'label.css'), 'utf8');
	mkdirSync(out, { recursive: true });
	await withPage(`<!doctype html><style>${css} body{margin:0;background:none} svg{display:block}</style><body><script>window.ready = true</script>`, files, async (tab) => {
		for (const label of labels) {
			const scale = sharpness(label);
			const [width, height] = [Math.max(8, Math.round(label.wide * scale)), Math.max(8, Math.round(label.high * scale))];
			await tab.setViewport({ width, height });
			await tab.evaluate(async (svg, width, height) => {
				document.body.innerHTML = svg;
				const one = document.querySelector('svg');
				one.setAttribute('width', width);
				one.setAttribute('height', height);
				one.setAttribute('preserveAspectRatio', 'none');
				one.getBoundingClientRect();
				await document.fonts.ready;
			}, drawing(label), width, height);
			writeFileSync(join(out, `${label.id}.webp`), await tab.screenshot({ type: 'webp', quality: 88, omitBackground: true, clip: { x: 0, y: 0, width, height } }));
		}
	});
}

/** Puts other pictures into a .glb, and leaves all else as it is, to the byte. Returns null when it has none of these labels. */
export function restick(bytes, pictures) {
	const end = 20 + bytes.readUInt32LE(12);
	const json = JSON.parse(bytes.subarray(20, end));
	const swaps = new Map((json.images ?? []).filter(({ name }) => pictures.has(name)).map(({ name, bufferView }) => [bufferView, pictures.get(name)]));
	if (!swaps.size) return null;
	const old = bytes.subarray(end + 8);
	const parts = [];
	let at = 0;
	json.bufferViews.forEach((view, k) => {
		// A packed view is a promise of its size, and its bytes are where the extension says.
		const where = view.extensions?.EXT_meshopt_compression ?? view;
		const data = swaps.get(k) ?? old.subarray(where.byteOffset ?? 0, (where.byteOffset ?? 0) + where.byteLength);
		const padded = Buffer.alloc(Math.ceil(data.length / 8) * 8);
		data.copy(padded);
		Object.assign(where, { byteOffset: at, byteLength: data.length });
		parts.push(padded);
		at += padded.length;
	});
	json.buffers[0].byteLength = at;
	const text = Buffer.from(JSON.stringify(json));
	const head = Buffer.alloc(Math.ceil(text.length / 4) * 4, ' ');
	text.copy(head);
	const [front, middle] = [Buffer.alloc(20), Buffer.alloc(8)];
	[0x46546c67, 2, 28 + head.length + at, head.length, 0x4e4f534a].forEach((value, k) => front.writeUInt32LE(value, k * 4));
	[at, 0x004e4942].forEach((value, k) => middle.writeUInt32LE(value, k * 4));
	return Buffer.concat([front, head, middle, ...parts]);
}

const taken = (from, labels) => new Map(labels.map(({ id }) => [`label:${id}`, readFileSync(join(from, `${id}.webp`))]));

async function board(labels) {
	const { withPage } = await import('./browser.mjs');
	const files = Object.fromEntries(labels.map(({ id }) => [`/${id}.webp`, join(made, `${id}.webp`)]));
	const words = { real: 'read', partly: 'partly read', unread: 'not read' };
	const cards = labels.map(({ id, wide, high, read: grade, dark }) => {
		const scale = Math.min(300 / wide, 190 / high);
		return `<figure><div style="background:${dark ? '#333' : '#bbb'}"><img src="/${id}.webp" width="${wide * scale}" height="${high * scale}"></div><figcaption>${id}<br><small>${wide} x ${high} mm, ${words[grade]}</small></figcaption></figure>`;
	});
	const html = `<!doctype html><style>body{margin:16px;background:#e8e8e6;font:15px Helvetica;display:grid;grid-template-columns:repeat(6,1fr);gap:10px;width:1968px}figure{margin:0}div{height:206px;display:flex;align-items:center;justify-content:center;border-radius:4px}figcaption{padding:4px}small{color:#666}</style>${cards.join('')}<script>onload = () => (window.ready = true)</script>`;
	await withPage(html, files, async (tab) => {
		await tab.setViewport({ width: 2000, height: 800 });
		writeFileSync(join(root, 'renders/labels.webp'), await tab.screenshot({ type: 'webp', quality: 82, fullPage: true }));
	});
}

if (import.meta.filename === process.argv[1]) {
	const asked = process.argv.slice(2);
	const all = ids().map(read);
	const names = asked.filter((word) => !word.startsWith('--'));
	const now = (label) => createHash('md5').update(drawing(label) + readFileSync(join(folder, 'label.css')) + sharpness(label)).digest('hex');
	const listed = join(made, 'made.json');
	const before = existsSync(listed) ? JSON.parse(readFileSync(listed, 'utf8')) : {};
	const due = all.filter((label) => (names.length ? names.some((word) => label.id.includes(word)) : before[label.id] !== now(label) || !existsSync(join(made, `${label.id}.webp`))));
	await draw(due, made);
	writeFileSync(listed, `${JSON.stringify(Object.fromEntries(all.map((label) => [label.id, due.includes(label) ? now(label) : before[label.id]])), null, '\t')}\n`);
	const pictures = taken(made, due);
	for (const file of due.length ? globSync(join(root, 'assemblies/*/*.glb')) : []) {
		const result = restick(readFileSync(file), pictures);
		if (result) writeFileSync(file, result);
	}
	await board(all);
	console.log(`${due.length} of ${all.length} labels drawn: ${due.map(({ id }) => id).join(' ')}`);
}
