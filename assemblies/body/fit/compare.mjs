/**
 * Black paint is nothing but what it mirrors, so photos of a street are drawn outdoors: on white, the paint looks matte.
 * Draws the car from the places where the photos were taken: photo, both, and model side by side, in private/compare/body/.
 *
 *   node assemblies/body/fit/compare.mjs [press-f34 …]
 *   node assemblies/body/fit/compare.mjs this-car-front@1350,1300,1000,900   # a close look at one piece
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { withPage } from '../../../blender/browser.mjs';
import { stills } from '../../../blender/stills.mjs';
import { SHOTS } from '../shots.mjs';

const here = import.meta.dirname;
const root = join(here, '../../..');
const read = (name) => JSON.parse(readFileSync(join(here, name), 'utf8')).photos;
const [cameras, told] = [read('cameras.json'), read('points.json')];
for (const one of Object.values(told)) one.file = join('body', one.file);
// The ones that more.py placed, such as those of David's own car.
if (existsSync(join(here, 'cameras-more.json'))) for (const [name, one] of Object.entries(JSON.parse(readFileSync(join(here, 'cameras-more.json'), 'utf8')))) {
	const { points, lines } = JSON.parse(readFileSync(join(here, 'more.json'), 'utf8'))[name];
	cameras[name] = one;
	told[name] = { file: one.file, size: one.size, crop: [0, 0, 1], points: Object.fromEntries([...Object.values(points), ...Object.values(lines).flat()].entries()) };
}
// `this-car-front@1350,1300,1000,900`: only this piece (left, top, width, height in the photo's pixels), sharp and side by side.
const pieces = {};
const asked = process.argv.slice(2).map((one) => {
	const [name, piece] = one.split('@');
	if (piece) pieces[name] = piece.split(',').map(Number);
	return name;
});
const names = asked.length ? asked : Object.keys(cameras).filter((one) => !one.startsWith('brochure'));
const out = join(root, 'private/compare/body');
mkdirSync(out, { recursive: true });
const whole = SHOTS.find((one) => one.with);
const shots = names.map((name) => {
	const { size: [w, h], camera: [x, y, z, yaw, pitch, roll, lens] } = cameras[name];
	const width = pieces[name] ? 4000 : 1600;
	const ahead = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
	return { name, from: [x, y, z], at: [x + ahead[0], y + ahead[1], z + ahead[2]], roll: -roll, fov: (2 * Math.atan(h / w / 2 / lens) * 180) / Math.PI, width, height: Math.round((width * h) / w), with: whole.with, right: whole.right, hide: whole.hide, background: '#ffffff', ...(name.startsWith('this-car') && { place: 'outdoor' }) };
});
await stills(join(here, '../body.glb'), shots, join(out, 'models'));
const page = `<!doctype html><script>
const load = async (url) => createImageBitmap(await (await fetch(url)).blob());
window.pair = async (k, box, close) => {
	const [photo, model] = await Promise.all([load('/photo-' + k), load('/model-' + k)]);
	const [x, y, w, h] = box;
	const [W, H] = [close ? 900 : 1200, Math.round(((close ? 900 : 1200) * h * photo.height) / (w * photo.width))];
	const canvas = close ? new OffscreenCanvas(W * 2, H) : new OffscreenCanvas(W, H * 3);
	const pen = canvas.getContext('2d');
	const draw = (one, top) => pen.drawImage(one, x * one.width, y * one.height, w * one.width, h * one.height, 0, top, W, H);
	draw(photo, 0);
	if (close) { pen.translate(W, 0); draw(model, 0); }
	else { draw(photo, H); pen.globalAlpha = 0.5; draw(model, H); pen.globalAlpha = 1; draw(model, H * 2); }
	return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.85 })).arrayBuffer()).toBase64();
};
window.ready = true;
</script>`;
const files = Object.fromEntries(names.flatMap((name, k) => [[`/photo-${k}`, join(root, 'private/photos', told[name].file)], [`/model-${k}`, join(out, 'models', `${name}.webp`)]]));
await withPage(page, files, async (tab) => {
	for (const [k, name] of names.entries()) {
		const { size: [w, h], points, crop: [x0, y0, s] } = told[name];
		const [xs, ys] = [0, 1].map((i) => Object.values(points).map((p) => ((i ? y0 : x0) + p[i] * s) / (i ? h : w)));
		const piece = pieces[name]?.map((one, i) => one / (i % 2 ? h : w));
		const [a, b, c, d] = piece ? [piece[0], piece[1], piece[0] + piece[2], piece[1] + piece[3]] : [Math.max(0, Math.min(...xs) - 0.08), Math.max(0, Math.min(...ys) - 0.12), Math.min(1, Math.max(...xs) + 0.08), Math.min(1, Math.max(...ys) + 0.12)];
		writeFileSync(join(out, `${name}${piece ? '-close' : ''}.webp`), Buffer.from(await tab.evaluate((n, box, close) => window.pair(n, box, close), k, [a, b, c - a, d - b], !!piece), 'base64'));
	}
});
console.log(`${names.length} pictures in ${out}`);
