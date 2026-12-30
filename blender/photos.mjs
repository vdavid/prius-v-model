/**
 * Fits sizes and cameras to points read off photos, then draws the model from the same places:
 *
 *   node blender/photos.mjs hybrid-battery             # the sizes with their errors, and the worst points
 *   node blender/photos.mjs hybrid-battery --draw      # and beside/over each photo, in private/compare/<assembly>/
 *
 * assemblies/<assembly>/photos.mjs exports:
 * - `ORIGIN`: the place in the build's frame (mm: X rear, Y right, Z up) that is the file's origin
 * - `TO_FILE` instead, when the fit has axes of its own: a function from its meters to the file's
 * - `SIZES`: { name: a first guess in mm }, what to find out. `[guess, within]` pulls harder, for what a neighbor or a published part limits
 * - `PHOTOS`: { file: { size: [w, h], eye?: [mm], at?: [mm] (leave both out, and it finds them in some seconds per photo), roll?: degrees (for a photo that isn't upright), lens?: px (known, or shared by photos of one phone: held within some %), shot?: {hide, joints, ...}, file?: where it is, from the repo's root, points: { name: [x, y, (sizes) => [X, Y, Z]] } } }
 * - `FIXED`, optional: { file: { camera, size, file?, shot?, TO_FILE? } }, photos that another fit has already placed: only drawn
 *
 * The photos themselves stay in the gitignored private/photos/<assembly>/. Fix the scale with one published size: use its number
 * in the points, and leave it out of `SIZES`.
 */
import { existsSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { withPage } from './browser.mjs';
import { assembly, stills } from './stills.mjs';

const root = resolve(import.meta.dirname, '..');
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

/** A camera is [eye x, y, z in m, yaw, pitch, roll, focal length in 1,000 px]. */
function axes([, , , yaw, pitch]) {
	const ahead = [Math.cos(yaw) * Math.cos(pitch), Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch)];
	const right = [Math.sin(yaw), -Math.cos(yaw), 0];
	const up = [right[1] * ahead[2] - right[2] * ahead[1], right[2] * ahead[0] - right[0] * ahead[2], right[0] * ahead[1] - right[1] * ahead[0]];
	return { ahead, right, up };
}

export function project(camera, [w, h], place) {
	const { ahead, right, up } = axes(camera);
	const d = place.map((value, k) => value - camera[k] * 1000);
	const f = (camera[6] * 1000) / dot(d, ahead);
	const [x, y, c, s] = [dot(d, right) * f, dot(d, up) * f, Math.cos(camera[5]), Math.sin(camera[5])];
	return [w / 2 + c * x - s * y, h / 2 - (s * x + c * y)];
}

export function start({ size: [w], eye, at, lens, roll = 0 }) {
	const d = at.map((value, k) => value - eye[k]);
	// A phone's main camera sees about 70 degrees across.
	return [...eye.map((v) => v / 1000), Math.atan2(d[1], d[0]), Math.atan2(d[2], Math.hypot(d[0], d[1])), (roll * Math.PI) / 180, (lens ?? w * 0.72) / 1000];
}

/** Where a photo was taken from, when nobody says: tries the views from all sides that fit the first guesses, and keeps the best. */
export function findEye(photo, sizes) {
	const guess = Object.fromEntries(Object.entries(sizes).map(([name, value]) => [name, [value].flat()[0]]));
	const places = Object.values(photo.points).map(([, , where]) => where(guess));
	const at = [0, 1, 2].map((k) => places.reduce((sum, one) => sum + one[k], 0) / places.length);
	const wide = Math.max(...places.map((one) => Math.hypot(...one.map((value, k) => value - at[k]))));
	const seen = Object.values(photo.points);
	const [mx, my] = [0, 1].map((k) => seen.reduce((sum, one) => sum + one[k], 0) / seen.length);
	const far = (wide * (photo.lens ?? photo.size[0] * 0.72)) / Math.max(...seen.map(([x, y]) => Math.hypot(x - mx, y - my)));
	const fixed = Object.fromEntries(Object.entries(photo.points).map(([name, [x, y, where]]) => [name, [x, y, () => where(guess)]]));
	let best;
	for (const up of [-65, -35, -5, 25, 55]) for (let around = 0; around < 360; around += 30) for (let roll = -180; roll < 180; roll += 45) {
		const [a, b] = [(up * Math.PI) / 180, (around * Math.PI) / 180];
		const eye = [at[0] + far * Math.cos(a) * Math.cos(b), at[1] + far * Math.cos(a) * Math.sin(b), at[2] + far * Math.sin(a)];
		const { cameras: [{ camera }], points } = fit({ SIZES: {}, PHOTOS: { one: { ...photo, eye, at, roll, points: fixed } } }, 25);
		const cost = points.reduce((sum, { miss }) => sum + miss * miss, 0);
		const { ahead } = axes(camera);
		if ((!best || cost < best.cost) && places.every((one) => dot(one.map((value, k) => value - camera[k] * 1000), ahead) > 0)) best = { cost, camera };
	}
	const [x, y, z, yaw, pitch, roll] = best.camera;
	const eye = [x, y, z].map((value) => value * 1000);
	const { ahead } = axes([0, 0, 0, yaw, pitch]);
	return { eye, at: eye.map((value, k) => value + ahead[k] * 500), roll: (roll * 180) / Math.PI };
}

