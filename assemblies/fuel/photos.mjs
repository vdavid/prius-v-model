/**
 * How tall the tank is: three photos of used Prius Plus tanks (77100-47131, the same molding, S7111-47150), one from above, one from the top's side, one from below.
 * Axes of the fit: to the car's left, to the front, up; 0 in height is where the four foam pads sit, on top. Across and along the car, the first guesses are
 * NHTSA's views from below (frame/below.mjs), which set the scale. `down` is the flat bottom, `filler` the middle of the filler's stub.
 *
 *   node blender/photos.mjs fuel
 */
const L = (px) => 530 - (px - 75) * 0.709;
const F = (px) => -430 - (px - 65) * 0.708;
const top = { padA: [300, 520], padB: [615, 340], padC: [1122, 310], padD: [1370, 615], holeA: [615, 690], vent: [840, 640] };
export const SIZES = {
	...Object.fromEntries(Object.entries(top).flatMap(([name, [x, y]]) => [[`${name}X`, [L(x), 20]], [`${name}Z`, [F(y), 20]]])),
	holeAUp: [-10, 25], ventUp: [-15, 25], ringX: [L(875), 20], ringZ: [F(385), 20], ringUp: [10, 30],
	fillerX: [L(345), 20], fillerZ: [F(775), 25], filler: -80, down: [-190, 80], c1Up: [-150, 40], c2Up: [-150, 40], c3Up: [-150, 40], c4Up: [-150, 40],
	c1X: [-37, 15], c1Z: [-490, 15], c2X: [-243, 15], c2Z: [-562, 15], c3X: [-179, 15], c3Z: [-855, 15], c4X: [-36, 15], c4Z: [-890, 15], bossX: [66, 15], bossZ: [-689, 15]
};
const at = (name, up) => (s) => [s[`${name}X`], s[`${name}Z`], up ? s[up] : 0];
const half = ([x, y]) => [x / 2, y / 2];
const ZOOM = 3.76;
const low = 2.56;
export const PHOTOS = {
	'tank-1-1.jpg': { size: [800, 533], roll: 0, points: {
		...Object.fromEntries(Object.entries(top).map(([name, px]) => [name, [...half(px), at(name, name === 'holeA' ? 'holeAUp' : name === 'vent' ? 'ventUp' : undefined)]])),
		ring: [...half([871, 385]), at('ring', 'ringUp')], filler: [...half([355, 770]), at('filler', 'filler')]
	} },
	'tank-3-1.jpg': { size: [3008, 2000], points: Object.fromEntries(Object.entries({
		padA: [200, 199], padB: [318, 145], padC: [497, 117], padD: [615, 194], holeA: [322, 255, 'holeAUp'], vent: [408, 229, 'ventUp'], ring: [410, 155, 'ringUp'], filler: [225, 315, 'filler']
	}).map(([name, [x, y, up]]) => [name, [x * ZOOM, y * ZOOM, at(name, up)]])) },
	'tank-4-2.jpg': { size: [2048, 1365], points: Object.fromEntries(Object.entries({
		c1: [376, 145, 'c1Up'], c2: [247, 180, 'c2Up'], c3: [337, 314, 'c3Up'], c4: [484, 291, 'c4Up'], boss: [500, 187, 'down'], filler: [748, 358, 'filler']
	}).map(([name, [x, y, up]]) => [name, [x * low, y * low, at(name, up)]])) }
};
export const TO_FILE = ([x, z, y]) => [x, y, z];
