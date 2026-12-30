/**
 * Where the throttle sits on the manifold, by four photos of a used one (17120-37050) and the ports' 87.5 mm.
 * Axes of the fit, in mm: along the cylinders from number 1 (to the car's left), to the rear, and up, from the ports' flange on the head.
 *
 *   node blender/photos.mjs intake
 *
 * `centerX`, `centerY`, `centerZ` are the middle of the throttle's flange: left, up, and to the front of the flange on the head. `lean` is how far it
 * leans forward more than the car's upright, and `turn` how its bolts' rectangle is turned: at 90 its long side runs along the car.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const { lean: engine } = JSON.parse(readFileSync(join(import.meta.dirname, '../spark-plug-area/layout.json'), 'utf8')).engine;
const free = (name, x, y, z, within = 90) => ({ [`${name}X`]: [x, within], [`${name}Y`]: [y, within], [`${name}Z`]: [z, within] });
export const SIZES = {
	bolts: [29, 8], ends: [29, 8], endX: [45, 8],
	...free('earA', 380, 50, -80), ...free('earB', 415, 50, -80), ...free('valve', 400, -40, 60), ...free('valveLow', 400, -60, 80), ...free('lug', -20, -90, 60),
	...free('armLug', 200, -120, 170, 120), ...free('armPipe', 220, -150, 200, 120), ...free('stud', 150, -150, 170, 120),
	centerX: [230, 100], centerY: [-80, 100], centerZ: [170, 100], turn: [90, 60], lean: [0, 15], aside: [0, 15]
};
const at = (name) => (z) => [z[`${name}X`], -z[`${name}Z`], z[`${name}Y`]];
/** The throttle's four holes, 71 by 60 mm (assemblies/intake/build.py, THROTTLE_BOLTS). */
const hole = (a, b) => (z) => {
	const rad = Math.PI / 180, turn = z.turn * rad, t = (engine + z.lean) * rad, s = z.aside * rad;
	const n = [Math.sin(s), Math.cos(t) * Math.cos(s), Math.sin(t) * Math.cos(s)];
	const long = Math.hypot(1 - n[0] * n[0], n[0] * n[1], n[0] * n[2]);
	const e = [(1 - n[0] * n[0]) / long, (-n[0] * n[1]) / long, (-n[0] * n[2]) / long];
	const f = [e[1] * n[2] - e[2] * n[1], e[2] * n[0] - e[0] * n[2], e[0] * n[1] - e[1] * n[0]];
	const [u, w] = [a * 35.5, b * 30];
	const p = [z.centerX, z.centerY, z.centerZ].map((c, k) => c + e[k] * (u * Math.cos(turn) - w * Math.sin(turn)) + f[k] * (u * Math.sin(turn) + w * Math.cos(turn)));
	return [p[0], -p[2], p[1]];
};
const zoom = 1100 / 1446;
const seen = (top, points) => Object.fromEntries(Object.entries(points).map(([name, [x, y, where]]) => [name, [x / zoom, top + y / zoom, where ?? at(name)]]));
const ports = (list) => Object.fromEntries(list.map(([x, y], k) => [`port ${k + 1}`, [x, y, () => [87.5 * k, 0, 0]]]));
const bolts = (list) => Object.fromEntries(list.map(([x, y], k) => [`bolt ${k + 1}`, [x, y, (z) => [[-z.endX, 43.75, 131.25, 218.75, 262.5 + z.endX][k], 0, [-z.ends, z.bolts, -z.bolts, z.bolts, -z.ends][k]]]]));
const one = { size: [1446, 1920], lens: 1800 };
export const PHOTOS = {
	'manifold-a-1.jpg': { ...one, points: seen(384, { ...ports([[939, 319], [735, 274], [545, 232], [366, 197]]), ...bolts([[1041, 352], [841, 284], [629, 264], [465, 202], [268, 186]]), earA: [108, 97], earB: [178, 134], valve: [62, 343], valveLow: [100, 385], armLug: [270, 640], armPipe: [268, 757], stud: [512, 772] }) },
	'manifold-a-2.jpg': { ...one, points: seen(384, { ...ports([[895, 550], [710, 443], [540, 347], [385, 258]]), ...bolts([[982, 622], [812, 480], [608, 407], [478, 287], [295, 227]]), earA: [166, 86], earB: [240, 119], valve: [35, 382], valveLow: [55, 452], lug: [781, 816], armLug: [118, 797], armPipe: [115, 866], stud: [357, 908] }) },
	'manifold-a-4.jpg': { ...one, points: seen(153, { ...ports([[105, 200], [305, 435], [510, 665], [725, 915]]), ...bolts([[38, 80], [175, 325], [435, 530], [595, 810], [855, 1020]]), valve: [1048, 858], valveLow: [1010, 716], lug: [285, 152] }) },
	// Only here one sees the flange. Its camera was found from the others' points first.
	'manifold-a-3.jpg': { ...one, eye: [562, 94, -347], at: [200, -60, -80], points: seen(230, { earB: [895, 1100], earA: [763, 1165], valve: [258, 820], valveLow: [200, 713], lug: [485, 185], 'hole 1': [148, 212, hole(1, 1)], 'hole 2': [276, 306, hole(-1, 1)], 'hole 3': [243, 400, hole(-1, -1)], 'hole 4': [103, 302, hole(1, -1)] }) }
};
