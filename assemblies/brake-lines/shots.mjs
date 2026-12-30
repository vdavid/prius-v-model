/** What blender/stills.mjs draws: the lines alone. With the rest of the brakes: system.mjs. */
const right = ['front-left-lines', 'rear-left-lines'];
const still = { ground: false };
export const SHOTS = [
	{ name: 'all lines', from: [3.0, 2.6, 2.4], at: [0, 0.4, 0.05], fov: 37, right, ...still },
	{ name: 'from below, front at the left', from: [0, -4.6, 0.06], at: [0, 0.4, 0.05], roll: Math.PI / 2, fov: 38, right, ...still },
	{ name: 'pump and joints', from: [1.3, 1.25, 2.4], at: [0.36, 0.6, 1.3], fov: 24, ...still },
	{ name: 'left front corner', from: [1.5, 0.8, 2.1], at: [0.58, 0.62, 1.36], fov: 22, ...still },
	{ name: 'left rear corner', from: [1.6, 0.9, -0.3], at: [0.6, 0.35, -1.15], fov: 24, right: ['rear-left-lines'], ...still },
	{ name: 'pump, apart', from: [1.2, 1.0, 2.3], at: [0.4, 0.52, 1.32], fov: 24, apart: 1, ...still }
];
