/** What blender/stills.mjs draws. */
const only = { ground: false };
export const SHOTS = [
	{ name: 'from below, with exhaust and tank', from: [1.6, -4.4, 0.3], at: [0, 0.25, 0.15], fov: 40, width: 1100, height: 620, with: ['exhaust', 'fuel'], ...only },
	{ name: 'covers alone, from the front left', from: [2.6, 2.2, 4.3], at: [0, 0.2, 0.85], fov: 33, ...only },
	{ name: 'engine cover from below', from: [0.0, -1.9, 1.35], at: [0, 0.18, 1.62], roll: Math.PI, fov: 34, only: ['engine-under-cover', 'engine-under-cover-flap', 'subframe-under-cover', 'mount-engine-under-cover-clip'], width: 1100, height: 760, ...only },
	{ name: 'floor covers from below', from: [0, -2.4, 0.1], at: [0, 0.2, 0.3], roll: Math.PI, fov: 34, width: 1100, height: 760, ...only },
	{ name: 'all apart', from: [2.4, 1.3, 4.0], at: [0, 0.1, 0.85], fov: 36, apart: 1, ...only }
];
