/** Toyota UK's cabin photos, mirrored, with the cameras of fit/cameras.py: `node blender/photos.mjs dashboard --draw`. */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const { cameras } = JSON.parse(readFileSync(join(import.meta.dirname, 'fit/fit.json'), 'utf8'));
const rad = Math.PI / 180;
export const ORIGIN = [0, 0, 0];
export const SIZES = {};
export const PHOTOS = {};
/** Any assembly of the cabin can be laid over them. */
export const cabin = (shot = {}) => Object.fromEntries(Object.entries(cameras).map(([name, { camera: [x, y, z, yaw, pitch, roll], size, lens }]) => [`${name}.jpg`, {
	file: `private/photos/cabin/${name}.jpg`, size, camera: [-z / 1000, -x / 1000, y / 1000, yaw * rad + Math.PI, pitch * rad, roll * rad, lens / 1000], shot: { ground: false, ...shot }
}]));
export const FIXED = cabin();
