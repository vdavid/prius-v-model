/**
 * Places read off photos of both left calipers of a Prius Plus (a used parts shop's), for blender/photos.mjs. The photos are
 * other people's, so only our pixel positions are here, as read at a width of 1,600.
 *
 * In a caliper's own terms: `a` is outward along the axle from the disc's middle, `r` away from the axle, `t` up along the pad.
 * The scale comes from the pistons (63.3 and 43 mm). `r` is counted from the pistons' middle: no photo shows the axle.
 */
import { CORNERS, place } from './layout.mjs';

export const ORIGIN = [0, 0, 0];

// [guess, within]: what the pads, the disc, and the pistons leave room for.
export const SIZES = {
	fHoleT: 88, fHoleR: [-45, 12], fPlate0: [-36, 5], fPlate1: [-50, 6], fPinT: 96, fPinR: [15, 12], fHeadA: [-100, 15], fPistonA: [-30, 8], fBackA: [-105, 12],
	fBridgeR: [44, 8], fSlot0: -18, fSlot1: 20, fEdgeA: [46, 10], fEdgeT: 58, fPortT: 0, fPortR: [5, 15], fPortA: [-110, 15], fBleedT: 45, fBleedR: [45, 15], fBleedA: -85,
	fBeamT: 100, fBeamR: [25, 12], fBeamA: [48, 6], fLug: [67, 2], fCyl: [39, 3], fSlotT: -14,
	rHoleT: 57, rHoleR: [-40, 12], rPlate0: [-25, 6], rPlate1: [-38, 7], rPinT: 78, rPinR: [15, 12], rHeadA: [-85, 15], rPistonA: [-22, 8],
	rBridgeR: [36, 8], rWin0: -20, rWin1: 15, rWinT: 16, rEdgeA: [40, 10], rEdgeT: 55, rPortT: 45, rPortR: [15, 15], rPortA: -85, rBleedT: 15, rBleedR: [45, 15], rBleedA: -95,
	rBeamT: 90, rBeamR: [15, 12], rBeamA: [30, 8], rLug: [51, 2],
	// The summer wheel, outward from the disc's hat: the hub's front, and the outer edges of the rim. Standards say 49 and -127.
	wHub: 24, wLip: [49, 3], wBack: [-127, 3]
};

const read = (corner, points) =>
	Object.fromEntries(Object.entries(points).map(([name, [x, y, where]]) => [name, [x * 0.4, y * 0.4, (o) => { const [t, r, a] = where(o); return place(corner, t, CORNERS[corner].pistonR + r, a); }]]));
const PARTS = (corner) => [`${corner}-hub`, `${corner}-hub-body`, ...['outer', 'inner'].map((side) => `${corner}-brake-pad-${side}`), `${corner}-brake-hose`, `mount-${corner}-hose-bolt`, `${corner}-bracket-bolt-1`, `${corner}-bracket-bolt-2`];
const four = (name) => [1, 2, 3, 4].map((k) => `${name}-${k}`);
const SHOTS = {
	front: { hide: ['rear-left', 'front-dust-shield', ...PARTS('front'), ...four('front-hub-body-bolt')], ground: false },
	rear: { hide: ['front-left', 'parking-brake', ...PARTS('rear'), ...four('rear-hub-bearing-bolt')], ground: false }
};
/** A camera beside the caliper, at [t, r, a] from the piston. */
const from = (corner, t, r, a, roll) => ({ size: [640, 480], eye: place(corner, t, CORNERS[corner].pistonR + r, a), at: place(corner, 0, CORNERS[corner].pistonR, -20), roll, lens: 480, shot: SHOTS[corner] });

/** On the front left wheel: `angle` counterclockwise from the rear, as seen from outside, and `z` outward from the disc's hat. */
const wheel = (r, angle, z) => [CORNERS.front.x + r * Math.cos((angle * Math.PI) / 180), CORNERS.front.mount - z, CORNERS.front.z + r * Math.sin((angle * Math.PI) / 180)];
const onWheel = (points) => Object.fromEntries(Object.entries(points).map(([name, [x, y, r, angle, z]]) => [name, [x, y, (o) => wheel(r, angle, typeof z === 'string' ? o[z] : z)]]));
const bare = { hide: ['rear-left', 'wheel-winter-front', 'tire-summer-front', 'tire-valve-front', 'tire-valve-cap-front', 'wheel-cover-front', 'front-caliper', 'front-caliper-bracket', 'front-dust-shield', 'front-hub-body', 'look-front-hub', 'front-brake-disc', 'drive-shaft-nut', ...four('front-hub-body-bolt'), ...['outer', 'inner'].flatMap((side) => [`front-brake-pad-${side}`, `front-pad-clip-${side}-upper`, `front-pad-clip-${side}-lower`]), 'front-bracket-bolt-1', 'front-bracket-bolt-2', ...[1, 2, 3, 4, 5].flatMap((k) => [`hub-bolt-front-${k}`, `wheel-nut-front-${k}`])], ground: false };

