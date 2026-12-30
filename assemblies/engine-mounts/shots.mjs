/** What blender/stills.mjs draws. */
const M = [-0.02, 0.5, 1.6];
export const SHOTS = [
	{ name: 'all four, from the front left', from: [1.7, 1.3, 3.4], at: M, fov: 22, ground: false },
	{ name: 'with engine and transaxle, from the front right', from: [-1.7, 1.2, 3.3], at: M, fov: 22, ground: false, with: ['engine-core', 'transaxle'] },
	{ name: 'right mount', from: [-1.1, 1.15, 2.3], at: [-0.44, 0.78, 1.65], fov: 16, ground: false },
	{ name: 'left mount', from: [-0.15, 0.95, 2.2], at: [0.36, 0.61, 1.55], fov: 18, ground: false },
	{ name: 'front mount', from: [0.75, 0.55, 2.35], at: [0.085, 0.31, 1.81], fov: 18, ground: false },
	{ name: 'rear mount', from: [-0.5, 0.65, 0.75], at: [0.07, 0.32, 1.22], fov: 19, ground: false },
	{ name: 'all apart', from: [1.7, 1.2, 3.4], at: M, fov: 27, apart: 1, ground: false }
];
