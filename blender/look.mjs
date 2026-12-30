/**
 * Puts photos of real parts beside our model from the same angle, as one sheet in private/compare/looks/:
 *
 *   node blender/look.mjs hybrid-battery              # each part of an assembly that has a photo in its `look` (docs/looks.md)
 *   node blender/look.mjs service-plug --angles       # a part from 16 sides beside its photo, to find `view`
 *   node blender/look.mjs hybrid-battery --before a.glb   # a third picture: how an older file looked. HEAD takes the one in git
 *   node blender/look.mjs --waiting                   # parts that have photos by their number on disk, and no comparison yet
 *   node blender/look.mjs front-strut --whole         # with the parts that hang on it, for a photo of the whole thing
 *
 * A photo with points or a camera in the assembly's photos.mjs is drawn from its own camera, with the whole assembly. Any other one shows
 * the part alone, without the parts that hang on it, from `view`: degrees around from the car's front to its left, degrees up, and roll.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, globSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, relative, resolve } from 'node:path';
import { withPage } from './browser.mjs';
import { open } from './gltf.mjs';
import { Matrix4 } from './matrix.mjs';
import { fit, shotOf } from './photos.mjs';
import { stills } from './stills.mjs';

const root = resolve(import.meta.dirname, '..');
const out = join(root, 'private/compare/looks');

const page = `<!doctype html><script>
const load = async (url) => createImageBitmap(await (await fetch(url)).blob());
window.sheet = async (rows, wide, tall) => {
	const columns = Math.max(...rows.map((row) => row.cells.length));
	const canvas = new OffscreenCanvas(columns * wide, rows.length * (tall + 30));
	const pen = canvas.getContext('2d');
	pen.fillStyle = '#8d9093';
	pen.fillRect(0, 0, canvas.width, canvas.height);
	for (const [r, { title, cells }] of rows.entries()) {
		for (const [c, { url, crop, name }] of cells.entries()) {
			const picture = await load(url);
			const [x, y, w, h] = crop ?? [0, 0, picture.width, picture.height];
			const by = Math.min((wide - 6) / w, tall / h);
			pen.drawImage(picture, x, y, w, h, c * wide + (wide - w * by) / 2, r * (tall + 30) + 28, w * by, h * by);
			pen.fillStyle = '#1b1e21';
			pen.font = '600 15px system-ui';
			pen.fillText((c ? '' : title + ': ') + name, c * wide + 8, r * (tall + 30) + 20);
		}
	}
	return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.86 })).arrayBuffer()).toBase64();
};
window.ready = true;
</script>`;

const systems = globSync(join(root, 'parts/*.json')).map((file) => JSON.parse(readFileSync(file, 'utf8'))).filter((one) => one.assemblies);
const parts = new Map(systems.flatMap((s) => s.assemblies.flatMap((a) => (a.parts ?? []).map((p) => [p.id, p]))));
const models = globSync(join(root, 'assemblies/*/*.glb')).filter((file) => !/\/(details|hardware)\//.test(file));

/** The file that has a part's nodes. */
async function fileOf(part) {
	for (const file of models) {
		if (!readFileSync(file).includes(`"name":"${part.nodes[0]}"`)) continue;
		return file;
	}
	throw new Error(`No model has ${part.nodes[0]}`);
}

const owners = new Map([...parts.values()].flatMap((p) => (p.nodes ?? []).map((node) => [node, p.id])));
/** `--whole`: what hangs on a part belongs to the picture. */
const whole = process.argv.includes('--whole');
const files = {};
const read = (file) => (files[file] ??= open(file));

