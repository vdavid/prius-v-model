/**
 * This very car's engine bay, in photos whose cameras we know: what's where, and our model from the same place.
 *
 *   node blender/our-bay.mjs                                  # photo, both, and model for each photo, in private/compare/our-bay/
 *   node blender/our-bay.mjs above --crop 600,1450,1200,216   # one photo, a piece of it, in its own pixels
 *   node blender/our-bay.mjs --use inverter=/tmp/try.glb       # with another file for an assembly, such as a try
 *   echo 'rivet | above 917 1557 | front 774 1248
 *   lid | above 1200 1200 | y=875' | node blender/our-bay.mjs at   # where pixels are, in the car's mm: two photos, or one and a plane
 *   echo '248 829 1968' | node blender/our-bay.mjs in         # and back: where a place is in each photo
 *
 * The cameras (our-bay.json) were fitted together: to the inverter's bolts, which a laser scan places, to 20 points that two or three photos share,
 * and to the car being the same on both sides at the hood's stops and the cover's rivets. They miss by 2 px on average, about 4 mm; toward the
 * car's right edge, far from the inverter, it may be 10. `hood` was taken with the hood open. Its angle is `HOOD`. `left` looks at the left half from
 * close by, and was fitted later to seven bolts of the inverter's lid and three places on its tank: 4 px off on average. With `front` it gives depth.
 * Mind the bay's shift when you draw: y less 25, and z less 1,370 (blender/bay.py).
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import CAMERAS from './our-bay.json' with { type: 'json' };
import { withPage } from './browser.mjs';
import { assembly, stills } from './stills.mjs';

const root = resolve(import.meta.dirname, '..');
/** Fitted to the hood's corners in that photo, around the body's hinge: ± 4 degrees. */
const HOOD = 66;
const dot = (a, b) => a.reduce((sum, v, k) => sum + v * b[k], 0);
const plus = (a, b, k) => a.map((v, i) => v + b[i] * k);

/** Ahead, right, and up of a camera, in the car's axes. */
function axes({ yaw, pitch }) {
	const [s, c, t, d] = [Math.sin(yaw), Math.cos(yaw), Math.sin(pitch), Math.cos(pitch)];
	return { ahead: [s * d, t, -c * d], right: [c, 0, s], up: [-s * t, d, c * t] };
}

/** The line of sight through a pixel. */
export function ray(name, [x, y]) {
	const camera = CAMERAS[name], { ahead, right, up } = axes(camera);
	const [a, b, c, s] = [(x - camera.size[0] / 2) / camera.lens, (camera.size[1] / 2 - y) / camera.lens, Math.cos(camera.roll), Math.sin(camera.roll)];
	const way = plus(plus(ahead, right, c * a + s * b), up, c * b - s * a);
	return { at: camera.eye, way: way.map((v) => v / Math.hypot(...way)) };
}

/** Where a place of the car (mm) is in a photo. */
export function pixel(name, place) {
	const camera = CAMERAS[name], { ahead, right, up } = axes(camera);
	const d = plus(place, camera.eye, -1), f = camera.lens / dot(d, ahead);
	const [a, b, c, s] = [dot(d, right) * f, dot(d, up) * f, Math.cos(camera.roll), Math.sin(camera.roll)];
	return [camera.size[0] / 2 + c * a - s * b, camera.size[1] / 2 - s * a - c * b];
}

function meet(p, q) {
	const between = plus(p.at, q.at, -1), [flat, d, e] = [dot(p.way, q.way), dot(p.way, between), dot(q.way, between)];
	const a = plus(p.at, p.way, (flat * e - d) / (1 - flat * flat)), b = plus(q.at, q.way, (e - flat * d) / (1 - flat * flat));
	return { place: a.map((v, k) => (v + b[k]) / 2), apart: Math.hypot(...plus(a, b, -1)) };
}

/** A photo's camera as a shot of stills.mjs. */
export function shot(name, wide = 1600) {
	const { eye, size, roll, lens, ...way } = CAMERAS[name];
	const from = eye.map((v) => v / 1000);
	return { name, from, at: plus(from, axes(way).ahead, 1), roll: -roll, fov: (2 * Math.atan(size[1] / 2 / lens) * 180) / Math.PI, width: wide, height: Math.round((wide * size[1]) / size[0]), ground: false, place: 'outdoor', with: AROUND, ...(name === 'hood' ? { joints: { 'hood-turn': HOOD } } : { hide: ['hood', 'washer-lines-on-hood'] }) };
}

