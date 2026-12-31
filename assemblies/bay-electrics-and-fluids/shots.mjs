/** What blender/stills.mjs draws. */
const L = [0.5, 0.82, 1.5];
export const SHOTS = [
	{ name: 'fuse box and brakes', from: [1.1, 1.6, 2.6], at: L, fov: 20, ground: false },
	{ name: 'fuse box, open', from: [0.25, 1.55, 1.6], at: [0.646, 0.81, 1.57], fov: 19, hide: ['fuse-box-lid'], joints: { 'jump-terminal-flap-turn': -95 }, ground: false },
	{ name: 'brakes from the rear left', from: [1.2, 1.2, 0.6], at: [0.37, 0.79, 1.33], fov: 22, ground: false },
	{ name: 'washers', from: [-1.7, 0.9, 2.7], at: [-0.58, 0.6, 1.91], fov: 25, ground: false },
	{ name: 'washers from the rear', from: [-0.2, 0.4, 0.9], at: [-0.58, 0.55, 1.91], fov: 26, ground: false },
	{ name: 'all apart', from: [0.9, 1.6, 4.1], at: [0, 0.72, 1.65], fov: 28, apart: 1, ground: false }
];