/** The room that a part takes by itself: without what hangs on it, and with the library's shape when its node asks for one. */
async function room(file, name, id) {
	const { nodes } = await read(file);
	const box = { min: [9, 9, 9], max: [-9, -9, -9] };
	const add = (mesh, m) => {
		for (const one of mesh?.listPrimitives() ?? []) {
			const at = one.getAttribute('POSITION');
			for (let i = 0, p = []; i < at.getCount(); i++) {
				at.getElement(i, p);
				for (let k = 0; k < 3; k++) {
					const v = m[k] * p[0] + m[4 + k] * p[1] + m[8 + k] * p[2] + m[12 + k];
					[box.min[k], box.max[k]] = [Math.min(box.min[k], v), Math.max(box.max[k], v)];
				}
			}
		}
	};
	const visit = async (node) => {
		const m = node.getWorldMatrix();
		add(node.getMesh(), m);
		const { shape } = node.getExtras();
		if (shape) (await read(join(root, 'assemblies/hardware/hardware.glb'))).nodes.get(shape).traverse((one) => add(one.getMesh(), Matrix4.multiply(m, one.getWorldMatrix())));
		for (const child of node.listChildren()) if (whole || (owners.get(child.getName()) ?? id) === id) await visit(child);
	};
	await visit(nodes.get(name));
	return box;
}

/** A part alone, from a side: what isn't it is hidden, and the camera stands so that it fills the picture. */
async function alone(file, part, [around, up, roll]) {
	const { nodes } = await read(file);
	const box = { min: [9, 9, 9], max: [-9, -9, -9] };
	const shown = [];
	let first = null;
	for (const name of part.nodes) {
		if (!nodes.has(name)) continue;
		const { min, max } = await room(file, name, part.id);
		if (!(max[0] >= min[0])) continue;
		// One entry can stand for equal pieces far apart, such as a front and a rear wheel cover: the first one is enough.
		const [middle, reach] = [min.map((one, k) => (one + max[k]) / 2), Math.hypot(...max.map((one, k) => one - min[k])) / 2];
		first ??= { middle, reach };
		if (Math.hypot(...middle.map((one, k) => one - first.middle[k])) > 4 * Math.max(first.reach, reach)) continue;
		shown.push(name);
		for (let k = 0; k < 3; k++) [box.min[k], box.max[k]] = [Math.min(box.min[k], min[k]), Math.max(box.max[k], max[k])];
	}
	const at = box.min.map((one, k) => (one + box.max[k]) / 2);
	const radius = Math.hypot(...box.max.map((one, k) => one - at[k]));
	const [a, b] = [(around * Math.PI) / 180, (up * Math.PI) / 180];
	const far = radius / Math.sin((12.5 * Math.PI) / 180) / 1.12;
	const from = [at[0] + far * Math.sin(a) * Math.cos(b), at[1] + far * Math.sin(b), at[2] + far * Math.cos(a) * Math.cos(b)];
	return { from, at, roll: ((roll ?? 0) * Math.PI) / 180, fov: 25, width: 900, height: 720, only: shown, except: whole ? [] : [...nodes.keys()].filter((node) => (owners.get(node) ?? part.id) !== part.id), ground: false };
}

const cameras = {};
/** The shot of a photo that the assembly's photos.mjs knows, or null. */
async function known(folder, photo) {
	const file = join(folder, 'photos.mjs');
	if (!existsSync(file)) return null;
	const told = await import(file);
	const name = photo.startsWith(`${basename(folder)}/`) ? basename(photo) : null;
	const entry = (name && told.PHOTOS[name]) ?? Object.entries(told.FIXED ?? {}).find(([key, one]) => key === name || one.file === `private/photos/${photo}`)?.[1];
	if (!entry) return null;
	cameras[folder] ??= fit(told).cameras;
	return shotOf(entry.camera ?? cameras[folder].find((one) => one.photo === name).camera, entry, { ...told, ...entry });
}

