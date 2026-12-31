/** What blender/stills.mjs draws. */
const M = [-0.12, 0.75, 1.76];
const GAS = ['egr-valve', 'egr-cooler', 'egr-pipe', 'egr-valve-gasket', 'egr-pipe-gasket', 'egr-cooler-gasket', 'mount-egr-pipe-bolt', 'mount-egr-valve-bolt'];
export const SHOTS = [
	{ name: 'from the front left', from: [1.1, 1.6, 3.2], at: M, fov: 24, ground: false },
	{ name: 'from the rear left', from: [1.1, 1.5, 0.4], at: M, fov: 26, ground: false },
	{ name: 'from below in front', from: [-0.8, 0.1, 3.0], at: M, fov: 24, ground: false },
	{ name: 'from above', from: [-0.12, 2.5, 1.74], at: M, fov: 26, ground: false },
	{ name: 'all apart', from: [1.2, 1.7, 3.6], at: [-0.1, 0.85, 1.76], fov: 24, apart: 1, ground: false },
	{ name: 'exhaust gas parts from the left', from: [1.5, 1.05, 2.35], at: [0.12, 0.75, 1.42], fov: 11, only: GAS, ground: false },
	{ name: 'exhaust gas parts from the front', from: [0.7, 1.05, 3.0], at: [0.12, 0.75, 1.42], fov: 10, only: GAS, ground: false },
	{ name: 'cooler and valve cut open', from: [1.6, 1.0, 1.55], at: [0.12, 0.75, 1.42], fov: 13, only: GAS, cut: [{ nodes: ['egr-valve', 'egr-cooler'], away: [[1, 0, 0, 0.13]] }], ground: false }
];
