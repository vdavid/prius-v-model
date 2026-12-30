/** What blender/stills.mjs draws: the bare body, light gray, since black paint hides all bends. */
const color = { 'body-shell': '#b9bec4' };
export const SHOTS = [
	{ name: 'front', from: [3.93, 1.9, 5.95], at: [0.1, 0.8, 0.3], fov: 26, color },
	{ name: 'rear', from: [4.6, 1.9, -6.4], at: [0, 0.8, -0.4], fov: 24, color },
	{ name: 'below', from: [2.2, -4.6, 2.2], at: [0, 0.5, 0], fov: 40, ground: false, color },
	{ name: 'rear pillar and wheel house, from inside', from: [-0.4, 1.3, -0.5], at: [0.75, 0.85, -1.4], fov: 62, ground: false, color }
];
