/** What blender/stills.mjs draws. */
const M = [-0.28, 0.5, 1.55];
export const SHOTS = [
	{ name: 'from the front right', from: [-1.3, 0.9, 2.7], at: M, fov: 27, ground: false },
	{ name: 'filter, from below', from: [0.25, -0.1, 1.05], at: [-0.33, 0.3, 1.47], fov: 18, ground: false },
	{ name: 'filter, unscrewed', from: [0.25, 0.1, 1.05], at: [-0.28, 0.29, 1.47], fov: 20, joints: { 'oil-filter-screw': 14400 }, ground: false },
	{ name: 'dipstick, pulled', from: [-1.3, 0.9, 2.7], at: [-0.28, 0.66, 1.6], fov: 34, joints: { 'oil-dipstick-slide': 300 }, ground: false },
	{ name: 'all apart', from: [-0.2, 0.5, 2.9], at: [-0.25, 0.6, 1.5], fov: 36, apart: 1, ground: false }
];
