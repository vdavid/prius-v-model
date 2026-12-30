/** What blender/stills.mjs draws. */
const M = [0.1, 0.3, -0.75];
const only = { ground: false };
export const SHOTS = [
	{ name: 'all, from the front left', from: [3.4, 2.4, 2.6], at: [0.25, 0.4, -0.35], fov: 24, ...only },
	{ name: 'tank, from above', from: [0.05, 2.9, -0.75], at: [0.05, 0.3, -0.76], fov: 22, ...only },
	{ name: 'tank, from below', from: [0.35, -1.6, 0.35], at: [0.02, 0.24, -0.74], fov: 34, ...only },
	{ name: 'the pump comes out', from: [1.0, 1.1, 0.45], at: [0.0, 0.42, -0.68], fov: 30, takeOff: ['fuel-pump-plate'], ...only },
	{ name: 'filler, from the rear left', from: [2.2, 1.3, -2.9], at: [0.52, 0.6, -1.45], fov: 26, ...only },
	{ name: 'all apart', from: [2.6, 1.9, 1.6], at: [0.25, 0.4, -0.7], fov: 27, apart: 1, ...only }
];
