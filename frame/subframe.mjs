/** The front subframe (51201-12442), fitted to photos of used ones. X to the rear, Y to the car's right, Z up, from the middle between the lower arms' rear bolts, whose distance sets the scale: it follows from the arm (arm.mjs) and the ball joint, or from the whole car in underbody.mjs. */
export const ARM_BOLT = 342;
const names = { post: [-420, 460, 130], tube: [70, 330, 60], arm: [0, ARM_BOLT, 0], rack: [-130, 240, 0], rail: [-560, 420, -20], rail2: [-550, 350, -20], small: [-170, 180, 5] };
/** Alone, on the car's left (Y negative): the four holes of the engine's rear mount, and the front tab's hole. */
const alone = { mountF1: [-260, -20, 0], mountF2: [-260, -105, 0], mountR1: [-60, -20, 20], mountR2: [-60, -105, 20], tab: [-430, -95, -40] };
export const SIZES = Object.fromEntries([...Object.entries(names), ...Object.entries(alone)].flatMap(([name, at]) => ['X', 'Y', 'Z'].map((axis, i) => [name + axis, at[i]])).filter(([name]) => !name.startsWith('arm')));
const at = (name, side) => (s) => (name === 'arm' ? [0, side * (s.armY ?? ARM_BOLT), 0] : [s[`${name}X`], side * s[`${name}Y`], s[`${name}Z`]]);
/** `right` and `left` are the car's. */
const seen = (pairs, ones) => ({
	...Object.fromEntries(Object.entries(pairs).flatMap(([name, { right, left }]) => [right && [`${name}R`, [...right, at(name, 1)]], left && [`${name}L`, [...left, at(name, -1)]]].filter(Boolean))),
	...Object.fromEntries(Object.entries(ones).map(([name, place]) => [name, [...place, at(name, 1)]]))
});
export const PHOTOS = {
	'subframe-1.jpg': { size: [1920, 1280], eye: [-1400, 50, 1100], at: [-250, 0, 0], points: seen({
		post: { right: [116, 618], left: [1836, 543] }, tube: { right: [486, 326], left: [1418, 296] }, arm: { right: [421, 429], left: [1498, 391] }, rack: { right: [575, 541], left: [1362, 511] }, rail: { right: [297, 986], left: [1688, 949] }, rail2: { right: [357, 984], left: [1626, 930] }, small: { right: [727, 623], left: [1226, 598] }
	}, { mountF1: [1050, 648], mountF2: [1171, 645], mountR1: [1036, 476], mountR2: [1180, 458], tab: [1158, 846] }) },
	'subframe-3.jpg': { size: [2048, 1365], eye: [-1900, 0, 900], at: [-250, 0, 0], points: seen({
		post: { right: [228, 523], left: [1820, 503] }, tube: { right: [589, 386], left: [1474, 377] }, arm: { right: [518, 457], left: [1541, 446] }, rack: { right: [653, 555], left: [1403, 547] }, rail: { right: [343, 925], left: [1723, 940] }, rail2: { right: [404, 926], left: [1661, 922] }, small: { right: [787, 624], left: [1265, 613] }
	}, { mountF1: [1090, 642], mountF2: [1206, 642], mountR1: [1087, 506], mountR2: [1225, 493], tab: [1192, 834] }) },
	'subframe-4.jpg': { size: [800, 533], eye: [-1700, 0, 1000], at: [-250, 0, 0], points: seen({
		post: { right: [38, 299], left: [768, 307] }, tube: { right: [212, 220], left: [589, 231] }, arm: { right: [179, 254], left: [624, 262] }, rack: { right: [239, 301], left: [566, 308] }, rail: { right: [94, 480], left: [712, 494] }, rail2: { right: [121, 481], left: [686, 490] }, small: { right: [299, 337], left: [508, 341] }
	}, { mountF1: [436, 352], mountF2: [487, 353], mountR1: [430, 283], mountR2: [491, 281], tab: [480, 442] }) },
	'subframe-2.jpg': { size: [800, 533], eye: [100, 0, 1300], at: [-250, 0, 0], points: seen({
		post: { left: [13, 142], right: [772, 133] }, tube: { left: [123, 443], right: [661, 443] }, arm: { left: [102, 357], right: [681, 353] }, rack: { left: [198, 299], right: [590, 299] }, small: { left: [273, 257], right: [510, 256] }
	}, { mountF2: [303, 222], mountF1: [358, 222], mountR2: [282, 319], mountR1: [357, 314], tab: [323, 179] }) }
};