function invert(matrix) {
	const n = matrix.length;
	const rows = matrix.map((row, i) => [...row, ...row.map((_, k) => +(i === k))]);
	for (let i = 0; i < n; i++) {
		let best = i;
		for (let r = i; r < n; r++) if (Math.abs(rows[r][i]) > Math.abs(rows[best][i])) best = r;
		[rows[i], rows[best]] = [rows[best], rows[i]];
		const pivot = rows[i][i];
		rows[i] = rows[i].map((value) => value / pivot);
		for (let r = 0; r < n; r++) if (r !== i) {
			const factor = rows[r][i];
			if (factor) rows[r] = rows[r].map((value, k) => value - factor * rows[i][k]);
		}
	}
	return rows.map((row) => row.slice(n));
}

/** Returns the sizes, how sure each is, the cameras, and every point's miss in pixels of a 1,600 px wide photo. */
export function fit({ SIZES, PHOTOS }, rounds = 400) {
	const names = Object.keys(SIZES);
	const photos = Object.entries(PHOTOS).map(([name, photo]) => [name, photo.eye ? photo : { ...photo, ...findEye(photo, SIZES) }]);
	const first = photos.map(([, photo]) => start(photo));
	const guess = Object.fromEntries(Object.entries(SIZES).map(([name, value]) => [name, [value].flat()]));
	const sizesIn = (v) => Object.fromEntries(names.map((name, i) => [name, v[first.length * 7 + i] * 100]));
	const misses = (v) => {
		const sizes = sizesIn(v);
		const out = [];
		photos.forEach(([, { size, points }], k) => {
			for (const [x, y, where] of Object.values(points)) {
				const [a, b] = project(v.slice(k * 7, k * 7 + 7), size, where(sizes));
				out.push(((a - x) * 1600) / size[0], ((b - y) * 1600) / size[0]);
			}
		});
		// Mild pulls: a photo with few points would else trade its lens against its distance.
		photos.forEach(([, { lens }], k) => out.push(Math.log(Math.abs(v[k * 7 + 6]) / first[k][6]) * (lens ? 200 : 30)));
		names.forEach((name) => out.push((sizes[name] - guess[name][0]) * (guess[name][1] ? 8 / guess[name][1] : 0.05)));
		return out;
	};
	let v = [...first.flat(), ...names.map((name) => guess[name][0] / 100)];
	let now = misses(v);
	const cost = (list) => list.reduce((sum, value) => sum + value * value, 0);
	let damping = 1;
	let normal;
	for (let round = 0; round < rounds; round++) {
		const slopes = v.map((_, j) => {
			const moved = [...v];
			moved[j] += 1e-5;
			return misses(moved).map((value, i) => (value - now[i]) / 1e-5);
		});
		normal = slopes.map((a) => slopes.map((b) => a.reduce((sum, value, i) => sum + value * b[i], 0)));
		const pull = slopes.map((a) => -a.reduce((sum, value, i) => sum + value * now[i], 0));
		const inverse = invert(normal.map((row, i) => row.map((value, k) => (i === k ? value * (1 + damping) + 1e-9 : value))));
		const next = v.map((value, i) => value + inverse[i].reduce((sum, w, k) => sum + w * pull[k], 0));
		const then = misses(next);
		if (cost(then) < cost(now)) {
			const done = cost(now) - cost(then) < 1e-7 * cost(now);
			[v, now, damping] = [next, then, Math.max(damping / 3, 1e-9)];
			if (done) break;
		} else if ((damping *= 4) > 1e9) break;
	}
	const spread = cost(now) / Math.max(1, now.length - v.length);
	const inverse = invert(normal);
	const sizes = Object.entries(sizesIn(v)).map(([name, value], i) => ({ name, guess: guess[name][0], value, error: Math.sqrt(inverse[first.length * 7 + i][first.length * 7 + i] * spread) * 100 }));
	let i = 0;
	const points = photos.flatMap(([photo, one]) => Object.keys(one.points).map((name) => ({ photo, name, miss: Math.hypot(now[i++], now[i++]) })));
	return { sizes, points, cameras: photos.map(([photo], k) => ({ photo, camera: v.slice(k * 7, k * 7 + 7) })) };
}

