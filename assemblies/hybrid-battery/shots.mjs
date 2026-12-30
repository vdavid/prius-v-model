/** What blender/stills.mjs draws. One view per thing that can go wrong, and one at a phone's size. */
const cells = Object.fromEntries(Array.from({ length: 56 }, (_, i) => [`cell-${Math.floor(i / 7) + 1}-${(i % 7) + 1}`, `hsl(${8 + ((i * 137) % 150)}, 70%, 50%)`]));
const shell = ['case-top', 'case-front', 'case-sides'];
const inTheWay = ['air-channels', 'busbars', 'wiring'];
const at = [0, 0.16, 0];
const front = [1.35, 0.95, 1.35];

export const SHOTS = [
	{ name: 'closed', from: front, at, fov: 19 },
	{ name: 'closed-rear', from: [1.3, 0.95, -1.45], at, fov: 19 },
	{ name: 'closed-right', from: [-1.35, 0.95, 1.35], at, fov: 19 },
	{ name: 'open', from: front, at, fov: 19, hide: shell },
	{ name: 'colored', from: front, at, fov: 19, hide: [...shell, ...inTheWay], color: cells },
	{ name: 'faded', from: front, at, fov: 19, fade: { case: 0.14 }, color: cells, hide: ['air-channels'] },
	{ name: 'exploded', from: [2.1, 1.25, 1.9], at: [0, 0.22, 0], fov: 20, apart: 1 },
	{ name: 'side', from: [4, 0.17, 0], at, fov: 13 },
	{ name: 'top', from: [0.001, 4, 0], at, fov: 13 },
	{ name: 'rear', from: [0.5, 0.45, -1.1], at: [0, 0.16, -0.35], hide: ['ducts'] },
	{ name: 'nose', from: [0.55, 0.55, 0.95], at: [0, 0.13, 0.3], hide: shell },
	{ name: 'nose-left', from: [0.75, 0.6, 0.75], at: [0, 0.13, 0.31], fov: 24, hide: [...shell, 'plug-cover', 'service-plug'] },
	{ name: 'nose-right', from: [-0.6, 0.5, 0.95], at: [0, 0.13, 0.31], fov: 24, hide: [...shell, 'plug-cover', 'service-plug'] },
	{ name: 'ducts', from: [-0.5, 0.35, -1.2], at: [0, 0.14, -0.42], fov: 24 },
	{ name: 'plug-up', from: [-0.55, 0.6, 0.95], at: [0, 0.18, 0.25], hide: ['plug-cover'], joints: { 'service-plug-lever-turn': 95 } },
	{ name: 'labels', from: [-1.3, 0.45, 0.35], at: [-0.09, 0.2, 0.02], fov: 20 },
	{ name: 'phone', from: [1.75, 1.2, 1.75], at, fov: 18, width: 412, height: 380, light: true },
	{ name: 'outdoors', from: front, at, fov: 19, place: 'outdoor' },
	{ name: 'open-outdoors', from: [0.95, 0.6, 1.2], at: [0, 0.15, 0.1], fov: 24, place: 'outdoor', hide: shell }
];
