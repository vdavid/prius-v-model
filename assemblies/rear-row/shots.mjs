/** What blender/stills.mjs draws. */
const M = [0, 0.8, -1.45];
const FLAT = { 'third-seat-left-fold': 111, 'third-buckle-left-stow': 90, 'third-buckle-right-stow': 90 };
export const SHOTS = [
	{ name: 'from the front left', from: [2.6, 1.8, 1.2], at: M, fov: 25, ground: false },
	{ name: 'from behind', from: [1.5, 1.9, -4.4], at: M, fov: 25, ground: false },
	{ name: 'left one folded', from: [2.6, 1.8, 1.2], at: M, fov: 25, ground: false, joints: FLAT },
	{ name: 'left one folded, from behind', from: [1.5, 1.9, -4.4], at: M, fov: 25, ground: false, joints: FLAT },
	{ name: 'side, halfway', from: [6, 0.8, -1.4], at: [0, 0.8, -1.4], fov: 11, ground: false, joints: { 'third-seat-left-fold': 60, 'third-seat-right-fold': 60 } },
	{ name: 'side, both folded', from: [6, 0.8, -1.4], at: [0, 0.8, -1.4], fov: 11, ground: false, joints: { ...FLAT, 'third-seat-right-fold': 111 } },
	{ name: 'close', from: [1.1, 1.6, -0.2], at: [0.1, 0.85, -1.55], fov: 36, ground: false },
	{ name: 'belts on', from: [1.1, 1.8, 0.0], at: [0.1, 0.9, -1.55], fov: 40, ground: false, joints: { 'third-belt-left-pull': 530.0, 'third-belt-right-pull': 200 } }
];
