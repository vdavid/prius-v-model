/**
 * Lays the model over the photos that gave it its places: `node blender/photos.mjs steering-and-suspension --draw`.
 *
 * The fits themselves are in frame/: knuckle.mjs, and underbody.mjs for the crash lab's two photos of the car from below.
 */
import * as knuckle from '../../frame/knuckle.mjs';

const HALF = 11.3 * (Math.PI / 180);
const HUB = [0.747, 0.3262, 1.39];
const [c, s] = [Math.cos(HALF), Math.sin(HALF)];
/** The knuckle's own axes (to the rear, inward, up, from the hub's face) to the car's, with the knuckle turned as it stands. */
export const TO_FILE = ([x, y, z]) => [HUB[0] - y, HUB[1] - x * s + z * c, HUB[2] - (x * c + z * s)];

const others = ['front-axle-center', 'front-lower-arm', 'rear-left-side', 'front-strut-mount', 'front-strut-bearing', 'front-spring', 'front-strut-boot', 'front-spring-seat', 'look-front-strut', 'front-spring-pad', 'front-bump-stop', 'front-strut-rod', 'front-strut-rod-nut', 'steering-rack-end', 'steering-rack-boot', 'steering-rack-boot-clamp', 'front-stabilizer-bar', 'front-stabilizer-bushing', 'front-stabilizer-clamp', 'front-subframe-brace', 'steering-rack-bolt', 'steering-rack-nut', 'subframe-front-bolt', 'subframe-rear-bolt', 'subframe-brace-bolt-1', 'subframe-brace-bolt-2', 'subframe-brace-bolt-3', 'front-knuckle-bolt-1', 'front-knuckle-bolt-2', 'front-knuckle-nut-1', 'front-knuckle-nut-2', 'front-stabilizer-link-nut-2', 'front-lower-arm-front-bolt', 'front-lower-arm-rear-bolt', 'front-lower-arm-rear-nut', 'front-strut-mount-nut-1', 'front-strut-mount-nut-2', 'front-strut-mount-nut-3', 'front-tie-rod-pin', 'front-tie-rod-castle-nut', 'front-ball-joint-pin', 'front-ball-joint-castle-nut', ...['left', 'right'].flatMap((side) => ['inner', 'plunge', 'outer', 'inner-boot', 'outer-boot'].map((part) => `drive-shaft-${side}-${part}`))];
export const SIZES = knuckle.SIZES;
export const PHOTOS = Object.fromEntries(['knuckle-l13.jpg', 'knuckle-l8.jpg', 'knuckle-l9.jpg', 'knuckle-l3.jpg', 'knuckle-l12.jpg', 'knuckle-l11.jpg'].map((name) => [name, { ...knuckle.PHOTOS[name], shot: { hide: others, ground: false } }]));

/** Up, to the rear, to the right: how frame/underbody.mjs counts. */
const below = ([up, rear, right]) => [-right, up, -rear];
const winter = ['wheel-winter-front', 'wheel-winter-rear'];
const car = { size: [1600, 1200], TO_FILE: below };
const shot = { with: ['brakes-and-wheels'], right: ['front-left-side', 'rear-left-side'], hide: winter, ground: false, joints: { 'front-lower-arm-swing': -8, 'rear-axle-arm-swing': -9 } };
/** The cameras come from `node frame/fit.mjs underbody`, which fits them with eleven photos at once. The car hangs on a hoist, so its wheels droop. */
export const FIXED = {
	'v08106P024.jpg': { ...car, camera: [-1.22289, -1.7745, 0.01593, 0.12103, -0.00804, 3.14886, 1.38815], file: 'private/sources/nhtsa-8106/v08106P024.jpg', shot },
	'v08106P026.jpg': { ...car, camera: [-1.25882, 1.53575, -0.06124, -0.0543, 0.03429, 3.14416, 1.38785], file: 'private/sources/nhtsa-8106/v08106P026.jpg', shot }
};
