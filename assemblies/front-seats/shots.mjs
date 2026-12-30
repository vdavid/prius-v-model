/** What blender/stills.mjs draws. */
const M = [0, 0.8, -0.05];
export const SHOTS = [
	{ name: 'from the front left', from: [2.6, 1.7, 2.9], at: M, fov: 24, ground: false },
	{ name: 'from behind', from: [1.6, 1.8, -3.2], at: M, fov: 24, ground: false },
	{ name: 'side', from: [6, 0.85, -0.05], at: [0, 0.85, -0.05], fov: 12, ground: false },
	{ name: 'driver up and forward, passenger reclined', from: [2.6, 1.7, 2.9], at: M, fov: 27, ground: false, joints: { 'front-seat-left-slide': 120, 'front-seat-left-height': 48, 'front-headrest-left-slide': 60, 'front-seat-right-recline': -70, 'front-seat-right-slide': 120 } }
];
