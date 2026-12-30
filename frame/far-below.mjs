/**
 * All of the underbody at once: two more of NHTSA's photos of 2013 Prius v, turned on their side after a crash test and taken from 14 to 16 m
 * away (tests 8108, P101, and 8110, P069), fitted together with those from 1.4 m below (`underbody.mjs`). Near and far views of the
 * same bolt give its height too, which is what places tank, exhaust, and covers. `node frame/fit.mjs far-below`.
 * 8110 hit a pole with its left side: its front half is 50 mm askew, so only points behind the seats count there. It's a Nikon at 68 mm, so its lens is known.
 * Axes as in underbody.mjs: up from the ground, rear from the middle between the axles, right.
 */
import { PHOTOS as NEAR, SIZES as NEAR_SIZES } from './underbody.mjs';

const [P24, P26, SIDE, POLE] = ['v08106P024.jpg', 'v08106P026.jpg', 'v08108P101.jpg', 'v08110P069.jpg'];
/** What shows in more than one photo: [near photo, x, y there, in 8108, in 8110], and a first guess of its height. */
const SEEN = {
	barL: [P26, [352, 126], [1089.2, 436.8], [1109, 488], 300], barR: [P26, [354, 1077], [1090.8, 729.6], [1115.3, 824.4], 300],
	plugA: [P26, [894, 616], [1258.4, 588.4], [1304.8, 658.9], 260], plugB: [P26, [1268, 697], [1381.2, 615.2], [1446.6, 687.4], 260],
	tubL: [P26, [1114, 436], [1327.2, 523.2], [1383.2, 589.1], 260], tubR: [P26, [1108, 748], [1329.2, 624.8], [1380.9, 706.5], 260],
	tailL: [P26, [1325, 296], null, [1470.2, 534.2], 350], tailR: [P26, [1327, 894], null, [1475.2, 765], 350],
	tabL: [P26, [1467, 459], [1451.2, 538], [1526.4, 595], 300], tabR: [P26, [1467, 733], [1452.8, 629.2], [1528.2, 701], 300],
	shieldA: [P26, [269, 636], [1064, 597.2], [1084.4, 674.3], 260], shieldB: [P26, [250, 765], [1053.2, 640.8], [1072.7, 724.2], 260],
	hanger: [P26, [692, 720], [1194.4, 621.2], [1231.3, 697], 300], hanger2: [P26, [868, 719], [1250, 620.8], [1294.8, 695.2], 300],
	pit: [P26, [187, 424], [1028.8, 532], [1039.6, 596.8], 260], tip: [P26, [1397, 1003], [1424, 715.6], [1503.7, 797.2], 280],
	railA: [P26, [1097, 214], null, [1383.6, 501.6], 350], railB: [P26, [1160, 210], null, [1408.6, 499.8], 350],
	braceL: [P24, [1582.5, 356], [578.6, 514.9], null, 200], braceR: [P24, [1585, 827.5], [578.3, 653.5], null, 200],
	coverA: [P24, [1413, 345.5], [529, 511.4], null, 230], coverB: [P24, [1446, 407.5], [537.4, 529.1], null, 230], coverC: [P24, [1447, 474], [537, 548.5], null, 230],
	coverD: [P24, [1448.5, 541], [536.7, 567.9], null, 230], coverE: [P24, [1382, 632], [516.9, 593.6], null, 230], coverF: [P24, [1402, 778], [522.1, 635.2], null, 230],
	coverG: [P24, [1416.5, 840], [527.7, 654.6], null, 230], coverH: [P24, [1308.5, 690.5], [496.8, 610.6], null, 230], coverI: [P24, [1307, 496.5], [497.2, 554.7], null, 230],
	holeA: [P24, [1260.5, 460], [481.6, 543.3], null, 230], holeB: [P24, [1251.5, 552], [480.2, 569.3], null, 230], floorL: [P24, [1534, 426], [571.7, 537.4], null, 300]
};
const place = (name) => (s) => [s[`${name}Up`], s[`${name}Rear`], s[`${name}Out`]];
const first = ([, , side, pole, up]) => {
	const [rear, out] = side ? [(side[0] - 812) / 0.284, (side[1] - 583) / 0.284] : [(pole[0] - 796) / 0.324, (pole[1] - 652) / 0.324];
	return [[up, 120], [rear, 400], [out, 400]];
};
export const POINTS = Object.keys(SEEN);
export const SIZES = {
	...NEAR_SIZES,
	...Object.fromEntries(Object.entries(SEEN).flatMap(([name, seen]) => first(seen).map((guess, k) => [`${name}${['Up', 'Rear', 'Out'][k]}`, guess])))
};
const near = (photo) => ({ ...NEAR[photo], points: { ...NEAR[photo].points, ...Object.fromEntries(Object.entries(SEEN).filter(([, [where]]) => where === photo).map(([name, [, [x, y]]]) => [name, [x, y, place(name)]])) } });
const far = (k) => Object.fromEntries(Object.entries(SEEN).filter(([, seen]) => seen[k]).map(([name, seen]) => [name, [...seen[k], place(name)]]));
const known = (of) => NEAR[P24].points[of][2];
const nose = NEAR[P24].points.nose[2];
const tail = NEAR[P26].points.tail[2];
const base = '../../sources';
export const PHOTOS = {
	...NEAR, [P24]: near(P24), [P26]: near(P26),
	[SIDE]: { file: `${base}/nhtsa-8108/${SIDE}`, size: [1600, 1200], eye: [-14000, 0, 0], at: [200, 0, 0], roll: 180, lens: 4050, points: {
		...far(2),
		...Object.fromEntries(Object.entries({ armL: [496.8, 480.9], armR: [495.1, 684.4], tubeL: [526.6, 490.3], tubeR: [525.6, 677.8] }).map(([name, at]) => [name, [...at, known(name)]])),
		nose: [153, 570, nose], tail: [1471, 570, tail]
	} },
	[POLE]: { file: `${base}/nhtsa-8110/${POLE}`, size: [1600, 1200], eye: [-16000, 0, 0], at: [200, 0, 0], roll: 180, lens: 5231, points: { ...far(3), tail: [1548, 640, tail] } }
};
