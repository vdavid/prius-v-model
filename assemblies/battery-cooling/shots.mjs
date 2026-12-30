/** What blender/stills.mjs draws. */
const at = [-0.36, 0.3, -0.14];
export const SHOTS = [
	{ name: 'from the front', from: [-0.75, 0.85, 0.75], at, fov: 26, ground: false },
	{ name: 'from the rear left', from: [0.45, 0.75, -0.95], at, fov: 26, ground: false },
	{ name: 'without the grille', from: [-0.62, 0.8, 0.35], at: [-0.465, 0.3, -0.11], fov: 24, ground: false, hide: ['battery-intake-duct-1'] },
	{ name: 'cut open', from: [-0.7, 0.7, 0.6], at: [-0.45, 0.31, -0.11], fov: 26, ground: false, cut: [{ nodes: ['battery-intake-duct-1', 'battery-blower-bracket', 'battery-blower', 'battery-blower-motor', 'battery-blower-wheel'], away: [[0, 0, 1, -0.11]] }] },
	{ name: 'apart', from: [-1, 0.9, 0.9], at: [-0.38, 0.33, -0.14], fov: 28, ground: false, apart: 1 },
	{ name: 'grille', from: [-0.6, 0.62, 0.35], at: [-0.465, 0.355, -0.1], fov: 20, ground: false }
];
