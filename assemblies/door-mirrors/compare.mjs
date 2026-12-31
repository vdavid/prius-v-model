/**
 * The mirror beside photos of it, each from the photo's own camera (fit/head.json): photo, both on top of each other, ours.
 *
 *   node assemblies/door-mirrors/compare.mjs             # private/compare/door-mirrors/, one picture each, and all.webp
 *   node assemblies/door-mirrors/compare.mjs car-front   # only this one
 *
 * How far lines are off in mm: `uv run assemblies/door-mirrors/fit/check.py`.
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { stills } from '../../blender/stills.mjs';

const root = join(import.meta.dirname, '../..');
const out = join(root, 'private/compare/door-mirrors');
const { cameras } = JSON.parse(readFileSync(join(import.meta.dirname, 'fit/head.json'), 'utf8'));
/** Left, top, width, and height of the piece to show, in the photo's pixels. */
const CROPS = { 'white-front': [600, 260, 1200, 850], 'red-front': [430, 150, 1360, 960], 'white-rear': [220, 120, 1240, 800], 'red-rear': [260, 190, 1300, 800], 'car-front': [2640, 1100, 420, 330], 'car-front-right': [1300, 1060, 400, 330], 'car-rear': [330, 960, 340, 250], 'car-rear-right': [3260, 1120, 260, 220] };
const wanted = process.argv.slice(2);
const names = Object.keys(CROPS).filter((name) => !wanted.length || wanted.includes(name));

mkdirSync(out, { recursive: true });
const shots = names.map((name) => {
	const { camera: [x, y, z, yaw, pitch, roll, lens], size: [width, height] } = cameras[name];
	const from = [x / 1000, y / 1000, z / 1000];
	const ahead = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
	const car = name.startsWith('car');
	return { name, from, at: from.map((v, k) => v + ahead[k]), roll: -roll, fov: (2 * Math.atan(height / 2 / (lens * width)) * 180) / Math.PI, width, height, ground: false, ...(car ? { with: ['body'], place: 'outdoor' } : { hide: ['door-mirrors-right'], color: name.startsWith('white') ? { 'mirror-cover-left': '#e8e8ea' } : { 'mirror-cover-left': '#a01020' } }) };
});
await stills(join(import.meta.dirname, 'door-mirrors.glb'), shots, out);
for (const name of names) {
	const [x, y, w, h] = CROPS[name], cut = ['-crop', `${w}x${h}+${x}+${y}`, '+repage', '-resize', '700x'];
	const [photo, ours] = [join(root, 'private/photos', cameras[name].file), join(out, `${name}.webp`)];
	const [a, b] = [join(out, `${name}-photo.png`), join(out, `${name}-ours.png`)];
	execFileSync('magick', [photo, ...cut, a]);
	execFileSync('magick', [ours, ...cut, b]);
	execFileSync('magick', [a, '(', a, b, '-average', ')', b, '+append', join(out, `${name}.webp`)]);
	execFileSync('rm', [a, b]);
}
execFileSync('magick', [...names.map((name) => join(out, `${name}.webp`)), '-append', join(out, 'all.webp')]);
console.log(join(out, 'all.webp'));
