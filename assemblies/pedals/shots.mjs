/** What blender/stills.mjs draws. */
const FEET = [0.39, 0.66, 1.03];
const still = { ground: false };
export const SHOTS = [
	{ name: 'pedals from the driver’s seat', from: [0.42, 1.2, -0.05], at: FEET, fov: 28, ...still },
	{ name: 'pedals from the left', from: [1.75, 0.95, 0.7], at: FEET, fov: 25, ...still },
	{ name: 'pedals from the right', from: [-0.75, 0.85, 0.65], at: FEET, fov: 25, ...still },
	{ name: 'brake pressed, parking brake set, full throttle', from: [1.75, 0.95, 0.7], at: FEET, fov: 25, joints: { 'brake-pedal-turn': 20, 'parking-pedal-turn': 30, 'accelerator-pedal-turn': 15 }, ...still },
	{ name: 'front cable to the equalizer', from: [1.5, 1.5, -0.3], at: [0.29, 0.42, 0.6], fov: 34, ...still },
	{ name: 'all apart', from: [1.7, 1.1, 0.1], at: FEET, fov: 32, apart: 1, ...still }
];
