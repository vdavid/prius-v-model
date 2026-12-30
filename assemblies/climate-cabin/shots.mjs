/** What blender/stills.mjs draws. */
const M = [-0.13, 0.7, 0.98];
const OPEN = ['heater-box', 'evaporator', 'heater-core', 'electric-heater', 'temperature-flap', 'face-flap', 'foot-flap', 'windshield-flap', 'blower-case', 'intake-flap', 'cabin-filter', 'cabin-filter-lid', 'blower-wheel', 'blower-motor'];
const half = (name, joints) => ({ name, from: [1.5, 0.95, 0.75], at: [0, 0.7, 0.975], fov: 20, joints, cut: [{ nodes: OPEN.slice(0, 8), away: [[1, 0, 0, 0.02]] }], hide: ['temperature-servo', 'temperature-servo-gear', 'mode-servo', 'mode-servo-gear', 'mode-cam', 'climate-computer', 'climate-harness'], ground: false });
export const SHOTS = [
	{ name: 'from the cabin', from: [0.55, 1.15, -0.55], at: M, fov: 27, ground: false },
	{ name: 'from the front right', from: [-1.4, 1.35, 2.1], at: M, fov: 27, ground: false },
	{ name: 'driver’s side: the servo motors', from: [1.35, 1.0, 0.75], at: [0.12, 0.72, 0.98], fov: 24, ground: false },
	half('cold air to the face', {}),
	half('warm air to the feet', { 'temperature-servo-gear-turn': 22.5, 'mode-servo-gear-turn': 120 }),
	{ name: 'all apart', from: [0.9, 1.5, -1.4], at: [-0.12, 0.7, 0.95], fov: 36, apart: 1, ground: false }
];
