/** What blender/stills.mjs draws. */
const still = { ground: false };
const M = [0, 1.05, -0.5];
export const SHOTS = [
	{ name: 'from the second row, to the front', from: [0.1, 1.15, -1.2], at: [0.05, 1.28, 0.6], fov: 72, ...still },
	{ name: 'from the front, to the rear', from: [0.3, 1.2, 0.5], at: [-0.1, 1.2, -1.6], fov: 72, ...still },
	{ name: 'from below', from: [0, -1.6, -0.6], at: [0, 1.2, -0.62], fov: 40, ...still },
	{ name: 'left side', from: [-2.6, 1.0, -0.5], at: [0.6, 0.95, -0.6], fov: 46, hide: ['headlining', ...['front', 'center', 'rear'].map((k) => `roof-pad-${k}`)], ...still },
	{ name: 'visor down, glasses box open', from: [0.45, 1.2, -0.35], at: [0.15, 1.38, 0.4], fov: 52, joints: { 'visor-left-flip': 100, 'map-lamp-glasses-box-open': 60 }, ...still },
	{ name: 'all apart', from: [1.9, 2.2, -2.8], at: M, fov: 42, apart: 1, ...still }
];