export const PHOTOS = {
	'wheel-us-1.jpg': {
		size: [600, 600], eye: [CORNERS.front.x, -3500, 326], at: [CORNERS.front.x, -850, 326], lens: 1900, shot: bare,
		points: onWheel({
			nut1: [253.6, 240.4, 57.15, 126, 12], nut2: [346, 240.4, 57.15, 54, 12], nut3: [372, 321.2, 57.15, -18, 12], nut4: [300.8, 374.8, 57.15, -90, 12], nut5: [228.4, 324.8, 57.15, 198, 12],
			left: [1, 299, 220.7, 180, 'wLip'], right: [599, 299, 220.7, 0, 'wLip'], top: [300, 1, 220.7, 90, 'wLip'], bottom: [300, 599, 220.7, -90, 'wLip']
		})
	},
	'wheel-us-2.jpg': {
		size: [1600, 1600], eye: [CORNERS.front.x + 1900, -2900, 326], at: [CORNERS.front.x, -770, 326], lens: 5000, shot: bare,
		points: onWheel({
			top: [605, 3, 220.7, 90, 'wLip'], bottom: [605, 1597, 220.7, -90, 'wLip'], left: [33, 800, 220.7, 180, 'wLip'], right: [1168, 800, 220.7, 0, 'wLip'],
			boreTop: [553, 690, 30.5, 90, 'wHub'], boreBottom: [553, 910, 30.5, -90, 'wHub'], back: [1568, 800, 220.7, 0, 'wBack'], valve: [623, 1470, 188, -90, 18]
		})
	},
	'front-caliper-used-1.jpg': {
		...from('front', 0, -480, -20, 0),
		points: read('front', {
			boltTop: [1003, 383, (o) => [o.fPinT, o.fPinR, o.fHeadA]], boltBottom: [1066, 940, (o) => [-o.fPinT, o.fPinR, o.fHeadA]],
			backTop: [1118, 470, (o) => [o.fCyl, 0, o.fBackA + 6]], backBottom: [1090, 776, (o) => [-o.fCyl, 0, o.fBackA + 6]],
			lugTop: [600, 351, (o) => [o.fLug, 0, 25]], lugBottom: [610, 806, (o) => [-o.fLug, 0, 25]]
		})
	},
	'front-caliper-used-2.jpg': {
		...from('front', 0, 130, 480, 90),
		points: read('front', {
			holeTop: [353, 257, (o) => [o.fHoleT, o.fHoleR, o.fPlate0]], holeBottom: [1240, 263, (o) => [-o.fHoleT, o.fHoleR, o.fPlate0]],
			pistonTop: [668, 505, (o) => [31.65, 0, o.fPistonA]], pistonBottom: [985, 505, (o) => [-31.65, 0, o.fPistonA]],
			pistonIn: [825, 375, (o) => [0, -31.65, o.fPistonA]], pistonOut: [825, 636, (o) => [0, 31.65, o.fPistonA]],
			beamTop: [150, 630, (o) => [o.fBeamT, o.fBeamR, o.fBeamA]], beamBottom: [1422, 655, (o) => [-o.fBeamT, o.fBeamR, o.fBeamA]],
			edgeTop: [380, 912, (o) => [o.fEdgeT, o.fBridgeR - 12, o.fEdgeA]], edgeBottom: [1168, 950, (o) => [-o.fEdgeT, o.fBridgeR - 12, o.fEdgeA]]
		})
	},
	'front-caliper-used-3.jpg': {
		...from('front', 0, 130, -520, -90),
		points: read('front', {
			holeBottom: [418, 282, (o) => [-o.fHoleT, o.fHoleR, o.fPlate1]], holeTop: [1230, 243, (o) => [o.fHoleT, o.fHoleR, o.fPlate1]],
			boltBottom: [345, 800, (o) => [-o.fPinT, o.fPinR, o.fHeadA]], boltTop: [1338, 762, (o) => [o.fPinT, o.fPinR, o.fHeadA]],
			port: [795, 618, (o) => [o.fPortT, o.fPortR, o.fPortA]], bleeder: [1080, 990, (o) => [o.fBleedT, o.fBleedR, o.fBleedA]]
		})
	},
	'front-caliper-used-4.jpg': {
		...from('front', 0, 480, -20, 180),
		points: read('front', {
			boltBottom: [1077, 135, (o) => [-o.fPinT, o.fPinR, o.fHeadA]], boltTop: [1035, 965, (o) => [o.fPinT, o.fPinR, o.fHeadA]],
			slotA: [560, 418, (o) => [o.fSlotT - 10, o.fBridgeR, o.fSlot1]], slotB: [560, 487, (o) => [o.fSlotT + 10, o.fBridgeR, o.fSlot1]], slotC: [735, 402, (o) => [o.fSlotT - 10, o.fBridgeR, o.fSlot0]], slotD: [733, 488, (o) => [o.fSlotT + 10, o.fBridgeR, o.fSlot0]],
			edgeBottom: [490, 245, (o) => [-o.fEdgeT, o.fBridgeR - 12, o.fEdgeA]], edgeTop: [373, 812, (o) => [o.fEdgeT, o.fBridgeR - 12, o.fEdgeA]],
			bleeder: [1142, 650, (o) => [o.fBleedT, o.fBleedR, o.fBleedA]], port: [1197, 553, (o) => [o.fPortT, o.fPortR, o.fPortA]]
		})
	},
	'rear-caliper-used-1.jpg': {
		...from('rear', 0, -480, -20, 180),
		points: read('rear', {
			boltBottom: [1076, 325, (o) => [-o.rPinT, o.rPinR, o.rHeadA]], boltTop: [1112, 878, (o) => [o.rPinT, o.rPinR, o.rHeadA]],
			lugBottom: [690, 300, (o) => [-o.rLug, 0, 20]], lugTop: [665, 700, (o) => [o.rLug, 0, 20]],
			winA: [722, 517, (o) => [-o.rWinT, o.rBridgeR - 14, o.rWin1]], winB: [722, 640, (o) => [o.rWinT, o.rBridgeR - 14, o.rWin1]],
			port: [1210, 698, (o) => [o.rPortT, o.rPortR, o.rPortA]], bleeder: [1285, 640, (o) => [o.rBleedT, o.rBleedR, o.rBleedA]]
		})
	},
	'rear-caliper-used-2.jpg': {
		...from('rear', 0, 130, 480, -90),
		points: read('rear', {
			holeBottom: [543, 262, (o) => [-o.rHoleT, o.rHoleR, o.rPlate0]], holeTop: [1143, 252, (o) => [o.rHoleT, o.rHoleR, o.rPlate0]],
			pistonBottom: [724, 480, (o) => [-21.5, 0, o.rPistonA]], pistonTop: [950, 480, (o) => [21.5, 0, o.rPistonA]], pistonIn: [838, 385, (o) => [0, -21.5, o.rPistonA]],
			beamBottom: [268, 642, (o) => [-o.rBeamT, o.rBeamR, o.rBeamA]], beamTop: [1440, 628, (o) => [o.rBeamT, o.rBeamR, o.rBeamA]],
			edgeBottom: [512, 880, (o) => [-o.rEdgeT, o.rBridgeR - 8, o.rEdgeA]], edgeTop: [1192, 880, (o) => [o.rEdgeT, o.rBridgeR - 8, o.rEdgeA]]
		})
	},
	'rear-caliper-used-3.jpg': {
		...from('rear', 0, 130, -520, 90),
		points: read('rear', {
			holeTop: [515, 250, (o) => [o.rHoleT, o.rHoleR, o.rPlate1]], holeBottom: [1223, 243, (o) => [-o.rHoleT, o.rHoleR, o.rPlate1]],
			boltTop: [425, 778, (o) => [o.rPinT, o.rPinR, o.rHeadA]], boltBottom: [1320, 805, (o) => [-o.rPinT, o.rPinR, o.rHeadA]],
			port: [555, 685, (o) => [o.rPortT, o.rPortR, o.rPortA]], bleeder: [705, 1010, (o) => [o.rBleedT, o.rBleedR, o.rBleedA]]
		})
	},
	'rear-caliper-used-4.jpg': {
		...from('rear', 0, 480, -20, 0),
		points: read('rear', {
			boltTop: [1106, 215, (o) => [o.rPinT, o.rPinR, o.rHeadA]], boltBottom: [1140, 868, (o) => [-o.rPinT, o.rPinR, o.rHeadA]],
			winA: [668, 403, (o) => [o.rWinT, o.rBridgeR, o.rWin1]], winB: [655, 570, (o) => [-o.rWinT, o.rBridgeR, o.rWin1]],
			winC: [850, 402, (o) => [o.rWinT, o.rBridgeR, o.rWin0]], winD: [845, 568, (o) => [-o.rWinT, o.rBridgeR, o.rWin0]],
			edgeTop: [490, 250, (o) => [o.rEdgeT, o.rBridgeR - 8, o.rEdgeA]], edgeBottom: [383, 755, (o) => [-o.rEdgeT, o.rBridgeR - 8, o.rEdgeA]],
			bleeder: [1315, 455, (o) => [o.rBleedT, o.rBleedR, o.rBleedA]]
		})
	}
};
