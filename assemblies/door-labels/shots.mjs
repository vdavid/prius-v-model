/** What blender/stills.mjs draws: both labels alone on the pillar, and with all around them, from where David's photo was taken. */
const at = [0.795, 0.6, -0.115];
export const SHOTS = [
	{ name: 'on the pillar', from: [0.93, 0.7, 0.32], at, fov: 46, with: ['body-shell'], ground: false, width: 700, height: 900 },
	{ name: 'as in the photo: front door open', from: [0.86, 0.9, 0.24], at, fov: 60, with: ['body-shell', 'body', 'doors', 'glass'], joints: { 'front-door-turn': 62 }, ground: false, width: 700, height: 900 }
];
