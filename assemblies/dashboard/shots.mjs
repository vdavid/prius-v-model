/** What blender/stills.mjs draws. The first is Toyota UK's cabin photo, mirrored. */
const M = [0, 0.93, 0.62];
const still = { ground: false };
export const SHOTS = [
	{ name: 'from the seats', from: [0.278, 1.336, -0.725], at: [0.12, 1.0, 0.45], fov: 42, ...still },
	{ name: 'the center stack', from: [-0.02, 1.25, -0.2], at: [-0.02, 0.93, 0.62], fov: 34, ...still },
	{ name: 'from the driver’s side', from: [1.3, 1.5, -0.3], at: M, fov: 38, ...still },
	{ name: 'from the front, behind it', from: [-0.9, 1.5, 2.6], at: [0, 0.9, 0.85], fov: 32, ...still },
	{ name: 'all apart', from: [1.4, 1.7, -1.9], at: [0, 0.92, 0.6], fov: 42, apart: 1, ...still }
];
