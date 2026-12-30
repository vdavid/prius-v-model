/** What blender/stills.mjs draws. */
const M = [0.37, 0.98, 0.47];
const still = { ground: false };
export const SHOTS = [
	{ name: 'from the driver', from: [0.37, 1.24, -0.3], at: M, fov: 34, ...still },
	{ name: 'from the left', from: [1.0, 1.2, -0.1], at: M, fov: 34, ...still },
	{ name: 'from behind', from: [0.95, 1.15, 1.05], at: M, fov: 34, ...still },
	{ name: 'all apart', from: [1.0, 1.3, -0.4], at: M, fov: 42, apart: 1, ...still }
];
