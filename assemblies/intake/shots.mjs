/** What blender/stills.mjs draws. */
const M = [-0.12, 0.75, 1.76];
export const SHOTS = [
	{ name: 'from the front left', from: [1.1, 1.6, 3.2], at: M, fov: 24, ground: false },
	{ name: 'from the rear left', from: [1.1, 1.5, 0.4], at: M, fov: 26, ground: false },
	{ name: 'from below in front', from: [-0.8, 0.1, 3.0], at: M, fov: 24, ground: false },
	{ name: 'from above', from: [-0.12, 2.5, 1.74], at: M, fov: 26, ground: false },
	{ name: 'all apart', from: [1.2, 1.7, 3.6], at: [-0.1, 0.85, 1.76], fov: 24, apart: 1, ground: false }
];
