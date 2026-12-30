/** What blender/stills.mjs draws. Joints named here take all that's coupled to them along. */
const both = ['front-left-side', 'rear-left-side'];
const brakes = { with: ['brakes-and-wheels'], right: both };
const winter = ['wheel-winter-front', 'wheel-winter-rear'];
const wheels = ['wheel-summer-front', 'wheel-summer-rear', ...winter, ...[1, 2, 3, 4, 5].flatMap((k) => [`wheel-nut-front-${k}`, `wheel-nut-rear-${k}`])];
const rear = ['rear-left-side'];
const front = ['front-axle-center', 'front-left-side'];
const still = { ground: false };
const up = 11.55;
const down = -9.08;

export const SHOTS = [
	{ name: 'all of it', from: [2.7, 1.5, 3.7], at: [0, 0.38, 0.1], fov: 33, hide: winter, ...brakes },
	{ name: 'front axle', from: [1.5, 0.95, 2.9], at: [0, 0.5, 1.25], fov: 33, hide: [...wheels, ...rear], ...brakes, ...still },
	{ name: 'rear axle', from: [1.5, 1.1, -3.0], at: [0, 0.36, -1.25], fov: 31, hide: [...wheels, ...front], ...brakes, ...still },
	{ name: 'left corner', from: [1.9, 0.85, 2.45], at: [0.6, 0.55, 1.33], fov: 30, hide: [...wheels, ...rear], ...brakes, ...still },
	{ name: 'left corner, from the car', from: [-0.55, 0.85, 2.3], at: [0.55, 0.5, 1.33], fov: 34, hide: [...wheels, ...rear], ...brakes, ...still },
	{ name: 'left lock', from: [0, 2.9, 3.1], at: [0, 0.4, 1.1], fov: 36, hide: [...winter, ...rear], joints: { 'steering-wheel-turn': 595.8 }, ...brakes },
	{ name: 'right lock', from: [0, 2.9, 3.1], at: [0, 0.4, 1.1], fov: 36, hide: [...winter, ...rear], joints: { 'steering-wheel-turn': -595.8 }, ...brakes },
	{ name: 'left lock, from below', from: [0, -2.0, 1.2], at: [0, 0.4, 1.21], fov: 45, hide: [...winter, ...rear], joints: { 'steering-wheel-turn': 595.8 }, ...brakes, ...still },
	{ name: 'full bump, from the front', from: [0, 0.55, 4.6], at: [0, 0.5, 1.3], fov: 32, hide: [...winter, ...rear], joints: { 'front-lower-arm-swing': up }, ...brakes, ...still },
	{ name: 'full droop, from the front', from: [0, 0.55, 4.6], at: [0, 0.5, 1.3], fov: 32, hide: [...winter, ...rear], joints: { 'front-lower-arm-swing': down }, ...brakes, ...still },
	{ name: 'left wheel up, right one down', from: [0, 0.55, 4.6], at: [0, 0.5, 1.3], fov: 32, hide: [...wheels, ...rear], joints: { 'front-lower-arm-swing': up, 'front-lower-arm-swing@right': down }, ...brakes, ...still },
	{ name: 'rear: left wheel up, right one down', from: [0.5, 0.8, -4.3], at: [0, 0.35, -1.25], fov: 28, hide: [...wheels, ...front], joints: { 'rear-axle-arm-swing': 11.58, 'rear-axle-arm-swing@right': -9.32 }, ...brakes, ...still },
	{ name: 'front, apart', from: [2.1, 1.35, 3.3], at: [0.28, 0.42, 0.98], fov: 40, height: 900, hide: [...rear, 'drive-shaft-right-inner', 'drive-shaft-right-plunge', 'drive-shaft-right-outer', 'drive-shaft-right-inner-boot', 'drive-shaft-right-outer-boot'], apart: 1, ...still },
	{ name: 'rear, apart', from: [1.7, 1.0, -2.6], at: [0.45, 0.5, -1.2], fov: 32, hide: front, apart: 1, ...still },
	{ name: 'from below, as the crash lab photographed it', from: [0, -1.22, 1.6], at: [0, 0.4, 1.35], fov: 47, hide: [...wheels, ...rear], ...brakes, ...still },
	{ name: 'steering', from: [-1.5, 1.35, 1.9], at: [0.2, 0.58, 0.85], fov: 35, hide: [...rear, 'front-subframe'], ...still }
];
