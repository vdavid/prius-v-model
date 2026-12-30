/**
 * The left front knuckle (43212-12410), fitted to photos of eight used ones, of which one still has its ball joint. X to the rear, Y to the
 * car's right, Z up, from the hub's axis at the face where the hub presses. Turned so that the caliper's two holes stand above each other:
 * how the knuckle really stands comes from the caster. The bore (90 mm) sets the scale.
 */
const R = 45;
/** Hub bolts, by one radius and an angle each in degrees, counted from the rear upward: 1 front upper, 2 rear upper, 3 front lower, 4 rear lower. */
export const SIZES = {
	hR: [57, 6], h1: 114, h2: 66, h3: 239, h4: 317, back: [25, 12], head: [35, 14],
	cX: [-68, 20], c1Z: 72, c2Z: -72, cOut: [-2, 12], cIn: [20, 15],
	s1X: 10, s1Y: 109, s1Z: 180, s2X: 5, s2Y: 108, s2Z: 105, sWide: [30, 4],
	tX: 125, tY: 30, tZ: 0, tTop: [12, 8], jX: 5, jY: 40, jZ: -95, jTop: [20, 10], ballX: 5, ballY: 45, ballZ: -130
};
const h = (k, y) => (s) => [s.hR * Math.cos((s[`h${k}`] * Math.PI) / 180), y === undefined ? 0 : s[y], s.hR * Math.sin((s[`h${k}`] * Math.PI) / 180)];
const c = (k, y) => (s) => [s.cX, s[y], s[`c${k}Z`]];
/** The strut's bolts lie along X, and which face one sees matters. */
const strut = (k, side = 0) => (s) => [s[`s${k}X`] + (side * s.sWide) / 2, s[`s${k}Y`], s[`s${k}Z`]];
/** Tapers: the ball is below. `t` steering, `j` ball joint. */
const taper = (one, top = false) => (s) => [s[`${one}X`], s[`${one}Y`], s[`${one}Z`] + (top ? s[`${one}Top`] : 0)];
const seen = (list) => Object.fromEntries(list.map(([name, x, y, where]) => [name, [x, y, where]]));
export const PHOTOS = {
	'knuckle-l13.jpg': { size: [1920, 1440], points: seen([
		['boreF', 737, 621, () => [-R, 0, 0]], ['boreT', 921, 435, () => [0, 0, R]], ['boreB', 921, 806, () => [0, 0, -R]], ['boreR', 1104, 621, () => [R, 0, 0]],
		['h1', 860, 395, h(1)], ['h2', 1055, 418, h(2)], ['h3', 784, 790, h(3)], ['h4', 1073, 815, h(4)], ['c1', 731, 298, c(1, 'cOut')], ['c2', 617, 857, c(2, 'cOut')],
		['s1', 930, 145, strut(1)], ['t', 1380, 743, taper('t')], ['ball', 893, 1140, (s) => [s.ballX, s.ballY, s.ballZ]], ['j', 895, 1035, taper('j')]
	]) },
	'knuckle-l5.jpg': { size: [640, 480], points: seen([
		['h1', 314, 174, h(1)], ['h2', 393, 217, h(2)], ['h3', 209, 332, h(3)], ['h4', 322, 392, h(4)], ['c1', 283, 108, c(1, 'cOut')], ['c2', 140, 321, c(2, 'cOut')], ['s1', 432, 52, strut(1)]
	]) },
	'knuckle-l8.jpg': { size: [1280, 853], points: seen([
		['h1', 708, 438, h(1, 'back')], ['h2', 622, 398, h(2, 'back')], ['h3', 608, 585, h(3, 'back')], ['h4', 478, 516, h(4, 'back')], ['c1', 796, 441, c(1, 'cIn')], ['c2', 658, 662, c(2, 'cIn')],
		['s1', 829, 147, strut(1, -1)], ['s2', 749, 227, strut(2, -1)], ['t', 365, 355, taper('t')]
	]) },
	'knuckle-l9.jpg': { size: [800, 533], points: seen([
		['h1', 356, 283, h(1, 'back')], ['h2', 376, 220, h(2, 'back')], ['h3', 174, 330, h(3, 'back')], ['h4', 192, 240, h(4, 'back')], ['c1', 378, 305, c(1, 'cIn')], ['c2', 127, 372, c(2, 'cIn')],
		['s1', 657, 332, strut(1, -1)], ['s2', 525, 360, strut(2, -1)], ['t', 315, 122, taper('t')]
	]) },
	'knuckle-l3.jpg': { size: [2048, 1365], points: seen([
		['h1', 1165, 872, h(1, 'head')], ['h2', 1168, 672, h(2, 'head')], ['h3', 672, 850, h(3, 'head')], ['h4', 725, 570, h(4, 'head')], ['c1', 1265, 1055, c(1, 'cIn')], ['c2', 555, 1033, c(2, 'cIn')],
		['s1', 1900, 690, strut(1, -1)], ['s2', 1505, 640, strut(2, -1)]
	]) },
	'knuckle-l12.jpg': { size: [1280, 853], points: seen([
		['h1', 575, 383, h(1, 'head')], ['h2', 594, 432, h(2, 'head')], ['h3', 776, 345, h(3, 'head')], ['h4', 847, 408, h(4, 'head')],
		['s1', 210, 250, strut(1, 1)], ['s2', 448, 222, strut(2, 1)], ['t', 822, 532, taper('t', true)], ['j', 873, 360, taper('j', true)]
	]) },
	'knuckle-l11.jpg': { size: [1920, 1280], points: seen([
		['h1', 1122, 512, h(1, 'head')], ['h2', 970, 517, h(2, 'head')], ['h3', 1195, 745, h(3, 'head')], ['h4', 945, 755, h(4, 'head')], ['c1', 1205, 488, c(1, 'cIn')], ['c2', 1335, 820, c(2, 'cIn')],
		['s1', 1027, 95, strut(1)], ['s2', 1042, 210, strut(2)], ['t', 610, 645, taper('t')], ['j', 1090, 930, taper('j')]
	]) },
	'knuckle-l4.jpg': { size: [1024, 768], points: seen([
		['h1', 487, 288, h(1, 'head')], ['h2', 474, 375, h(2, 'head')], ['h3', 705, 285, h(3, 'head')], ['h4', 712, 415, h(4, 'head')],
		['c2', 734, 245, c(2, 'cIn')], ['s1', 122, 185, strut(1, 1)], ['s2', 337, 198, strut(2, 1)], ['j', 787, 345, taper('j', true)]
	]) }
};