/**
 * Points on docs/marker-sheet.pdf, for a photo's `points`: `...sheet('sheet', { a0: [x, y], d2: [x, y] })`.
 * a, b, c, d are its squares (top left, top right, bottom left, bottom right); 0 to 3 a square's corners, clockwise from the
 * top left, as one reads the page. Where the sheet is comes from SIZES: `<name>X`, `Y`, `Z` for the page's top left corner in mm,
 * and in degrees `<name>Turn` (counterclockwise from above; at 0 the page's right is the car's rear) and `<name>Lean` (0 is
 * flat, 90 stands upright). What's left out of SIZES is 0, or what `fixed` says, as in `{ Z: 120 }`.
 */
export function sheet(name, seen, fixed = {}) {
	const squares = { a: [15, 15], b: [153, 15], c: [15, 240], d: [153, 240] };
	const corners = [[0, 0], [42, 0], [42, 42], [0, 42]];
	return Object.fromEntries(Object.entries(seen).map(([key, [x, y]]) => {
		const [left, top] = squares[key[0]].map((value, k) => value + corners[key[1]][k]);
		return [`${name}-${key}`, [x, y, (sizes) => {
			const of = (what) => sizes[name + what] ?? fixed[what] ?? 0;
			const [turn, lean] = [of('Turn'), of('Lean')].map((degrees) => (degrees * Math.PI) / 180);
			const [across, back, up] = [left, -top * Math.cos(lean), -top * Math.sin(lean)];
			return [of('X') + across * Math.cos(turn) - back * Math.sin(turn), of('Y') + across * Math.sin(turn) + back * Math.cos(turn), of('Z') + up];
		}]];
	}));
}

/** A fitted camera as a shot of stills.mjs. */
export function shotOf(camera, { size: [width, height], shot }, { ORIGIN: origin = [0, 0, 0], TO_FILE: toFile }) {
	const place = toFile ?? (([x, y, z]) => [(origin[1] / 1000 - y), z - origin[2] / 1000, origin[0] / 1000 - x]);
	const { ahead, up } = axes(camera);
	const eye = camera.slice(0, 3);
	const [from, at] = [place(eye), place(eye.map((value, k) => value + ahead[k]))];
	// three.js holds a camera upright by the file's y, and a fit by its own third axis: the roll makes up for it.
	const minus = (a, b) => a.map((value, k) => value - b[k]);
	const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
	const [look, top] = [minus(at, from), minus(place(eye.map((value, k) => value + up[k])), from)];
	const side = cross(look, [0, 1, 0]).map((value, _, all) => value / Math.hypot(...all));
	const turned = Math.atan2(-dot(top, side), dot(top, cross(side, look)));
	return { from, at, roll: turned - camera[5], fov: (2 * Math.atan(height / 2 / (camera[6] * 1000)) * 180) / Math.PI, width, height, ...shot };
}

