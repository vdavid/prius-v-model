/**
 * The whole brake system at once, from pedal to pads, with what it hangs on: `node assemblies/brake-lines/system.mjs` draws renders/brake-system.webp.
 * It merges pedals and booster into the suspension's file, on which brakes and lines hang by joins.json, so wheels steer and take their hoses along.
 */
import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { merged } from '../../blender/bay.mjs';
import { stills } from '../../blender/stills.mjs';

const root = join(import.meta.dirname, '../..');
const out = join(root, 'blender/.out/brake-system');
mkdirSync(out, { recursive: true });
for (const file of ['joins.json', 'right.mjs']) copyFileSync(join(root, 'assemblies/steering-and-suspension', file), join(out, file));
const { file, root: whole } = await merged(['steering-and-suspension', 'pedals', 'bay-electrics-and-fluids'], join(out, 'brake-system.glb'));

const both = ['front-left-side', 'rear-left-side'];
const winter = ['wheel-winter-front', 'wheel-winter-rear'];
const wheels = ['wheel-summer-front', 'wheel-summer-rear', ...winter, ...[1, 2, 3, 4, 5].flatMap((k) => [`wheel-nut-front-${k}`, `wheel-nut-rear-${k}`])];
/** All that isn't brakes, from its own nodes: what the bay's file has beside the booster, and the suspension seen through. */
const names = whole.listNodes().map((node) => node.getName()).filter(Boolean);
const bay = names.filter((name) => /^(fuse-box|jump-terminal|engine-computer|washer|horn|mount-(fuse|washer|horn))/.test(name) && !/-\d$/.test(name));
const faded = Object.fromEntries(names.filter((name) => /^(front-subframe|front-lower-arm|front-spring|look-front-strut|steering-|look-steering|drive-shaft|look-drive-shaft|rear-spring|look-rear-damper|look-front-knuckle$|look-rear-axle-arm|rear-axle-beam|front-stabilizer|look-front-lower-arm)/.test(name) && !/boot/.test(name)).map((name) => [name, 0.22]));
const drum = ['rear-hub', 'rear-caliper', 'rear-caliper-bracket', 'rear-brake-pad-outer', 'rear-brake-pad-inner', 'rear-hub-body', ...[1, 2, 3, 4].flatMap((k) => [`rear-hub-bearing-bolt-${k}`, `rear-pad-clip-${['outer', 'inner'][k % 2]}-${['upper', 'lower'][k >> 1 & 1]}`])];
const shot = (name, from, at, fov, more = {}) => ({ name, from, at, fov, with: ['brakes-and-wheels', 'brake-lines'], right: both, ground: false, ...more, hide: [...bay, ...(more.hide ?? wheels)] });

await stills(file, [
	shot('from pedal to pads', [2.9, 2.0, 3.0], [0, 0.4, 0.05], 36, { fade: faded }),
	shot('from below, as the crash lab photographed it', [0, -4.6, 0.01], [0, 0.4, 0], 34, { roll: Math.PI / 2, fade: faded }),
	shot('booster, pump, and pedals', [1.9, 1.15, 1.55], [0.38, 0.65, 1.16], 28, { fade: faded, hide: [...wheels, 'front-left-side'], right: undefined }),
	shot('left front, straight', [1.35, 0.75, 2.25], [0.6, 0.48, 1.38], 24, {}),
	shot('left front, steered left', [1.35, 0.75, 2.25], [0.6, 0.48, 1.38], 24, { joints: { 'steering-wheel-turn': 595.8 } }),
	shot('left front, wheel hanging', [1.35, 0.75, 2.25], [0.6, 0.48, 1.38], 24, { joints: { 'front-lower-arm-swing': -9.08 } }),
	shot('left rear, from the car', [-0.35, 0.3, -0.55], [0.62, 0.32, -1.22], 34, {}),
	shot('left rear, wheel up', [-0.35, 0.3, -0.55], [0.62, 0.32, -1.22], 34, { joints: { 'rear-axle-arm-swing': 11.58 } }),
	shot('parking brake set: the wire pulls the lever', [1.5, 0.36, -1.2], [0.78, 0.31, -1.39], 18, { hide: [...wheels, ...drum], right: undefined, joints: { 'parking-pedal-turn': 30 } })
], out, { sheet: join(root, 'renders/brake-system.webp') });
console.log('renders/brake-system.webp');
