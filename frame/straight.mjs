/**
 * NHTSA's photos from below, straightened: as if seen straight from below at one height, with the car's front up, under a grid in the car's
 * millimeters (x to its left is to the right of the picture, z to the front is up). To read outlines and holes of sheets off it:
 *
 *   node frame/straight.mjs 24 200 -600,600 900,2100 out.png [px per mm, 1] [grid step, 100]
 *                           photo, height, x from,to, z from,to
 *
 * What's 50 mm above or below that height is off by up to 20 mm, more toward the photo's edges. Photos and cameras: below.mjs.
 * The pictures contain the photos, so keep them in private/ or a scratch folder.
 */
import { execFileSync } from 'node:child_process';
import { join, resolve } from 'node:path';
import { project } from '../blender/photos.mjs';
import { cameras } from './below.mjs';

const FILES = { 24: 'nhtsa-8106/v08106P024.jpg', 26: 'nhtsa-8106/v08106P026.jpg', 101: 'nhtsa-8108/v08108P101.jpg', 69: 'nhtsa-8110/v08110P069.jpg' };
const [key, up, xs, zs, out, scale = '1', step = '100'] = process.argv.slice(2);
const [x0, x1] = xs.split(',').map(Number);
const [z0, z1] = zs.split(',').map(Number);
const [k, s] = [Number(scale), Number(step)];
const [w, h] = [Math.round((x1 - x0) * k), Math.round((z1 - z0) * k)];
const camera = cameras()[key];
const corners = [[x0, z1, 0, 0], [x1, z1, w, 0], [x1, z0, w, h], [x0, z0, 0, h]];
const pairs = corners.map(([x, z, a, b]) => [...project(camera, [1600, 1200], [Number(up), -z, -x]).map((one) => one.toFixed(2)), a, b].join(','));
const lines = [];
for (let x = Math.ceil(x0 / s) * s; x < x1; x += s) lines.push(`line ${(x - x0) * k},0 ${(x - x0) * k},${h} text ${(x - x0) * k + 2},12 "${x}"`);
for (let z = Math.ceil(z0 / s) * s; z < z1; z += s) lines.push(`line 0,${(z1 - z) * k} ${w},${(z1 - z) * k} text 2,${(z1 - z) * k - 2} "${z}"`);
execFileSync('magick', [join(resolve(import.meta.dirname, '..'), 'private/sources', FILES[key]), '-virtual-pixel', 'black', '-define', `distort:viewport=${w}x${h}+0+0`, '-distort', 'Perspective', pairs.join(' '), '+repage',
	'-font', '/System/Library/Fonts/Supplemental/Arial.ttf', '-pointsize', '13', '-fill', 'yellow', '-draw', `stroke rgba(255,255,0,0.4) ${lines.join(' ')}`, out]);
