/**
 * Exhaust and tank over NHTSA's photos from below, from the places that frame/below.mjs found: `node blender/photos.mjs exhaust --draw`.
 * There's nothing to fit here. American five-seaters, on a hoist or on their side.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const all = JSON.parse(readFileSync(join(import.meta.dirname, '../../frame/below-cameras.json'), 'utf8'));
const TO_FILE = ([up, rear, right]) => [-right, up, -rear];
const shot = { with: ['fuel'], hide: ['front-pipe-shield'] };
const one = (key, test, name) => [name, { camera: all[key], size: [1600, 1200], file: `private/sources/nhtsa-${test}/${name}`, shot, TO_FILE }];
export const SIZES = {};
export const PHOTOS = {};
export const FIXED = Object.fromEntries([one(26, 8106, 'v08106P026.jpg'), one(69, 8110, 'v08110P069.jpg'), one(101, 8108, 'v08108P101.jpg')]);
