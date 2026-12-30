/** What blender/stills.mjs draws. */
const M = [0, 0.8, -0.05];
export const SHOTS = [
	{ name: 'from the front left', from: [2.6, 1.7, 2.9], at: M, fov: 24, ground: false },
	{ name: 'from behind', from: [1.6, 1.8, -3.2], at: M, fov: 24, ground: false },
	{ name: 'side', from: [6, 0.85, -0.05], at: [0, 0.85, -0.05], fov: 12, ground: false },
	{ name: 'driver up and forward, passenger reclined', from: [2.6, 1.7, 2.9], at: M, fov: 27, ground: false, joints: { 'front-seat-left-slide': 120, 'front-seat-left-height': 48, 'front-headrest-left-slide': 60, 'front-seat-right-recline': -70, 'front-seat-right-slide': 120 } },
	{ name: 'as one opens the door', from: [1.75, 1.65, 1.25], at: [0.35, 0.86, 0.02], fov: 34, ground: false },
	{ name: 'its rear, from the second row', from: [0.75, 1.35, -1.2], at: [0.33, 0.88, -0.1], fov: 40, ground: false },
	{ name: 'belts on', from: [1.5, 1.6, 1.7], at: [0.25, 0.82, 0.0], fov: 34, ground: false, joints: { 'front-belt-left-pull': 657.3, 'front-belt-right-pull': 330 } },
	{ name: 'reel and buckle', from: [-0.35, 0.75, 0.75], at: [0.55, 0.5, -0.12], fov: 26, ground: false }
];