const page = `<!doctype html><script>
window.lay = async (n, [x, y, w, h], wide, model) => {
	const [a, b] = await Promise.all(['/photo-' + n, '/model-' + n].map(async (url) => createImageBitmap(await (await fetch(url)).blob())));
	const k = b.width / model, high = Math.round((wide * h) / w), tall = w > h * 1.6;
	const canvas = new OffscreenCanvas(tall ? wide : wide * 3, tall ? high * 3 : high), pen = canvas.getContext('2d');
	const draw = (one, s, i, alpha) => { pen.globalAlpha = alpha; pen.drawImage(one, x * s, y * s, w * s, h * s, tall ? 0 : wide * i, tall ? high * i : 0, wide, high); };
	draw(a, 1, 0, 1); draw(a, 1, 1, 1); draw(b, k, 1, 0.5); draw(b, k, 2, 1);
	return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.88 })).arrayBuffer()).toBase64();
};
window.ready = true;
</script>`;

/** All that one sees with the hood open. The body carries the rest by its joins.json. */
const AROUND = ['body-shell', 'outside-fittings', 'inverter', 'cooling', 'intake', 'oil', 'bay-electrics-and-fluids', 'spark-plug-area', 'engine-core', 'engine-outside', 'engine-mounts', 'transaxle', 'climate-bay', 'brake-lines', 'washer-lines', 'wiring', 'lamps', 'sensors', 'exhaust'];

if (import.meta.filename === process.argv[1]) {
	const args = process.argv.slice(2);
	const lines = () => readFileSync(0, 'utf8').split('\n').filter((one) => one.trim());
	const say = (place) => place.map((v) => v.toFixed(0)).join(', ');
	if (args[0] === 'at') {
		for (const line of lines()) {
			const [name, ...rest] = line.split('|').map((one) => one.trim());
			const rays = rest.filter((one) => !/^[xyz]=/.test(one)).map((one) => ray(one.split(/\s+/)[0], one.split(/\s+/).slice(1).map(Number)));
			const plane = rest.find((one) => /^[xyz]=/.test(one));
			if (plane) {
				const k = 'xyz'.indexOf(plane[0]);
				console.log(`${name}: ${say(plus(rays[0].at, rays[0].way, (Number(plane.slice(2)) - rays[0].at[k]) / rays[0].way[k]))}`);
			} else {
				const { place, apart } = meet(rays[0], rays[1]);
				console.log(`${name}: ${say(place)}, ${apart.toFixed(0)} mm apart`);
			}
		}
	} else if (args[0] === 'in') {
		for (const line of lines()) console.log(`${line}: ${Object.keys(CAMERAS).map((name) => `${name} ${say(pixel(name, line.trim().split(/[\s,]+/).map(Number)))}`).join(' | ')}`);
	} else {
		const crop = args.includes('--crop') && args[args.indexOf('--crop') + 1].split(',').map(Number);
		const names = args[0] in CAMERAS ? [args[0]] : Object.keys(CAMERAS);
		const out = join(root, 'private/compare/our-bay');
		mkdirSync(out, { recursive: true });
		const other = Object.fromEntries(args.flatMap((one, k) => (args[k - 1] === '--use' ? [one.split('=')] : [])));
		const body = assembly('body').file;
		const joined = JSON.parse(readFileSync(join(root, 'assemblies/body/joins.json'), 'utf8'));
		await stills(body, names.map((name) => shot(name, crop ? Math.min(4000, Math.round((1600 * CAMERAS[name].size[0]) / crop[2])) : 1600)), out, { joined: Object.fromEntries(AROUND.map((name) => [name, other[name] ?? assembly(name).file])), joins: { ...joined, 'washer-lines': { 'washer-lines-on-hood': 'hood' } } });
		const files = Object.fromEntries(names.flatMap((name) => [[`/photo-${name}`, join(root, CAMERAS[name].file)], [`/model-${name}`, join(out, `${name}.webp`)]]));
		await withPage(page, files, async (tab) => {
			for (const name of names) {
				const path = join(out, `${name}-${crop ? 'crop' : 'beside'}.webp`);
				writeFileSync(path, Buffer.from(await tab.evaluate((n, c, w, m) => window.lay(n, c, w, m), name, crop || [0, 0, ...CAMERAS[name].size], 1000, CAMERAS[name].size[0]), 'base64'));
				console.log(`photo, both, model: ${path}`);
			}
		});
	}
}
