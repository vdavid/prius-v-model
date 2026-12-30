/** What blender/stills.mjs draws. */
const ROWS = ['front-seats', 'middle-row', 'rear-row'];
const M = [0, 0.8, -1.1];
const side = (s, by) => ({ [`middle-seat-${s}-tilt`]: 40, [`middle-seat-${s}-fold`]: 70 });
const THIRD = { 'third-seat-left-fold': 111, 'third-seat-right-fold': 111, 'third-buckle-left-stow': 90, 'third-buckle-right-stow': 90 };
const ALL = { ...THIRD, ...side('left'), ...side('right'), 'middle-seat-center-fold': 110 };
const LONG = { ...THIRD, ...side('right'), 'front-seat-right-slide': 120, 'front-seat-right-recline': -70 };
const more = { ground: false, with: ROWS };
export const SHOTS = [
	{ name: 'seven seats', from: [3.6, 3.0, -4.6], at: M, fov: 27, ...more },
	{ name: 'five seats', from: [3.6, 3.0, -4.6], at: M, fov: 27, joints: THIRD, ...more },
	{ name: 'two seats', from: [3.6, 3.0, -4.6], at: M, fov: 27, joints: ALL, ...more },
	{ name: 'something long on the right', from: [3.6, 3.0, -4.6], at: M, fov: 27, joints: LONG, ...more },
	{ name: 'side, two seats', from: [8, 0.85, -0.7], at: [0, 0.85, -0.7], fov: 19, joints: ALL, hide: ['deck-trim-left'], ...more },
	{ name: 'side, seven seats', from: [8, 0.85, -0.7], at: [0, 0.85, -0.7], fov: 19, hide: ['deck-trim-left'], ...more },
	{ name: 'board up', from: [1.2, 2.0, -4.4], at: [0, 0.65, -1.9], fov: 24, joints: { 'deck-board-lift': 60 }, ...more },
	{ name: 'from the tailgate, two seats', from: [0, 1.45, -3.1], at: [0, 0.75, -1], fov: 50, joints: ALL, ...more },
	{ name: 'like photo de-boot', from: [0, 1.38, -3.55], at: [0, 0.86, -1.6], fov: 36, joints: { ...THIRD, 'middle-seat-center-fold': 110 }, ...more },
	{ name: 'cover out', from: [1.5, 1.9, -3.7], at: [0, 0.8, -1.7], fov: 34, joints: { ...THIRD, 'luggage-cover-hang': 763.4, 'luggage-cover-pull': -700, 'luggage-cover-flap-turn': 160 }, ...more },
	{ name: 'tools below the box', from: [0.3, 1.5, -2.9], at: [0, 0.38, -2.02], fov: 26, ground: false, hide: ['deck-board', 'deck-tray', 'luggage-cover', 'luggage-cover-sheet', 'tailgate-sill-plate', 'deck-side-board-left', 'deck-side-board-right', 'deck-side-box'] },
	{ name: 'carpet and mats', from: [1.1, 2.2, 1.9], at: [0, 0.35, 0.05], fov: 42, ground: false }
];
