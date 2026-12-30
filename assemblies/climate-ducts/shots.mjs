/** What blender/stills.mjs draws. */
const M = [0, 0.72, 0.75];
const hide = ['outside-temperature-sensor'];
export const SHOTS = [
	{ name: 'from the front left', from: [1.7, 1.7, 2.6], at: M, fov: 30, hide, ground: false },
	{ name: 'from the cabin', from: [-0.7, 1.7, -1.3], at: M, fov: 32, hide, ground: false },
	{ name: 'with the heater box', from: [0.9, 1.5, -0.7], at: [0, 0.76, 0.93], fov: 34, with: ['climate-cabin'], hide, ground: false },
	{ name: 'register under a front seat', from: [0.75, 0.75, -0.45], at: [0.26, 0.32, 0], fov: 20, ground: false }
];
