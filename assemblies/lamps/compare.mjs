/**
 * The lamps beside David's photos of this very car, each from the photo's own camera: photo, both on top of each other, ours. Into private/compare/lamps/.
 *
 *   node assemblies/lamps/compare.mjs                    # all of them
 *   node assemblies/lamps/compare.mjs tail-left          # only this one
 */
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { stills } from '../../blender/stills.mjs';

const root = join(import.meta.dirname, '../..');
const out = join(root, 'private/compare/lamps');
const read = (name) => JSON.parse(readFileSync(join(root, 'assemblies/body/fit', name), 'utf8'));
const cameras = { ...read('cameras.json').photos, ...read('cameras-more.json') };
/** The camera, and left, top, width, and height of the piece to show, in the photo's pixels. */
const VIEWS = {
	'tail-left': ['this-car-rear', [2420, 1130, 640, 780]],
	'tail-right': ['this-car-rear-right', [1230, 1250, 560, 700]],
	'head-left': ['this-car-front', [1250, 1320, 1000, 620]],
	'head-right': ['this-car-front-right', [1900, 1300, 1000, 620]]
};
const wanted = process.argv.slice(2);
const names = Object.keys(VIEWS).filter((name) => !wanted.length || wanted.includes(name));

mkdirSync(out, { recursive: true });
const shots = names.map((name) => {
	const { camera: [x, y, z, yaw, pitch, roll, lens], size: [width, height] } = cameras[VIEWS[name][0]];
	const ahead = [Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)];
	return { name, from: [x, y, z], at: [x, y, z].map((v, k) => v + ahead[k]), roll: -roll, fov: (2 * Math.atan(height / 2 / (lens * width)) * 180) / Math.PI, width, height, ground: false, with: ['lamps'], place: 'outdoor' };
});
await stills(join(root, 'assemblies/body/body.glb'), shots, out);
for (const name of names) {
	const [camera, [x, y, w, h]] = VIEWS[name], cut = ['-crop', `${w}x${h}+${x}+${y}`, '+repage', '-resize', 'x600'];
	const [a, b] = [join(out, `${name}-photo.png`), join(out, `${name}-ours.png`)];
	execFileSync('magick', [join(root, 'private/photos', cameras[camera].file), ...cut, a], { stdio: 'ignore' });
	execFileSync('magick', [join(out, `${name}.webp`), ...cut, b], { stdio: 'ignore' });
	execFileSync('magick', [a, '(', a, b, '-average', ')', b, '+append', join(out, `${name}.webp`)], { stdio: 'ignore' });
}
console.log(names.map((name) => join(out, `${name}.webp`)).join('\n'));
