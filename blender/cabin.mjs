/**
 * The whole cabin beside photos of the real one, from the same places, into private/compare/cabin/:
 *
 *   node blender/cabin.mjs                      # all photos
 *   node blender/cabin.mjs lhd-2 --before 48919b8     # one, with a third picture: how it looked at that commit
 *
 * Three photos have fitted cameras (assemblies/dashboard/fit). The others are drawn from about the same place, by eye.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { cabin } from '../assemblies/dashboard/photos.mjs';
import { shotOf } from './photos.mjs';
import { assembly, stills } from './stills.mjs';

const root = join(import.meta.dirname, '..');
const out = join(root, 'private/compare/cabin');
const AROUND = ['front-seats', 'middle-row', 'rear-row', 'load-floor', 'cabin-trim', 'console', 'steering-wheel', 'steering-and-suspension', 'pedals', 'doors', 'body-shell', 'glass', 'climate-ducts'];
const THIRD = { 'third-seat-left-fold': 111, 'third-seat-right-fold': 111, 'third-buckle-left-stow': 90, 'third-buckle-right-stow': 90 };
const fitted = Object.fromEntries(Object.entries(cabin()).map(([name, one]) => [name.replace('.jpg', ''), { photo: one.file, // It stood where the backs of the front seats are, so they're away.
	shot: { ...shotOf(one.camera, one, { ORIGIN: [0, 0, 0] }), hide: ['front-seat-left-back', 'front-seat-right-back'] } }]));
const PHOTOS = {
	...fitted,
	'lhd-13': { photo: 'private/photos/cabin/lhd-13.jpg', shot: { from: [1.75, 1.28, -0.3], at: [0, 0.8, -0.75], fov: 50, width: 800, height: 1200, open: true, joints: { 'middle-seat-left-slide': 130, 'middle-seat-center-slide': 120, 'middle-seat-right-slide': 130 } } },
	'uk-15': { photo: 'private/photos/seats/uk-15.jpg', shot: { from: [-0.52, 1.5, -0.32], at: [0.06, 0.88, -1.05], fov: 50, width: 1024, height: 683, open: true } },
	'uk-18': { photo: 'private/photos/seats/uk-18.jpg', shot: { from: [0, 1.32, -2.35], at: [0, 0.94, -0.9], fov: 56, width: 1024, height: 683, open: true, joints: { ...THIRD, 'middle-seat-center-fold': 110 } } },
	'us-five-11': { photo: 'private/photos/seats/us-five-11.jpg', shot: { from: [-1.2, 1.34, 0.72], at: [-0.22, 0.98, -0.2], fov: 46, width: 1024, height: 768, open: true } },
	'de-boot': { photo: 'private/photos/load-floor/de-boot.jpg', shot: { from: [0, 1.32, -3.5], at: [0, 0.9, -1.6], fov: 32, width: 1260, height: 710, open: true, joints: { ...THIRD, 'middle-seat-center-fold': 110 } } }
};

const args = process.argv.slice(2);
const older = args.includes('--before') ? args[args.indexOf('--before') + 1] : null;
const names = args.filter((one, k) => !one.startsWith('--') && args[k - 1] !== '--before');
const wanted = Object.entries(PHOTOS).filter(([name, { photo }]) => (!names.length || names.includes(name)) && existsSync(join(root, photo)));
mkdirSync(out, { recursive: true });
// `open`: the photo looks in through an open door, so doors and glass are away.
const shots = wanted.map(([name, { shot: { open, ...shot } }]) => ({ ground: false, with: AROUND.filter((one) => !open || !['doors', 'glass'].includes(one)), ...shot, name }));
await stills(assembly('dashboard').file, shots, join(out, 'now'), { joined: Object.fromEntries(AROUND.map((name) => [name, assembly(name).file])) });
if (older) {
	const folder = mkdtempSync(join(tmpdir(), 'cabin-'));
	const old = (name) => {
		const file = join(folder, `${name}.glb`);
		writeFileSync(file, execFileSync('git', ['show', `${older}:assemblies/${name}/${name}.glb`], { cwd: root, maxBuffer: 1e9 }));
		return file;
	};
	await stills(old('dashboard'), shots, join(out, 'before'), { joined: Object.fromEntries(AROUND.map((name) => [name, old(name)])) });
	rmSync(folder, { recursive: true });
}
for (const [name, { photo }] of wanted) {
	const pictures = [join(root, photo), join(out, 'now', `${name}.webp`), ...(older ? [join(out, 'before', `${name}.webp`)] : [])];
	execFileSync('magick', [...pictures, '-resize', 'x700', '+append', '-quality', '86', join(out, `${name}.webp`)]);
}
console.log(`${wanted.length} photos beside our cabin, in ${out}: ${readdirSync(out).filter((one) => one.endsWith('.webp')).join(', ')}`);
