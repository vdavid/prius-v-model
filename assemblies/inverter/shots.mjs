/** What blender/stills.mjs draws. */
const M = [0.34, 0.72, 1.76];
export const SHOTS = [
	{ name: 'closed', from: [1.0, 1.5, 2.9], at: M, fov: 24, ground: false },
	{ name: 'from the rear left', from: [1.35, 1.35, 0.75], at: M, fov: 26, ground: false },
	{ name: 'right side', from: [-0.8, 1.15, 2.2], at: M, fov: 24, ground: false },
	{ name: 'from below', from: [0.9, 0.0, 2.6], at: M, fov: 26, ground: false },
	{ name: 'from above', from: [0.34, 2.3, 1.75], at: M, fov: 20, ground: false },
	{ name: 'all apart', from: [1.4, 1.9, 3.7], at: [0.34, 0.8, 1.72], fov: 26, apart: 1, ground: false }
];
