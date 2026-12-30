/** What blender/stills.mjs draws. */
const all = ['floor-cable'];
export const SHOTS = [
	{ name: 'from below, front', from: [-1.2, -0.9, 0.4], at: [0, 0.5, 1.0], fov: 32, ground: false },
	{ name: 'behind the engine', from: [1.0, 1.4, 2.4], at: [0.05, 0.6, 1.1], fov: 26, ground: false },
	{ name: 'to the battery', from: [-0.9, 1.1, 1.2], at: [-0.05, 0.42, 0.72], fov: 24, ground: false },
	{ name: 'all of it', from: [-3.2, 1.8, 1.2], at: [-0.2, 0.5, -0.2], fov: 38, ground: false }
];
