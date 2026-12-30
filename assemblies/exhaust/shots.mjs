/** What blender/stills.mjs draws. */
const only = { ground: false };
export const SHOTS = [
	{ name: 'all, from the front left', from: [3.6, 1.7, 2.6], at: [-0.2, 0.35, -0.35], fov: 31, ...only },
	{ name: 'with fuel system and axles, from below', from: [1.5, -4.4, -0.35], at: [-0.1, 0.3, -0.35], fov: 40, width: 1100, height: 620, with: ['fuel', 'steering-and-suspension'], ...only },
	{ name: 'manifold, from behind', from: [0.75, 0.95, 0.35], at: [-0.08, 0.53, 1.3], fov: 24, ...only },
	{ name: 'catalysts and heat recovery', from: [0.95, 0.85, 1.25], at: [-0.02, 0.27, 0.68], fov: 34, ...only },
	{ name: 'silencer', from: [-1.7, 0.95, -2.7], at: [-0.38, 0.34, -1.55], fov: 27, ...only },
	{ name: 'all apart', from: [3.4, 1.9, 2.6], at: [-0.15, 0.3, -0.2], fov: 36, apart: 1, ...only }
];
