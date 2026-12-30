/** What blender/stills.mjs draws. */
const only = { ground: false };
export const SHOTS = [
	{ name: 'from below, with exhaust and tank', from: [1.6, -4.4, 0.3], at: [0, 0.25, 0.15], fov: 40, width: 1100, height: 620, with: ['exhaust', 'fuel'], ...only },
	{ name: 'covers alone, from the front left', from: [2.6, 2.2, 4.3], at: [0, 0.2, 0.85], fov: 33, ...only },
	{ name: 'flap for the oil change, off', from: [0.9, -1.3, 2.4], at: [-0.12, 0.2, 1.62], fov: 34, takeOff: ['engine-under-cover-flap'], with: ['oil'], ...only },
	{ name: 'all apart', from: [2.4, 1.3, 4.0], at: [0, 0.1, 0.85], fov: 36, apart: 1, ...only }
];
