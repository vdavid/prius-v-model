/** What blender/stills.mjs draws: the bare body, light gray, since black paint hides all bends. */
const color = { 'body-shell': '#b9bec4' };
export const SHOTS = [
	{ name: 'front', from: [3.93, 1.9, 5.95], at: [0.05, 0.72, 0.15], fov: 21, color },
	{ name: 'rear', from: [4.6, 1.9, -6.4], at: [-0.05, 0.76, -0.3], fov: 20, color },
	{ name: 'below', from: [1.6, -4.6, 1.2], at: [0, 0.5, 0], fov: 38, ground: false, color },
	{ name: 'rear pillar and wheel house, from inside', from: [-0.4, 1.3, -0.5], at: [0.75, 0.85, -1.4], fov: 62, ground: false, color },
	{ name: 'front end', from: [1.9, 1.75, 3.1], at: [0.12, 0.62, 1.45], fov: 34, ground: false, color },
	{ name: 'floor and wall, from the rear seats', from: [0.1, 1.45, -1.0], at: [0.1, 0.4, 0.55], fov: 58, ground: false, color }
];
