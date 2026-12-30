/** What blender/stills.mjs draws. */
const M = [0, 0.5, 1.75];
export const SHOTS = [
	{ name: 'from the front left', from: [1.7, 1.5, 3.9], at: M, fov: 24, ground: false },
	{ name: 'from the rear left', from: [1.6, 1.7, 0.1], at: M, fov: 26, ground: false },
	{ name: 'from the rear right', from: [-1.7, 1.4, 0.2], at: M, fov: 26, ground: false },
	{ name: 'from above', from: [0, 3.1, 1.7], at: [0, 0.5, 1.72], fov: 26, ground: false },
	{ name: 'pump and thermostat', from: [-1.05, 0.9, 2.05], at: [-0.38, 0.47, 1.72], fov: 20, hide: ['radiator', 'radiator-fan-shroud', 'inverter-radiator'], ground: false },
	{ name: 'all apart', from: [1.7, 1.9, 4.1], at: [-0.05, 0.6, 1.75], fov: 27, apart: 1, ground: false }
];
