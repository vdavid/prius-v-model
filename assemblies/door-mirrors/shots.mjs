/** What blender/stills.mjs draws: closed from outside and behind, without its covers, and apart. The left one alone, except beside the door. */
const at = [0.915, 1.03, 0.85];
const one = { fov: 13, ground: false, hide: ['door-mirrors-right'] };
const door = ['mirror-base-left', 'mirror-foot-left', 'mirror-gasket-left', 'mirror-harness-left'];
export const SHOTS = [
	{ name: 'front', ...one, from: [1.2, 1.12, 2.3], at },
	{ name: 'rear', ...one, from: [0.72, 1.12, -0.5], at },
	{ name: 'below', ...one, from: [1.3, 0.1, 1.9], at },
	{ name: 'without cover', ...one, from: [1.2, 1.12, 2.3], at, hide: [...one.hide, 'mirror-cover-left'] },
	{ name: 'without glass', ...one, from: [0.8, 1.12, -0.5], at, hide: [...one.hide, 'mirror-glass-holder-left', 'mirror-glass-plate-left'] },
	{ name: 'inside', ...one, from: [1.2, 1.3, 2.2], at, hide: [...one.hide, 'mirror-cover-left', 'mirror-housing-left', 'mirror-foot-left', 'mirror-lamp-body-left'] },
	{ name: 'folded', ...one, from: [1.6, 1.3, 2.2], at, joints: { 'door-mirror-fold': 62 } },
	{ name: 'apart', ...one, from: [1.6, 1.25, 2.6], at, fov: 26, apart: 1 }
];
