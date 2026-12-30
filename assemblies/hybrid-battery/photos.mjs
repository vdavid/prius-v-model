/** Places read off photos of three packs, for blender/photos.mjs. The photos are other people's, so only our pixel positions are here. `looks`: places to compare colors at. */
export const ORIGIN = [415, 0, 0];

// Published, so they set the scale: the case's 830 and the flange's 220 (its holes are 100 from the middle).
export const SIZES = { BODY: 92, LID: 330, SHELL_FRONT: 240, hole1: 121, hole2: 456, hole3: 815, recessX0: 315, recessX1: 740, recessZ0: 142, recessZ1: 218, NOSE_TOP: 186, SHIELD: 180 };

const side = (s) => ({
	lidRear: (o) => [830, s * o.BODY, o.LID],
	hole1: (o) => [o.hole1, s * 100, 2],
	hole2: (o) => [o.hole2, s * 100, 2],
	hole3: (o) => [o.hole3, s * 100, 2],
	recessFrontTop: (o) => [o.recessX0, s * o.BODY, o.recessZ1],
	recessRearTop: (o) => [o.recessX1, s * o.BODY, o.recessZ1],
	recessRearBottom: (o) => [o.recessX1, s * o.BODY, o.recessZ0],
	recessFrontBottom: (o) => [o.recessX0, s * o.BODY, o.recessZ0],
	shellFoot: (o) => [o.SHELL_FRONT, s * o.BODY, 8]
});
const left = side(-1);
const right = side(1);
const read = (places, pixels) => Object.fromEntries(Object.entries(pixels).map(([name, [x, y, own]]) => [name, [x, y, own ?? places[name]]]));

export const PHOTOS = {
	'06-left-side.jpg': {
		size: [1600, 1200], eye: [450, -1300, 600], at: [450, 0, 150],
		shot: { hide: ['ducts'], joints: { 'service-plug-lever-turn': 95 } },
		points: read(left, {
			lidRear: [1543, 398], hole3: [1465, 950], hole2: [865, 1005], hole1: [335, 1010],
			recessFrontTop: [590, 680], recessRearTop: [1365, 630], recessRearBottom: [1350, 735], recessFrontBottom: [615, 808],
			shellFoot: [524, 1005], noseFront: [85, 838, (o) => [0, -o.BODY, 135]]
		}),
		looks: { white: [893, 550], 'side, low': [850, 870], 'side, high': [1220, 510], nose: [290, 850], plug: [300, 655] }
	},
	'07-right-side.jpg': {
		size: [1600, 1200], eye: [450, 1300, 600], at: [450, 0, 150],
		shot: { hide: ['ducts'], joints: { 'service-plug-lever-turn': 95 } },
		points: read(right, {
			lidRear: [52, 400], hole3: [130, 973], hole2: [750, 980], hole1: [1248, 957],
			recessRearTop: [255, 620], recessFrontTop: [1015, 650], recessFrontBottom: [995, 770], recessRearBottom: [275, 740],
			shellFoot: [1085, 960], noseTop: [1440, 708, (o) => [2, o.BODY, o.NOSE_TOP]], shieldFoot: [1222, 712, (o) => [o.SHIELD, o.BODY, o.NOSE_TOP]]
		}),
		looks: { white: [845, 510], 'side, low': [450, 868], 'side, high': [980, 540], plug: [1330, 660] }
	},
	'10-rear-ducts.jpg': {
		size: [1024, 768], eye: [1700, -1600, 1400], at: [450, 0, 150],
		points: read(left, {
			lidRear: [745, 372], lidRearRight: [826, 290, (o) => [830, o.BODY, o.LID]], hole3: [718, 635], hole2: [420, 507], hole1: [207, 398],
			recessFrontTop: [300, 297], recessRearTop: [656, 455], recessRearBottom: [650, 492], recessFrontBottom: [305, 342], shellFoot: [283, 425]
		}),
		looks: { white: [420, 305], 'side, front': [370, 315], 'side, rear': [650, 438], duct: [780, 605] }
	}
};
