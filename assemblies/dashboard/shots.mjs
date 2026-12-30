/** What blender/stills.mjs draws. The first is Toyota UK's cabin photo, mirrored. */
const M = [0, 0.93, 0.62];
const still = { ground: false };
export const SHOTS = [
	{ name: 'from the seats', from: [0.278, 1.336, -0.725], at: [0.12, 1.0, 0.45], fov: 42, ...still },
	{ name: 'the center stack', from: [-0.02, 1.25, -0.2], at: [-0.02, 0.93, 0.62], fov: 34, ...still },
	{ name: 'from the driver’s side', from: [1.3, 1.5, -0.3], at: M, fov: 38, ...still },
	{ name: 'from the front, behind it', from: [-0.9, 1.5, 2.6], at: [0, 0.9, 0.85], fov: 32, ...still },
	{ name: 'both glove boxes open', from: [-0.05, 1.35, -0.25], at: [-0.38, 0.85, 0.7], fov: 42, joints: { 'glove-lid-upper-open': 50, 'glove-door-lower-open': 42 }, ...still },
	{ name: 'lower box out: the cabin filter’s lid', from: [-0.1, 0.95, -0.2], at: [-0.36, 0.8, 0.8], fov: 38, takeOff: ['glove-door-lower'], with: ['climate-cabin'], ...still },
	{ name: 'all apart', from: [1.4, 1.7, -1.9], at: [0, 0.92, 0.6], fov: 42, apart: 1, ...still }
];
