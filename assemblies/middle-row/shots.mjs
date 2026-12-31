/** What blender/stills.mjs draws. */
const M = [0, 0.8, -0.85];
const FLAT = { 'middle-seat-left-tilt': 40, 'middle-seat-left-fold': 70, 'middle-seat-center-fold': 110 };
const each = (names) => ['left', 'right', 'center'].flatMap((side) => names.map((one) => one.replace('SIDE', side)));
const soft = each(['middle-seat-SIDE-cushion', 'look-middle-seat-SIDE-back', 'middle-seat-SIDE-lower-back', 'middle-seat-SIDE-back-board']);
const foam = each(['middle-seat-SIDE-cushion-foam', 'middle-seat-SIDE-back-foam']);
const covers = each(['middle-seat-SIDE-side-cover-1', 'middle-seat-SIDE-side-cover-2']);
export const SHOTS = [
	{ name: 'from the front left', from: [2.9, 1.9, 2.1], at: M, fov: 26, ground: false },
	{ name: 'from behind', from: [1.8, 1.9, -4], at: M, fov: 26, ground: false },
	{ name: 'left one halfway, middle flat', from: [2.9, 1.9, 2.1], at: M, fov: 26, ground: false, joints: { 'middle-seat-left-tilt': 40, 'middle-seat-left-slide': 140, 'middle-seat-center-fold': 110 } },
	{ name: 'left and middle flat, from behind', from: [1.8, 1.9, -4], at: M, fov: 26, ground: false, joints: FLAT },
	{ name: 'side, all up', from: [6, 0.85, -0.9], at: [0, 0.85, -0.9], fov: 13, ground: false },
	{ name: 'side, all flat', from: [6, 0.85, -0.9], at: [0, 0.85, -0.9], fov: 13, ground: false, joints: { ...FLAT, 'middle-seat-right-tilt': 40, 'middle-seat-right-fold': 70 } },
	{ name: 'like photo uk-15', from: [-1.15, 1.75, 0.35], at: [0.12, 0.83, -0.95], fov: 40, ground: false },
	{ name: 'belts on', from: [1.5, 1.75, 1.2], at: [0.1, 0.85, -1.0], fov: 38, ground: false, joints: { 'middle-belt-left-pull': 531.11, 'middle-belt-right-pull': 300, 'middle-belt-center-pull': 912.34 } },
	{ name: 'as one opens the rear door', from: [1.75, 1.6, -0.35], at: [0.45, 0.75, -0.9], fov: 34, ground: false },
	{ name: 'without covers: foam and frames', from: [2.4, 1.9, 1.2], at: M, fov: 28, ground: false, hide: [...soft, ...covers, 'middle-seat-left-cushion-foam', 'middle-seat-left-back-foam'] },
	{ name: 'one frame', from: [1.75, 1.35, 0.35], at: [0.45, 0.75, -0.85], fov: 28, ground: false, hide: [...soft, ...covers, ...foam, 'middle-seat-right-group', 'middle-seat-center-group'] },
	{ name: 'one frame, folded', from: [1.75, 1.35, 0.35], at: [0.45, 0.65, -0.85], fov: 28, ground: false, hide: [...soft, ...covers, ...foam, 'middle-seat-right-group', 'middle-seat-center-group'], joints: FLAT }
];
