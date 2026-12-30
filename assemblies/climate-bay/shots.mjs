/** What blender/stills.mjs draws. */
const M = [-0.1, 0.55, 1.6];
export const SHOTS = [
	{ name: 'from the front right', from: [-1.9, 1.5, 3.7], at: M, fov: 26, ground: false },
	{ name: 'from the rear left', from: [1.6, 1.7, 0.1], at: M, fov: 30, ground: false },
	{ name: 'compressor', from: [-0.75, 0.75, 2.35], at: [-0.25, 0.33, 1.79], fov: 24, hide: ['condenser', 'condenser-cushion-left', 'condenser-cushion-right', 'discharge-hose'], ground: false },
	{ name: 'service ports and sensor', from: [-0.95, 1.2, 1.9], at: [-0.5, 0.8, 1.5], fov: 20, ground: false },
	{ name: 'heater hoses', from: [0.7, 1.15, 1.75], at: [0.1, 0.62, 1.2], fov: 32, ground: false },
	{ name: 'all apart', from: [-2.1, 1.7, 3.9], at: [-0.1, 0.5, 1.65], fov: 30, apart: 1, ground: false }
];
