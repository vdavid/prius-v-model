export const SHOTS = [
	{ name: 'front', from: [3.93, 1.9, 5.95], at: [0.1, 0.8, 0.3], fov: 26 },
	{ name: 'rear', from: [4.6, 1.9, -6.4], at: [0, 0.8, -0.4], fov: 24 },
	{ name: 'left tail lamp', from: [1.5, 1.15, -3.3], at: [0.695, 1.02, -2.03], fov: 20, ground: false },
	{ name: 'left tail lamp, from inside', from: [0.45, 1.2, -0.9], at: [0.695, 1.02, -2.03], fov: 24, ground: false },
	{ name: 'left headlamp', from: [1.45, 1.15, 3.4], at: [0.62, 0.79, 1.9], fov: 17, ground: false },
	{ name: 'left headlamp, from inside', from: [0.4, 1.15, 0.9], at: [0.62, 0.78, 1.85], fov: 26, only: ['headlamp-housing-left', 'headlamp-cover-left', 'headlamp-cap-left', 'headlamp-level-motor-left', 'headlamp-level-seal-left', 'headlamp-cord-left', 'headlamp-mount-rear-left', 'headlamp-mount-middle-left', 'headlamp-mount-inner-left', 'headlamp-mount-outer-left', 'headlamp-mount-lower-left'], ground: false },
	{ name: 'left fog lamp', from: [0.75, 0.5, 2.75], at: [0.535, 0.36, 2.2], fov: 20, ground: false },
	{ name: 'left fog lamp, from inside', from: [0.4, 0.55, 1.7], at: [0.535, 0.36, 2.19], fov: 20, only: ['front-fog-lamp-housing-left', 'front-fog-lamp-inside-left', 'front-fog-lamp-left', 'front-fog-lamp-screw-left', 'front-fog-lamp-bulb-left', 'front-fog-lamp-bolt-left'], ground: false }
];
