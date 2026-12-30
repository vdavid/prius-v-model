/** What blender/stills.mjs draws. */
const M = [0, 0.8, -0.85];
const FLAT = { 'middle-seat-left-tilt': 40, 'middle-seat-left-fold': 70, 'middle-seat-center-fold': 110 };
export const SHOTS = [
	{ name: 'from the front left', from: [2.9, 1.9, 2.1], at: M, fov: 26, ground: false },
	{ name: 'from behind', from: [1.8, 1.9, -4], at: M, fov: 26, ground: false },
	{ name: 'left one halfway, middle flat', from: [2.9, 1.9, 2.1], at: M, fov: 26, ground: false, joints: { 'middle-seat-left-tilt': 40, 'middle-seat-left-slide': 140, 'middle-seat-center-fold': 110 } },
	{ name: 'left and middle flat, from behind', from: [1.8, 1.9, -4], at: M, fov: 26, ground: false, joints: FLAT },
	{ name: 'side, all up', from: [6, 0.85, -0.9], at: [0, 0.85, -0.9], fov: 13, ground: false },
	{ name: 'side, all flat', from: [6, 0.85, -0.9], at: [0, 0.85, -0.9], fov: 13, ground: false, joints: { ...FLAT, 'middle-seat-right-tilt': 40, 'middle-seat-right-fold': 70 } }
];
