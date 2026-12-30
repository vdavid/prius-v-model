/** What blender/stills.mjs draws. */
const M = [0, 0.62, 0.15];
const still = { ground: false };
export const SHOTS = [
	{ name: 'from the driver’s seat', from: [0.75, 1.35, -0.45], at: [0, 0.68, 0.18], fov: 34, ...still },
	{ name: 'from the rear right', from: [-0.9, 1.1, -1.1], at: M, fov: 34, ...still },
	{ name: 'lid open', from: [0.7, 1.4, 0.55], at: M, fov: 36, joints: { 'console-lid-open': 70 }, ...still },
	{ name: 'all apart', from: [1.3, 1.4, -0.7], at: M, fov: 40, apart: 1, ...still },
	{ name: 'like photo lhd-2', from: [0.62, 1.32, -0.55], at: [-0.02, 0.8, 0.22], fov: 26, ...still }
];