const overlay = `<!doctype html><script>
const load = async (url) => createImageBitmap(await (await fetch(url)).blob());
window.pair = async (k, looks) => {
	const [photo, model] = await Promise.all([load('/photo-' + k), load('/model-' + k)]);
	const [w, h] = [800, Math.round((800 * photo.height) / photo.width)];
	const canvas = new OffscreenCanvas(w * 3, h);
	const pen = canvas.getContext('2d');
	pen.drawImage(photo, 0, 0, w, h);
	pen.drawImage(photo, w, 0, w, h);
	pen.globalAlpha = 0.5;
	pen.drawImage(model, w, 0, w, h);
	pen.globalAlpha = 1;
	pen.drawImage(model, w * 2, 0, w, h);
	const linear = (value) => (value / 255 < 0.04045 ? value / 255 / 12.92 : ((value / 255 + 0.055) / 1.055) ** 2.4);
	// The average of 24 x 24 pixels at a place of the photo, or its brightest tenth.
	const look = (offset, [x, y], brightest) => {
		const { data } = pen.getImageData(offset + (x * w) / photo.width - 12, (y * w) / photo.width - 12, 24, 24);
		let all = Array.from({ length: 576 }, (_, i) => [0, 1, 2].map((c) => linear(data[i * 4 + c])));
		if (brightest) all = all.sort((a, b) => b[1] - a[1]).slice(0, 58);
		return [0, 1, 2].map((c) => all.reduce((sum, one) => sum + one[c], 0) / all.length);
	};
	const { white, ...others } = looks ?? {};
	const paper = white && look(0, white, true);
	// The renderer shows white paper as 0.8, which the photo's paper is taken for.
	const told = Object.entries(others).map(([name, at]) => [name, look(0, at).map((value, c) => (0.8 * value) / paper[c]), look(w * 2, at)]);
	return [new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.85 })).arrayBuffer()).toBase64(), told];
};
window.ready = true;
</script>`;

if (import.meta.filename === process.argv[1]) {
	const [name, draw] = process.argv.slice(2);
	const told = await import(join(root, 'assemblies', name, 'photos.mjs'));
	const { sizes, points, cameras } = fit(told);
	for (const [photo, { camera }] of Object.entries(told.FIXED ?? {})) cameras.push({ photo, camera });
	const photoOf = (photo) => told.PHOTOS[photo] ?? told.FIXED[photo];
	for (const { name: size, guess, value, error } of sizes) console.log(`${size.padEnd(14)} ${guess} -> ${value.toFixed(0)} +- ${Math.max(1, error).toFixed(0)}`);
	const mean = Math.sqrt(points.reduce((sum, { miss }) => sum + miss * miss, 0) / points.length);
	console.log(`${points.length} points in ${Object.keys(told.PHOTOS).length} photos, ${mean.toFixed(1)} px off on average, at 1,600 px across. The worst:`);
	for (const { photo, name: point, miss } of points.toSorted((a, b) => b.miss - a.miss).slice(0, 6)) console.log(`  ${miss.toFixed(0).padStart(3)} px  ${photo}: ${point}`);
	if (draw === '--draw') {
		const out = join(root, 'private/compare', name);
		mkdirSync(out, { recursive: true });
		const files = {};
		const shots = cameras.map(({ photo, camera }, k) => {
			files[`/photo-${k}`] = photoOf(photo).file ? join(root, photoOf(photo).file) : join(root, 'private/photos', name, photo);
			files[`/model-${k}`] = join(out, `model-${k}.webp`);
			if (!existsSync(files[`/photo-${k}`])) throw new Error(`Missing ${files[`/photo-${k}`]}`);
			return { name: `model-${k}`, ...shotOf(camera, photoOf(photo), { ...told, ...photoOf(photo) }) };
		});
		await stills(assembly(name).file, shots, out);
		await withPage(overlay, files, async (tab) => {
			for (const [k, { photo }] of cameras.entries()) {
				const path = join(out, photo.replace(/\.\w+$/, '.webp'));
				const [picture, looks] = await tab.evaluate((n, l) => window.pair(n, l), k, photoOf(photo).looks);
				writeFileSync(path, Buffer.from(picture, 'base64'));
				console.log(`photo, both, model: ${path}`);
				const say = (color) => color.map((value) => value.toFixed(3)).join(' ');
				for (const [name, real, drawn] of looks) console.log(`  ${name.padEnd(16)} photo ${say(real)}   model ${say(drawn)}`);
			}
		});
		for (const k of cameras.keys()) rmSync(join(out, `model-${k}.webp`));
	}
}
