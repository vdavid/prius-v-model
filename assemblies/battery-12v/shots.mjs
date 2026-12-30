/** What blender/stills.mjs draws. The left side of the car is at the right of a picture from behind. */
const M = [-0.69, 0.66, -1.83];
const view = { from: [0.35, 1.35, -2.5], at: M, fov: 24, ground: false };
export const SHOTS = [
	{ name: 'from the boot', ...view },
	{ name: 'plus, open', from: [0.0, 1.3, -2.3], at: [-0.69, 0.75, -1.86], fov: 18, takeOff: ['battery-12v-positive-cover'], hide: ['battery-12v-positive-cover'], ground: false },
	{ name: '1 minus clamp off', ...view, takeOff: ['battery-12v-negative-clamp'] },
	{ name: '2 battery out', ...view, takeOff: ['battery-12v'] },
	{ name: 'tray, from the front', from: [-0.1, 1.2, -0.9], at: M, fov: 26, hide: ['battery-12v'], ground: false },
	{ name: 'all apart', from: [0.6, 1.5, -2.9], at: [-0.69, 0.85, -1.85], fov: 28, apart: 1, ground: false }
];
