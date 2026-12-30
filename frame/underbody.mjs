/**
 * NHTSA's two photos of a 2013 Prius v from below (test 8106, P024 and P026), fitted together with the photos of the used arm, subframe,
 * and beam. So all of them share one scale, set by the bushings' published sizes, the axles, and the car's ends. Both photos are 18 mm on a Nikon
 * D5100 (23.6 x 15.6 mm), cropped to 4:3, so the lens is known. Axes: up from the ground, rear from the middle between the axles, right.
 * The sheet with the test's number is US letter, 11 inches long: a second scale, right at the subframe.
 * The car hangs on a hoist: its wheels droop, by `droopF` in degrees. `droopR` counts from the beam lying flat, as in its photos.
 * Not used: the front tires' edges. They'd make everything 7% smaller, against all the rest: the wheel arch's liner hides the upper part.
 */
import { PHOTOS as ARM, SIZES as ARM_SIZES } from './arm.mjs';
import { PHOTOS as SUB, SIZES as SUB_SIZES } from './subframe.mjs';
import { PHOTOS as BEAM, SIZES as BEAM_SIZES } from './beam.mjs';

const LENS = 1385;
const HALF = 1390;
/** From the arm's front bushing: [up, rear, out]. `Low` holes are in its lower sheet, seen from below. */
const low = { m1: [20, 220], m2: [-20, 245], k1: [90, 110], k2: [115, 120] };
/** The knuckle's photos (knuckle.mjs) and the caster say where the ball joint is along the car, and the arm where the subframe's bolt is from there. */
const subRear = (s) => s.ballAt - s.ballRear + s.rearRear;
export const SIZES = {
	...ARM_SIZES, ...Object.fromEntries(Object.entries(low).flatMap(([name, [rear, out]]) => [[`${name}Rear`, rear], [`${name}Out`, out]])),
	...SUB_SIZES, armY: 350, ...Object.fromEntries(Object.entries(BEAM_SIZES)),
	// Where the parts sit in the car. The subframe's zero is the middle between the arms' rear bolts.
	ballAt: [-1402, 12], subUp: [205, 40], pivotUp: [205, 25], beamUp: [300, 40], droopF: [10, 6], droopR: [25, 8],
	bolt: [-60, 25], paperRear: -1200, paperMid: 0, noseUp: [430, 70], tailUp: [480, 70]
};
const rad = Math.PI / 180;
/** A place on the arm, in the car: its rear bushing sits on the subframe's bolt, and it swings down around the line through both bushings. */
const arm = (name, side) => (s) => {
	const [up, rear, out] = [-12, s[`${name}Rear`], s[`${name}Out`]];
	const [c, d] = [Math.cos(s.droopF * rad), Math.sin(s.droopF * rad)];
	const line = (s.rearOut / s.rearRear) * rear;
	const wide = out - line;
	return [s.pivotUp - wide * d + up * c, subRear(s) - s.rearRear + rear, side * (s.armY - s.rearOut + line + wide * c + up * d)];
};
/** Under the subframe: bolts' heads hang `bolt` below its top. */
const sub = (name, side) => (s) => [s.subUp + s.bolt + (name === 'arm' ? 0 : s[`${name}Z`]), subRear(s) + (name === 'arm' ? 0 : s[`${name}X`]), side * (name === 'arm' ? s.armY : s[`${name}Y`])];
const beam = (name, side) => (s) => {
	const [c, d] = [Math.cos(s.droopR * rad), Math.sin(s.droopR * rad)];
	const [x, z] = [s[`${name}X`], s[`${name}Z`]];
	// Its hub is on the axle, and 10 mm of droop along the car don't matter.
	return [s.beamUp - x * d + z * c, HALF - s.hubX * c - s.hubZ * d + x * c + z * d, side * s[`${name}Y`]];
};
const seen = (list) => Object.fromEntries(list.map(([name, x, y, where]) => [name, [x, y, where]]));
export const PHOTOS = {
	...ARM, 'arm-1.jpg': { ...ARM['arm-1.jpg'], points: { ...ARM['arm-1.jpg'].points, ...Object.fromEntries([['m1', 482, 250], ['m2', 488, 168], ['k1', 366, 304], ['k2', 340, 291]].map(([name, x, y]) => [name, [x, y, (s) => [-12, s[`${name}Rear`], s[`${name}Out`]]]])) } },
	...SUB, ...BEAM,
	'v08106P024.jpg': { size: [1600, 1200], lens: LENS, eye: [-1100, -1450, 0], at: [200, -1600, 0], roll: 180, points: seen([
		['armL', 1301, 242, sub('arm', -1)], ['armR', 1307, 942, sub('arm', 1)], ['tubeL', 1406, 267, sub('tube', -1)], ['tubeR', 1408, 915, sub('tube', 1)], ['rackL', 1227, 344, sub('rack', -1)], ['rackR', 1231, 844, sub('rack', 1)],
		['rail2L', 950, 220, sub('rail2', -1)], ['rail2R', 960, 965, sub('rail2', 1)], ['railR', 962, 1000, sub('rail', 1)],
		['m2L', 1001, 32, arm('m2', -1)], ['m1L', 1011, 114, arm('m1', -1)], ['ovalL', 1078, 142, arm('oval', -1)], ['k1L', 1111, 171, arm('k1', -1)], ['k2L', 1137, 162, arm('k2', -1)], ['bigL', 1220, 214, arm('big', -1)],
		['m2R', 1013, 1161, arm('m2', 1)], ['m1R', 1020, 1080, arm('m1', 1)], ['ovalR', 1083, 1052, arm('oval', 1)], ['k1R', 1121, 1021, arm('k1', 1)], ['k2R', 1146, 1028, arm('k2', 1)], ['bigR', 1226, 975, arm('big', 1)],
		['paperL', 1149, 445, (s) => [s.subUp + s.bolt, s.paperRear, s.paperMid - 139.7]], ['paperR', 1151, 726, (s) => [s.subUp + s.bolt, s.paperRear, s.paperMid + 139.7]],
		['nose', 155, 600, (s) => [s.noseUp, -HALF - 922, 0]]
	]) },
	'v08106P026.jpg': { size: [1600, 1200], lens: LENS, eye: [-1100, 1500, 0], at: [200, 1500, 0], roll: 180, points: seen([
		['seatL', 705, 120, beam('seat', -1)], ['seatR', 706, 1091, beam('seat', 1)], ['shockL', 797, 55, beam('shock', -1)], ['shockR', 800, 1145, beam('shock', 1)],
		['tail', 1515, 600, (s) => [s.tailUp, HALF + 907, 0]]
	]) }
};

/** Where a pixel of a photo is, at a known height: [rear, right] in mm. `camera` comes from `fit`. */
export function onHeight([ex, ey, ez, yaw, pitch, roll, focal], [x, y], up) {
	const [w, h] = [1600, 1200];
	const [c, s] = [Math.cos(roll), Math.sin(roll)];
	const [u, v] = [x - w / 2, h / 2 - y];
	const [a, b] = [(c * u + s * v) / (focal * 1000), (-s * u + c * v) / (focal * 1000)];
	const ahead = [Math.cos(yaw) * Math.cos(pitch), Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch)];
	const right = [Math.sin(yaw), -Math.cos(yaw), 0];
	const top = [right[1] * ahead[2], -right[0] * ahead[2], right[0] * ahead[1] - right[1] * ahead[0]];
	const way = [0, 1, 2].map((k) => ahead[k] + a * right[k] + b * top[k]);
	const t = (up - ex * 1000) / way[0];
	return [ey * 1000 + way[1] * t, ez * 1000 + way[2] * t];
}
