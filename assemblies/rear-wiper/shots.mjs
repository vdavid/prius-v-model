/** What blender/stills.mjs draws. */
const at = [0.02, 1.12, -2.22];
export const SHOTS = [
	{ name: 'parked', from: [0.35, 1.45, -3.1], at: [0.12, 1.13, -2.22], fov: 22, ground: false },
	{ name: 'halfway', from: [0.35, 1.45, -3.1], at: [0.05, 1.2, -2.2], fov: 30, ground: false, joints: { 'rear-wiper-turn': 80 } },
	{ name: 'from inside', from: [-0.35, 1.3, -1.7], at: [-0.04, 1.09, -2.19], fov: 26, ground: false },
	{ name: 'motor', from: [-0.45, 1.35, -2.65], at: [-0.06, 1.08, -2.19], fov: 22, ground: false, hide: ['rear-wiper-arm'] },
	{ name: 'arm from below', from: [0.2, 0.75, -1.75], at: [0.16, 1.12, -2.23], fov: 24, ground: false, hide: ['rear-wiper-motor'] },
	{ name: 'apart', from: [0.6, 1.6, -3.1], at, fov: 24, ground: false, apart: 1 }
];
