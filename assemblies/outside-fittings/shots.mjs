/** What blender/stills.mjs draws: all of it alone, from both ends. On the car: assemblies/body/shots.mjs. */
export const SHOTS = [
	{ name: 'front', from: [2.6, 1.6, 4.6], at: [0, 0.55, 1.5], fov: 34, width: 1300, height: 760 },
	{ name: 'rear', from: [2.6, 1.3, -4.9], at: [0, 0.7, -1.2], fov: 34, width: 1300, height: 760 },
	{ name: 'above', from: [0.01, 7.5, 0], at: [0, 0.6, 0], fov: 38, width: 1300, height: 760 },
	{ name: 'left front liner, from the wheel', from: [2.4, 0.35, 1.7], at: [0.7, 0.45, 1.39], fov: 26, only: ['front-wheel-liner-left', 'front-wheel-liner-screw-1', 'front-wheel-liner-screw-2', 'front-wheel-liner-screw-3', 'front-wheel-liner-screw-4', 'front-wheel-liner-screw-5', ...[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((k) => `front-wheel-liner-clip-${k}`)], ground: false },
	{ name: 'left front liner, from the bay', from: [-0.7, 1.35, 2.3], at: [0.7, 0.45, 1.39], fov: 26, only: ['front-wheel-liner-left'], ground: false },
	{ name: 'left rear liner', from: [1.9, 0.15, -0.6], at: [0.72, 0.5, -1.39], fov: 30, only: ['rear-wheel-liner-left', ...[1, 2, 3, 4, 5].map((k) => `rear-wheel-liner-clip-${k}`)], ground: false },
	{ name: 'behind the front bumper', from: [1.5, 1.5, 3.4], at: [0.35, 0.42, 2.05], fov: 26, only: ['front-air-frame', 'radiator-side-deflector-left', 'radiator-side-deflector-right', 'front-air-duct-left', 'front-air-duct-right', 'front-beam-foot-left', 'front-beam-foot-right', 'front-bumper-side-support-left'], ground: false },
	{ name: 'wall beside the radiators', from: [1.7, 0.6, 2.2], at: [0.42, 0.42, 2.05], fov: 22, only: ['radiator-side-deflector-left'], ground: false }
];
