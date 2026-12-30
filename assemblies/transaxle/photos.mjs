/**
 * Where things are on the outside of the case, by seven photos of two used P410 transaxles (30900-47060) and the places of the engine's bolts
 * in a plate that somebody made and bolted on (docs/measurements/transaxle.md, "The face that meets the engine"), which set the scale.
 * Axes of the fit, in mm: to the car's front, to its left from the engine's face, and up, all from the input shaft.
 *
 *   node blender/photos.mjs transaxle
 *
 * `turn`: how far the plate's drawing is turned against the car, around the input shaft.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const read = (path) => JSON.parse(readFileSync(join(import.meta.dirname, path), 'utf8'));
const L = read('layout.json');
const PLACE = read('../spark-plug-area/layout.json');
const { engine: e } = PLACE;
const [c, s] = [Math.cos((e.lean * Math.PI) / 180), Math.sin((e.lean * Math.PI) / 180)];
export const FACE = [e.x + 328.7, c * -385 + s * 10 + e.y + (PLACE.lift ?? 0), s * 385 + c * 10 + e.z - PLACE.axle - (PLACE.back ?? 0)];
export const TO_FILE = ([front, left, up]) => [(FACE[0] / 1000) + left, (FACE[1] / 1000) + up, (FACE[2] / 1000) + front];

const PLATE = { a: [59, 150], b: [91, 153], c: [-97, 151], d: [-120, 156], e: [80, -136], f: [9, -158], g: [-71, -141], h: [-119, -97], i: [-143, 54], j: [146, 68], k: [152, -39], l: [140, -55], m: [105, -118] };
const free = (name, front, left, up, within = 60) => ({ [`${name}F`]: [front, within], [`${name}L`]: [left, within], [`${name}U`]: [up, within] });
// On a flat face that many share: only across and up.
const side = (name, left, up, within = 60) => ({ [`${name}L`]: [left, within], [`${name}U`]: [up, within] });
export const SIZES = {
	cover: [150, 40], mount: [170, 40], turn: [-6, 12], across: [205, 25], finalRight: [26, 20], tip: [15, 25],
	...side('mountA', 17, 30), ...side('mountB', 60, 30), ...side('mountC', 17, -40), ...free('lug', 150, 130, 110),
	...free('motor', 200, 250, -80), ...free('bolt1', 185, 215, -45), ...free('bolt2', 185, 300, -70), ...free('bolt3', 185, 220, -125),
	...side('o1', 200, 100), ...side('o2', 270, 105), ...side('o3', 335, 95), ...side('o4', 200, 35), ...side('o5', 240, 20), ...side('o6', 262, -20), ...side('o7', 325, -20),
	...side('corner', 345, 105), ...free('box', -230, 290, 40), ...free('boxTop', -230, 290, 80), ...free('boxLow', -230, 290, 5), ...free('boxCase', -150, 300, 80),
	...free('c1', 110, 350, 90), ...free('c2', 40, 350, 140), ...free('c3', -60, 350, 130), ...free('c4', -120, 350, 110), ...free('c5', -170, 350, 115), ...free('c6', -205, 350, 80), ...free('c7', 140, 350, 0), ...free('c8', 30, 360, 0), ...free('c9', 50, 360, -60),
	...free('pipeHigh', 200, 110, -40), ...free('pipe', 200, 80, -110), finalLeft: [191, 20], part: [169, 4],
	// Only the Prius Plus has these: its motor's room has a cover with two pipes.
	...side('out', 290, 60), ...side('from', 320, 10)
};
const PLANE = { o1: 'cover', o2: 'cover', o3: 'cover', o4: 'cover', o5: 'cover', o6: 'cover', o7: 'cover', corner: 'cover', mountA: 'mount', mountB: 'mount', mountC: 'mount' };
const at = (name) => (z) => [z[PLANE[name]] ?? z[`${name}F`], z[`${name}L`], z[`${name}U`]];
const plate = (name) => ({ turn }) => {
	const [x, y] = PLATE[name];
	const t = (turn * Math.PI) / 180;
	return [x * Math.cos(t) - y * Math.sin(t), 0, x * Math.sin(t) + y * Math.cos(t)];
};
const below = (L.below * Math.PI) / 180;
const final = (left) => (z) => [-z.across * Math.cos(below), z[left], -z.across * Math.sin(below)];
/** Points read under a grid: the piece's left and top, and how much it was enlarged. */
const seen = (left, top, zoom, points) => Object.fromEntries(Object.entries(points).map(([name, [x, y, where]]) => [name, [left + x / zoom, top + y / zoom, where ?? at(name)]]));
const size = [1920, 1280];
const plus = (name) => `private/photos/by-number/30900-47073/${name}.jpg`;
const by = (name) => `private/photos/by-number/30900-47060/${name}.jpg`;
const holes = (points) => Object.fromEntries(Object.entries(points).map(([name, [x, y]]) => [`hole ${name}`, [x, y, plate(name)]]));
export const PHOTOS = {
	'c-4.jpg': { size, file: by('c-4'), points: seen(420, 250, 1.1, {
		mountA: [115, 591], mountB: [218, 596], mountC: [117, 755], lug: [374, 354], motor: [707, 866], bolt1: [627, 768], bolt2: [815, 835], bolt3: [650, 948],
		o1: [608, 380], o2: [760, 366], o3: [903, 400], o4: [602, 543], o5: [686, 582], o6: [738, 661], o7: [869, 665], corner: [925, 383], pipeHigh: [369, 758], pipe: [313, 907], part: [517, 340, (z) => [z.cover, z.part, z.o1U + 25]]
	}) },
	'b-3.jpg': { size, file: by('b-3'), points: seen(550, 150, 0.88, {
		mountA: [95, 553], mountB: [172, 568], mountC: [99, 678], lug: [332, 373], motor: [529, 857], bolt1: [477, 762], bolt2: [637, 845], bolt3: [497, 910],
		o1: [504, 424], o2: [639, 421], o3: [775, 464], o4: [499, 557], o5: [573, 600], o6: [620, 675], o7: [740, 694], corner: [805, 445]
	}) },
	'c-1.jpg': { size, file: by('c-1'), points: seen(380, 250, 1, {
		tip: [665, 576, (z) => [0, z.tip, 0]], final: [245, 737, final('finalRight')], pipe: [1050, 780],
		...holes({ d: [344, 238], c: [399, 248], i: [313, 487], h: [400, 822], g: [528, 915], f: [709, 939], e: [873, 880], m: [934, 838], l: [1008, 693], k: [1038, 657], j: [1018, 409], b: [875, 205], a: [796, 215] })
	}) },
	'b-4.jpg': { size, file: by('b-4'), points: seen(480, 100, 0.88, {
		tip: [640, 585, (z) => [0, z.tip, 0]], final: [290, 711, final('finalRight')], pipe: [978, 775],
		...holes({ d: [377, 293], c: [423, 303], i: [347, 501], h: [415, 785], g: [519, 867], f: [672, 893], e: [812, 848], m: [865, 812], l: [932, 692], k: [958, 659], j: [943, 443], b: [822, 266], a: [750, 278] })
	}) },
	'c-3.jpg': { size, file: by('c-3'), points: seen(330, 100, 0.9167, {
		pump: [490, 745, () => [0, 385, 0]], finalLeft: [830, 735, final('finalLeft')], corner: [200, 462], box: [1065, 570], boxTop: [1060, 508], boxLow: [1060, 632], boxCase: [930, 505],
		c1: [285, 509], c2: [441, 420], c3: [626, 434], c4: [733, 472], c5: [837, 461], c6: [905, 534], c7: [222, 659], c8: [423, 664], c9: [387, 775], face: [112, 745, (z) => [z.motorF, z.motorL, z.motorU]]
	}) },
	'b-2.jpg': { size, file: by('b-2'), points: seen(550, 250, 0.846, {
		corner: [93, 260], box: [1003, 315], boxTop: [1000, 252], boxLow: [1000, 376], boxCase: [862, 268],
		c1: [187, 298], c2: [343, 206], c3: [535, 213], c4: [651, 246], c5: [763, 231], c6: [834, 308], c7: [133, 437], c8: [330, 463], c9: [303, 569], face: [30, 490, (z) => [z.motorF, z.motorL, z.motorU]]
	}) },
	'plus-b-2.jpg': { size: [2048, 1365], file: plus('b-2'), points: seen(700, 150, 1, {
		...holes({ a: [290, 253], b: [327, 258], j: [367, 467], k: [337, 693], l: [320, 712] }), tip: [215, 530, (z) => [0, z.tip, 0]], lug: [527, 413], motor: [800, 812],
		o1: [735, 446], o2: [820, 432], o3: [893, 455], out: [790, 480, (z) => [z.cover + 12, z.outL, z.outU]], outEnd: [818, 491, (z) => [z.cover + 42, z.outL, z.outU]], from: [822, 577, (z) => [z.cover + 12, z.fromL, z.fromU]]
	}) },
	'plus-c-1.jpg': { size: [2048, 1365], file: plus('c-1'), points: seen(560, 150, 1, {
		lug: [293, 393], motor: [448, 958], bolt1: [403, 850], bolt2: [565, 960], outEnd: [533, 630, (z) => [z.cover + 42, z.outL, z.outU]], pipeHigh: [205, 755]
	}) }
};
