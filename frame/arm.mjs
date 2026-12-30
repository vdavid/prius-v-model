/** The right front lower arm (48068-12300) with its ball joint, fitted to photos of used ones. In the car: `up`, `rear`, and `out` from the middle of the front bushing. The fit wants a Z that no camera looks along, so its axes are up, rear, out. */
const spot = (name, up) => (s) => [up, s[`${name}Rear`], s[`${name}Out`]];
/** The front bushing is 66 mm long, sleeve included, and the rear one 75 mm across (febi 173900, 175697). */
const L = 66;
export const SIZES = { rearRear: 285, rearOut: 45, ovalRear: 45, ovalOut: 130, frontRear: -25, frontOut: 345, backRear: 30, backOut: 350, thirdRear: 0, thirdOut: 300, ballRear: -10, ballOut: 385, bigRear: 190, bigOut: 75 };
export const PHOTOS = {
	'arm-2.jpg': { size: [1280, 853], eye: [900, 120, 180], at: [0, 120, 180], points: {
		sleeveF: [449, 739, () => [0, -L / 2, 0]], sleeveR: [552, 727, () => [0, L / 2, 0]], rear: [993, 663, spot('rear', 30)], rearHigh: [985, 594, (s) => [12, s.rearRear, s.rearOut + 37.5]], rearLow: [985, 718, (s) => [12, s.rearRear, s.rearOut - 37.5]],
		oval: [581, 505, spot('oval', 10)], front: [383, 135, spot('front', 15)], back: [482, 125, spot('back', 15)], third: [438, 208, spot('third', 15)], ball: [418, 72, spot('ball', 40)], big: [832, 609, spot('big', 8)]
	} },
	'arm-1.jpg': { size: [640, 480], eye: [-650, 120, 180], at: [0, 120, 180], points: {
		sleeveF: [490, 418, () => [0, -L / 2, 0]], sleeveR: [420, 409, () => [0, L / 2, 0]], rear: [146, 366, spot('rear', -30)], rearHigh: [147, 331, (s) => [-12, s.rearRear, s.rearOut + 37.5]], rearLow: [147, 403, (s) => [-12, s.rearRear, s.rearOut - 37.5]],
		oval: [404, 275, spot('oval', -8)], front: [520, 62, spot('front', 0)], back: [459, 53, spot('back', 0)], third: [484, 106, spot('third', 0)], big: [240, 339, spot('big', -8)]
	} }
};
