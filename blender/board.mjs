/**
 * The material board: `node blender/board.mjs` draws every material on the same shapes into renders/materials.webp: in the
 * studio, outdoors, and in the light version for phones. With names, `node blender/board.mjs chrome rubber`, only those, bigger, into .out/.
 * It writes the libraries anew first, so it always shows what materials.json says.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { DATA } from './materials.mjs';
import { stills } from './stills.mjs';

const here = import.meta.dirname;
const outdir = join(here, '.out/materials');
const only = process.argv.slice(2);
const names = Object.keys(DATA.materials).filter((name) => !only.length || only.some((part) => name.includes(part)));
if (!names.length) throw new Error(`No material has ${only.join(' or ')} in its name`);
mkdirSync(outdir, { recursive: true });
execFileSync('node', [join(here, 'materials.mjs')], { stdio: 'inherit' });

const shapes = join(outdir, 'shapes.glb');
const newest = Math.max(...['board.py', 'kit.py', 'pack.mjs'].map((file) => statSync(join(here, file)).mtimeMs));
if (!existsSync(shapes) || statSync(shapes).mtimeMs < newest) execFileSync(process.env.BLENDER ?? '/opt/homebrew/bin/blender', ['-b', '--factory-startup', '--python-exit-code', '1', '-P', join(here, 'board.py'), '--', shapes], { stdio: ['ignore', 'ignore', 'inherit'] });

const shots = names.flatMap((name) => {
	const shot = { from: [-0.03, 0.15, 0.36], at: [0, 0.029, 0], fov: 21, width: 660, height: 380, material: { sample: name } };
	return [{ ...shot, name }, { ...shot, name: `${name}: outdoors`, place: 'outdoor' }, { ...shot, name: `${name}: light`, light: true }];
});
const sheet = only.length ? join(outdir, 'some.webp') : join(here, '../renders/materials.webp');
await stills(shapes, shots, outdir, { sheet, columns: only.length ? 3 : 9, wide: only.length ? 640 : 330 });
console.log(sheet);
