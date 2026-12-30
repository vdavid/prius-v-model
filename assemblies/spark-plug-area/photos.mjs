import L from './layout.json' with { type: 'json' };
export const ORIGIN = [0, 0, 0];
/** From the bay's axes (docs/measurements/engine-bay.md: x left, y up, z to the front from the front axle) to the build's. */
const bay = (x, y, z) => [L.axle + L.back - z, -x, y + L.lift];
const a = (L.engine.lean * Math.PI) / 180;
/** From the engine's: along the cylinders to the car's left, up along the plugs, to the front, from cylinder 1 on the head cover's rim. */
const eng = (x, y, z) => bay(L.engine.x + x, L.engine.y + y * Math.cos(a) + z * Math.sin(a), L.engine.z - y * Math.sin(a) + z * Math.cos(a));
const at = (px, k, f) => Object.fromEntries(Object.entries(px).map(([n, [x, y, w]]) => [n, [x * k, y * k, f(w)]]));
const B = (o, n) => bay(o[n + 'X'], o[n + 'Y'], o[n + 'Z']);
const M = (o, n) => bay(-o[n + 'X'], o[n + 'Y'], o[n + 'Z']);
const E = (o, n) => eng(o[n + 'X'], o[n + 'Y'] ?? 8, o[n + 'Z']);
const inv = { r1: [193, 799, 361], r2: [283, 799, 365], r3: [381, 799, 365], r4: [492, 800, 364], m2: [276, 788, 399], m3: [375, 788, 399], m4: [493, 791, 395], s1: [206, 775, 436], s2: [238, 757, 495], f1: [262, 766, 532], f2: [414, 767, 532], cap: [345, 882, 174], tab: [351, 761, 216], plateRR: [-40, 863, 232], plateRL: [75, 863, 232], badge: [-86, 848, 253] };
const known = (px) => Object.fromEntries(Object.entries(px).map(([n, [x, y]]) => [n, [x, y, () => bay(...inv[n])]]));
const pts = (px, f) => Object.fromEntries(Object.entries(px).map(([n, [x, y]]) => [n, [x, y, (o) => f(o, n)]]));
const tray = (px, k, x0, y0) => pts(Object.fromEntries(Object.entries(px).map(([n, [x, y]]) => [n, [x0 + x * k, y0 + y * k]])), B);
const c = (n) => 1000 + (n * 2200) / 1800;
const d = (n) => 1800 + (n * 2200) / 1800;
const plus = (p, q, k) => p.map((v, i) => v + q[i] * k);
const cross = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
const unit = (p) => p.map((v) => v / Math.hypot(...p));
/** The wiper link's own axes: `u` from the right spindle to the left one, `v` up along the glass, `n` out of it, from the right hole in the cowl. */
export function link(o) {
	const right = [o.holeRX, o.holeRY, o.holeRZ];
	const u = unit([o.holeLX, o.holeLY, o.holeLZ].map((v, i) => v - right[i]));
	const t = (o.tilt * Math.PI) / 180;
	const n = unit(cross(u, cross([0, Math.cos(t), Math.sin(t)], u)));
	return { right, u, v: cross(n, u), n, span: Math.hypot(o.holeLX - o.holeRX, o.holeLY - o.holeRY, o.holeLZ - o.holeRZ) };
}
const K = (o, x, y, w) => { const { right, u, v, n } = link(o); return bay(...plus(plus(plus(right, u, x), v, y), n, w)); };
const D = (o) => link(o).span;
const linked = (px, front) => Object.fromEntries(Object.entries({
	tipR: (o) => K(o, 0, 0, o.tipW), tipL: (o) => K(o, D(o), 0, o.tipW), baseR: (o) => K(o, 0, 0, o.pinW), baseL: (o) => K(o, D(o), 0, o.pinW),
	tieR: (o) => K(o, o.tieRU, o.tieRV, o.pinW + (front ? 20 : 0)), tieL: (o) => K(o, D(o) + o.tieLU, o.tieLV, o.pinW + (front ? 20 : 0)), rod: (o) => K(o, D(o) + o.rodU, o.rodV, o.pinW - 12),
	crank: (o) => K(o, o.crankU, o.crankV, o.pinW - 5), shaft: (o) => K(o, o.shaftU, o.shaftV, o.pinW - 60), rubber: (o) => K(o, o.rubberU, o.rubberV, o.rubberW),
	gR: (o) => K(o, o.gRU, o.gRV, o.gW), gL: (o) => K(o, o.gLU, o.gLV, o.gW), ear: (o) => K(o, o.earU, o.earV, o.earW)
}).filter(([n]) => px[n]).map(([n, f]) => [n, [...px[n], f]]));
export const SIZES = {
	sealX: 660, sealY: 960, sealZ: 60, bracketX: 700, bracketY: 890, bracketZ: 90, lipX: 300, lipY: 900, lipZ: 140, ridgeX: 660, ridgeY: 1000, ridgeZ: 10,
	holeLX: 610, holeLY: 985, holeLZ: -40, holeRX: 200, holeRY: 985, holeRZ: 20, tilt: [28, 5], headUp: [30, 10], glassX: 690, glassY: 1020, glassZ: -80,
	...Object.fromEntries([[1, -560, 880, 90], [2, -440, 880, 110], [3, -250, 880, 130], [4, -70, 880, 140], [5, 100, 880, 140], [6, 260, 880, 140], [7, 560, 880, 90]].flatMap(([n, x, y, z]) => [[`h${n}X`, x], [`h${n}Y`, y], [`h${n}Z`, z]])),
	tipW: [35, 10], pinW: -70, tieRU: -40, tieRV: 65, tieLU: -50, tieLV: 55, rodU: -65, rodV: 45, crankU: 135, crankV: 40, shaftU: 180, shaftV: 45, rubberU: 158, rubberV: 145, rubberW: -70, gRU: -40, gRV: -30, gLU: 435, gLV: -15, gW: -50, earU: 275, earV: 0, earW: -60,
	...Object.fromEntries([['plate', 200, 850, 60], ['rearL', 640, 950, -120], ['rearR', -640, 950, -120], ['inL', 180, 950, -70], ['inR', -130, 950, -70], ['frontL', 690, 880, 60], ['frontR', -690, 880, 60], ['sideL', 700, 900, 20], ['sideR', -700, 900, 20]].flatMap(([n, x, y, z]) => [[`${n}X`, x], [`${n}Y`, y], [`${n}Z`, z]])),
	wellY: 40, capX: 13, capY: 70, capZ: 68, sealboltX: 45, sealboltY: 30, sealboltZ: 2,
	...Object.fromEntries(Object.entries({ T1: [-85, -118], T2: [0, -106], T3: [67, -100], T4: [190, -95], T5: [326, -90], L: [-125, 0], B1: [-112, 134], B2: [-35, 150], B3: [60, 134], B4: [196, 139], B5: [310, 140], R3: [335, 128], R2: [339, 64] }).flatMap(([n, [x, z]]) => [[n + 'X', x], [n + 'Z', z]])),
	pinX: 236, pinZ: 21, pinY: 35, inY: -60, inZ: 95, exY: -75, exZ: -110, hoseX: 239, hoseY: 40, hoseZ: 100
};
const wells = (px) => Object.fromEntries(Object.entries(px).map(([n, [x, y]]) => [`well${n}`, [x, y, (o) => eng(87.5 * (n - 1), o.wellY, 0)]]));
const ports = (px, s, off = 0) => Object.fromEntries(Object.entries(px).map(([n, [x, y]]) => [`${s}${n}`, [x, y, (o) => eng(87.5 * (n - 1) + off, o[s + 'Y'], o[s + 'Z'])]]));
const TRAY = ['cowl-tray', 'cowl-reinforcement', ...[1, 2, 3, 4, 5, 6, 7, 8].map((n) => `cowl-tray-bolt-${n}`), ...[1, 2, 3].map((n) => `cowl-reinforcement-bolt-${n}`)];
const COWL = ['cowl-louver', 'cowl-side-cover-left', 'cowl-side-cover-right', 'cowl-clip-left', 'cowl-clip-right'];
const ARMS = ['left', 'right'].flatMap((side) => [`wiper-arm-${side}`, `wiper-arm-cap-${side}`]);
const LINK = ['mount-wiper-link'], ENGINE = ['mount-engine', 'engine-cover'];
const TOP = [...[1, 2, 3, 4].flatMap((n) => [`ignition-coil-${n}`, `ignition-coil-bolt-${n}`, `spark-plug-${n}`])];
const only = (...gone) => ({ hide: gone.flat(), ground: false });
export const PHOTOS = {
	'bay-own.jpg': {
		shot: { ground: false }, size: [4080, 3072], eye: bay(330, 1500, 1000), at: bay(330, 850, 230),
		points: {
			...known({ r1: [c(160), d(683)], r2: [c(587), d(700)], r3: [c(1050), d(705)], r4: [c(1583), d(712)], m2: [c(543), d(880)], m3: [c(1023), d(890)], m4: [c(1607), d(885)], cap: [2086, 1560], tab: [c(905), d(235)], plateRR: [61, 1784], plateRL: [618, 1793] }),
			...pts({ seal: [3306, 722], bracket: [3468, 1136], lip: [1921, 1309], ridge: [3315, 493], h5: [773, 1219], h6: [1521, 1227] }, B),
			headL: [3259, 434, (o) => K(o, D(o), 0, o.headUp)], headR: [1470, 530, (o) => K(o, 0, 0, o.headUp)]
		}
	},
	'bay-us.jpg': {
		shot: { ground: false }, size: [1600, 1066], eye: bay(0, 1700, 1600), at: bay(0, 830, 250),
		points: {
			...known({ r1: [1026.5, 508.5], r2: [1130, 509], r3: [1238, 508.5], r4: [1356.5, 506], m2: [1130, 541], m3: [1241, 539], m4: [1368, 536.5], s1: [1056, 582], s2: [1110, 648], f1: [1153, 664], f2: [1339, 660], cap: [1157, 326], badge: [698, 394.5], plateRR: [752, 364.5] }),
			...pts({ seal: [1372, 175], bracket: [1408, 253], lip: [1112, 275], ridge: [1353, 120], h2: [323, 248], h3: [517, 257], h4: [699, 256], h5: [868, 259], h6: [1033, 263] }, B), headL: [1327, 110, (o) => K(o, D(o), 0, o.headUp)],
			...Object.fromEntries(Object.entries(pts({ seal: [165, 160], bracket: [119, 248] }, M)).map(([n, v]) => [n + 'R', v]))
		}
	},
	'louver-a-1.jpg': {
		shot: only(LINK, ENGINE, TRAY, COWL.slice(1)), size: [2048, 1365], eye: bay(0, 1900, 900), at: bay(0, 940, 40), lens: 2300,
		points: { ...pts({ holeR: [1310, 867], holeL: [1800, 793], seal: [1818, 915], bracket: [1850, 990], glass: [1812, 682], h1: [330, 1016], h2: [473, 1048], h4: [940, 1101], h5: [1152, 1096], h6: [1347, 1085], h7: [1747, 985] }, B), ...Object.fromEntries(Object.entries(pts({ seal: [255, 962], bracket: [222, 1035], glass: [237, 722] }, M)).map(([n, v]) => [n + 'R', v])) }
	},
	'louver-a-2.jpg': {
		shot: only(LINK, ENGINE, TRAY, COWL.slice(1)), size: [2048, 1365], eye: bay(0, 0, -600), at: bay(0, 940, 20), lens: 2300,
		points: { ...pts({ holeR: [822, 823], holeL: [283, 783], bracket: [218, 1000], glass: [270, 665], h1: [1850, 913], h2: [1690, 950], h3: [1440, 1012], h4: [1215, 1033], h5: [1000, 1043], h6: [803, 1047], h7: [330, 988] }, B), ...Object.fromEntries(Object.entries(pts({ bracket: [1953, 920], glass: [1875, 608] }, M)).map(([n, v]) => [n + 'R', v])) }
	},
	'motor-a-1.jpg': {
		shot: only(COWL, ENGINE, TRAY, ARMS), size: [2048, 1365], eye: bay(400, 1750, 450), at: bay(400, 960, -10), lens: 2300,
		points: linked({ tipR: [390, 940], tipL: [1757, 885], tieR: [340, 690], tieL: [1543, 690], crank: [838, 782], rubber: [905, 520], gR: [258, 960], gL: [1808, 942], ear: [1302, 800] }, true)
	},
	'motor-a-2.jpg': {
		shot: only(COWL, ENGINE, TRAY, ARMS), size: [2048, 1365], eye: bay(400, 0, -500), at: bay(400, 940, -20), roll: 180, lens: 2300,
		points: linked({ baseR: [603, 755], baseL: [1557, 857], tieR: [505, 888], tieL: [1435, 965], rod: [1400, 945], shaft: [1012, 905], rubber: [920, 1105], gR: [440, 663], gL: [1667, 790], ear: [1308, 865] })
	},
	'tray-c-1.jpg': {
		shot: only(COWL, LINK, ENGINE, TRAY.slice(1)), size: [1920, 1280], eye: bay(0, 1700, -900), at: bay(0, 900, 0), lens: 1900,
		points: tray({ h7: [193, 170], h5: [868, 48], h4: [1105, 48], h3: [1355, 70], h2: [1625, 140], h1: [1793, 195], plate: [638, 272], rearL: [148, 519], rearR: [1835, 546], inL: [675, 505], inR: [1092, 512], frontL: [110, 188], frontR: [1878, 206], sideL: [93, 255], sideR: [1930, 306] }, 0.93, 30, 280)
	},
	'tray-c-2.jpg': {
		shot: only(COWL, LINK, ENGINE, TRAY.slice(1)), size: [1920, 1280], eye: bay(0, -300, 700), at: bay(0, 900, 0), lens: 1900,
		points: tray({ h7: [228, 457], h5: [888, 550], h4: [1105, 546], h2: [1590, 457], h1: [1742, 408], plate: [638, 350], rearL: [175, 115], rearR: [1785, 82], inL: [680, 112], inR: [1100, 103], frontL: [147, 440], frontR: [1825, 398], sideL: [115, 375], sideR: [1868, 306] }, 0.96, 0, 384)
	},
	'vcover-a-1.jpg': {
		shot: only(COWL, LINK, TRAY, 'engine-cover', 'cylinder-head', TOP), size: [800, 600], eye: eng(130, 900, 20), at: eng(130, 0, 20), roll: 90,
		points: { ...wells({ 1: [219, 250], 2: [346, 250], 3: [474, 254], 4: [597, 258] }), ...pts({ cap: [224, 353], sealbolt: [284, 248], T1: [97, 80], T2: [217, 97], T3: [316, 106], T4: [493, 112], T5: [689, 119], L: [38, 250], B1: [57, 443], B2: [168, 466], B3: [305, 444], B4: [502, 450], B5: [667, 452], R3: [702, 434], R2: [708, 343], pin: [555, 280] }, E) }
	},
	'head-a-1.jpg': {
		shot: only(COWL, LINK, TRAY, 'engine-cover', TOP), size: [1024, 768], eye: eng(140, 500, 600), at: eng(140, 0, 20), lens: 740,
		points: { ...wells({ 2: [412, 233], 3: [559, 222], 4: [702, 218] }), ...pts({ cap: [253, 280], sealbolt: [355, 243], L: [69, 313], B1: [6, 440], B2: [128, 461], B3: [326, 429], B4: [612, 414], B5: [848, 416], R3: [917, 383], hose: [680, 322] }, E), ...ports({ 1: [281, 566], 2: [425, 562], 3: [570, 558], 4: [716, 553] }, 'in') }
	},
	'head-a-2.jpg': {
		shot: only(COWL, LINK, TRAY, 'engine-cover', TOP), size: [1024, 768], eye: eng(140, 200, 750), at: eng(140, 0, 20), lens: 740,
		points: { ...pts({ cap: [275, 158], B1: [10, 262], B2: [175, 262], B3: [365, 247], B4: [595, 232], R3: [860, 215], hose: [651, 163] }, E), ...ports({ 1: [257, 445], 2: [405, 443], 3: [552, 441], 4: [700, 437] }, 'in') }
	},
	'head-a-4.jpg': {
		shot: only(COWL, LINK, TRAY, 'engine-cover', TOP), size: [1024, 768], eye: eng(140, 300, -750), at: eng(140, 0, 20), lens: 740,
		points: { ...wells({ 4: [260, 221], 3: [410, 217], 2: [557, 213], 1: [706, 208] }), ...pts({ cap: [668, 142], T5: [58, 316], T4: [348, 310], T3: [620, 296], T2: [766, 298], T1: [951, 300] }, E), ...ports({ 4: [283, 527], 3: [419, 520], 2: [565, 513], 1: [706, 516] }, 'ex') }
	}
};
