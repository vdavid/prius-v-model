/** What blender/stills.mjs draws: the whole car from outside, in both lights and as a zebra, everything open, and its details. */
const front = { from: [3.93, 1.35, 5.95], at: [0.15, 0.74, 0.25], fov: 25, width: 1500, height: 850 };
const rear = { from: [4.66, 1.45, -6.4], at: [0.05, 0.76, -0.35], fov: 23, width: 1500, height: 850 };
const side = { from: [14, 0.95, 0], at: [0, 0.78, 0], fov: 19, width: 1500, height: 720 };
/** With the other assemblies, by joins.json. The brakes' file has both sets of wheels: the winter ones are on this car now, and in the photos of June 2023 too. */
const car = { with: ['glass', 'lamps', 'body-shell', 'brakes-and-wheels', 'spark-plug-area', 'license-plates', 'outside-fittings', 'rear-wiper', 'door-mirrors'], right: ['front-left', 'rear-left'], hide: ['wheel-summer-front', 'wheel-summer-rear'] };
const close = { ...car, fov: 16, ground: false };
const OPEN = { 'front-door-turn': 58, 'rear-door-turn': 64, 'hood-turn': 66, 'tailgate-turn': 66, 'fuel-lid-turn': 75, 'front-door-window-turn': 7, 'rear-door-window-turn': 5 };

export const SHOTS = [
	{ name: 'front, outdoors', ...front, ...car, place: 'outdoor' },
	{ name: 'rear, outdoors', ...rear, ...car, place: 'outdoor' },
	{ name: 'side', ...side, ...car },
	{ name: 'front, studio', ...front, ...car },
	{ name: 'rear, studio', ...rear, ...car },
	{ name: 'straight ahead', from: [0, 1.16, 9], at: [0, 0.8, 2], fov: 15, ...car },
	{ name: 'zebra, front', ...front, zebra: true },
	{ name: 'zebra, rear', ...rear, zebra: true },
	{ name: 'zebra, side', ...side, zebra: true },
	{ name: 'all open, front', ...front, fov: 32, ...car, joints: OPEN },
	{ name: 'all open, rear', ...rear, fov: 32, ...car, joints: OPEN },
	{ name: 'all open, from above', from: [0.01, 13, -0.1], at: [0, 0.8, -0.1], fov: 27, ...car, joints: OPEN },
	{ name: 'headlamp', ...close, from: [1.75, 1.15, 4.3], at: [0.68, 0.78, 1.95], fov: 14 },
	{ name: 'tail lamp', ...close, from: [2.4, 1.2, -4.0], at: [0.74, 0.98, -2.02], fov: 14 },
	{ name: 'front corner', ...close, from: [1.9, 0.75, 3.6], at: [0.72, 0.42, 2.0], fov: 22 },
	{ name: 'mirror', ...close, from: [2.4, 1.4, 2.2], at: [0.95, 1.02, 0.9], fov: 18, joints: { 'door-mirror-fold': 0 } },
	{ name: 'spoiler', ...close, from: [2.2, 2.2, -4.2], at: [0.2, 1.4, -1.9], fov: 22 },
	{ name: 'tailgate', ...close, from: [0.5, 1.2, -5.2], at: [0, 0.95, -2.2], fov: 24 },
	{ name: 'fuel flap, open', ...close, with: [...car.with, 'fuel'], from: [2.1, 1.2, -2.0], at: [0.82, 0.86, -1.6], fov: 22, joints: { 'fuel-lid-turn': 75 } },
	{ name: 'phone', ...front, ...car, fov: 34, width: 412, height: 300, light: true }
];