/** Parts with photos by their own number on disk that nobody has compared with one. */
function waiting() {
	const folder = join(root, 'private/photos/by-number');
	const found = [...parts.values()].filter((p) => p.nodes?.length && p.part_number?.value && !p.look?.grade).flatMap((p) => {
		const photos = globSync(join(folder, p.part_number.value, '*.{jpg,jpeg,png,webp}'));
		return photos.length ? [{ id: p.id, number: p.part_number.value, photos: photos.length, view: Boolean(p.look?.photo) }] : [];
	});
	for (const { id, number, photos, view } of found) console.log(`${id}: ${photos} in by-number/${number}${view ? ', with a photo picked, and no grade' : ''}`);
	console.log(`${found.length} parts have photos by their own number, and no comparison yet. Next: node blender/look.mjs <part> --angles`);
}

async function main() {
	const args = process.argv.slice(2);
	if (args.includes('--waiting')) return waiting();
	const angles = args.includes('--angles');
	const older = args.includes('--before') ? args[args.indexOf('--before') + 1] : null;
	const names = args.filter((one, k) => !one.startsWith('--') && args[k - 1] !== '--before');
	const wanted = names.flatMap((name) => (parts.has(name) ? [parts.get(name)] : [...parts.values()].filter((p) => p.nodes?.length && p.look?.photo && existsSync(join(root, 'assemblies', name)) && models.some((file) => basename(dirname(file)) === name && readFileSync(file).includes(`"name":"${p.nodes[0]}"`)))));
	if (!wanted.length) throw new Error('No part of that has a photo yet: go run ./cmd/source number <part>, then go run ./cmd/parts looks -set <part> -photo … -view …');
	mkdirSync(out, { recursive: true });
	const [files, rows, drawn] = [{}, [], []];
	const jobs = {};
	const add = (file, shot) => {
		const name = `shot-${drawn.length}`;
		drawn.push(join(out, `${name}.webp`));
		files[`/${name}`] = drawn.at(-1);
		(jobs[file] ??= []).push({ ...shot, name });
		return `/${name}`;
	};
	const temporary = [];
	for (const part of wanted) {
		const file = await fileOf(part);
		const { photo, crop, view } = part.look ?? {};
		const url = `/photo-${rows.length}`;
		if (photo) files[url] = join(root, 'private/photos', photo);
		const real = photo ? [{ url, crop, name: photo }] : [];
		if (angles) {
			for (const [r, up] of [-20, 15, 50, 85].entries()) {
				const cells = [];
				for (const around of [0, 90, 180, 270].map((one) => one + (r % 2) * 45)) cells.push({ url: add(file, { ...(await alone(file, part, [around, up, 0])), width: 450, height: 360 }), name: `${around},${up},0` });
				rows.push({ title: part.id, cells: [...real, ...cells] });
			}
			continue;
		}
		const camera = photo && (await known(dirname(file), photo));
		if (!camera && !view) { console.log(`${part.id}: find its view with --angles, and write it down with -view`); continue; }
		const shot = camera ? { ground: false, ...camera } : await alone(file, part, view);
		const cells = [...real, { url: add(file, shot), crop: camera ? crop : undefined, name: 'our model' }];
		if (older) {
			let before = resolve(older);
			if (older === 'HEAD') {
				before = join(dirname(file), '.before.glb');
				writeFileSync(before, execFileSync('git', ['show', `HEAD:${relative(root, file)}`], { cwd: root, maxBuffer: 1e9 }));
				temporary.push(before);
			}
			cells.push({ url: add(before, shot), crop: camera ? crop : undefined, name: 'before' });
		}
		rows.push({ title: part.id, cells });
	}
	try {
		for (const [file, shots] of Object.entries(jobs)) await stills(file, shots, out);
		if (!rows.length) return;
		const path = join(out, `${names.join('-')}${angles ? '-angles' : ''}.webp`);
		await withPage(page, files, async (tab) => writeFileSync(path, Buffer.from(await tab.evaluate((r, w, t) => window.sheet(r, w, t), rows, angles ? 330 : 900, angles ? 250 : 660), 'base64')));
		console.log(path);
	} finally {
		for (const one of [...drawn, ...temporary]) rmSync(one, { force: true });
	}
}
await main();
