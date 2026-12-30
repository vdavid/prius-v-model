/** What blender/stills.mjs draws: the engine closed, cut open, its moving parts in four positions of the crank, the chains, and all apart. Meters, the car's axes. */
const chainSide = { from: [-1.75, 0.62, 1.45], at: [-0.2, 0.59, 1.53], fov: 22, ground: false, height: 900 };
const A = [-0.14, 0.58, 1.52];
const castings = ['cylinder-block', 'crankcase-lower', 'oil-pan', 'cylinder-head', 'camshaft-housing', 'timing-cover', 'head-gasket'];
const caps = [1, 2, 3, 4, 5].flatMap((k) => [`main-bearing-cap-${k}`, `main-bearing-${k}`]);
const camCaps = [1, 2, 3, 4, 5].map((k) => `camshaft-cap-${k}`);
const front = ['timing-cover', 'crank-front-seal'];
const lash = ['intake', 'exhaust'].flatMap((side) => [1, 2, 3, 4].flatMap((k) => ['a', 'b'].map((one) => `lash-adjuster-${side}-${k}${one}`)));
/** The engine leans, so a cut along its cylinders does too: in front of the plane through the bores. */
const lean = (13.72 * Math.PI) / 180;
const [y0, z0] = [0.7936 + 0.018 * Math.sin(lean), 1.4682 + 0.018 * Math.cos(lean)];
const along = [0, Math.sin(lean), Math.cos(lean), y0 * Math.sin(lean) + z0 * Math.cos(lean)];
/** To the right of a place along the engine, in mm from cylinder 1. */
const across = (x) => [-1, 0, 0, 0.2682 - x / 1000];
const chains = [...Array.from({ length: 140 }, (_, k) => `timing-chain-link-${k + 1}`), ...Array.from({ length: 52 }, (_, k) => `oil-pump-chain-link-${k + 1}`), 'chain-slipper', 'chain-guide-front', 'chain-guide-top', 'chain-tensioner', 'oil-pump-chain-guide'];
/** What the spark plug area has besides the engine. */
const notEngine = ['cowl-louver', 'cowl-tray', 'cowl-reinforcement', 'cowl-side-cover-left', 'cowl-side-cover-right', 'cowl-clip-left', 'cowl-clip-right', 'mount-wiper-link', 'engine-cover', ...[1, 2, 3, 4, 5, 6, 7, 8].map((k) => `cowl-tray-bolt-${k}`), ...[1, 2, 3].map((k) => `cowl-reinforcement-bolt-${k}`)];
const inside = { from: [0.15, 0.95, 3.1], at: [-0.14, 0.57, 1.5], fov: 19, ground: false };
const turned = (by) => ({ name: `crank at ${by}`, from: [0.75, 0.95, 3.0], at: [-0.12, 0.6, 1.52], fov: 18, ground: false, hide: [...castings, ...caps, ...camCaps, 'crank-front-seal', 'crank-rear-seal', 'cylinder-head-bolts', 'oil-pump', 'chain-guide-top', ...lash], joints: { 'crankshaft-turn': by } });

export const SHOTS = [
	{ name: 'closed, from the front left', from: [1.0, 1.0, 3.2], at: A, fov: 20, ground: false },
	{ name: 'closed, from the chains\' side', from: [-1.6, 0.9, 2.7], at: A, fov: 21, ground: false },
	{ name: 'cut along the cylinders', ...inside, cut: [{ nodes: [...castings, ...caps, ...camCaps, 'cylinder-head-bolts'], away: [along] }] },
	{ name: 'cut across cylinder 1, with its plug', from: [-2.0, 0.72, 1.62], at: [-0.25, 0.57, 1.51], fov: 24, ground: false, height: 900, with: ['spark-plug-area'], hide: [...notEngine, ...chains, 'crank-pulley', 'timing-cover', 'crank-front-seal', 'oil-pump-gear', 'oil-pump', 'crank-sprocket', 'crank-sensor-plate', 'oil-pump-drive-gear', 'camshaft-cap-1', 'camshaft-exhaust-sprocket', 'camshaft-timing-gear', 'cylinder-head-bolts', 'oil-filler-cap'], cut: [{ nodes: [...castings, ...caps, 'head-cover', 'piston-1', 'crankshaft', 'spark-plug-1', 'ignition-coil-1'], away: [across(0)] }] },
	{ name: 'chains', ...chainSide, hide: [...front, 'crank-pulley'] },
	turned(0), turned(90), turned(180), turned(270),
	{ name: 'valves of cylinder 1, seen along the crank', from: [-1.4, 0.8, 1.85], at: [-0.24, 0.71, 1.51], fov: 13, ground: false, height: 900, hide: [...castings, ...caps, ...camCaps, 'camshaft-exhaust-sprocket', 'camshaft-timing-gear', 'cylinder-head-bolts', ...chains], joints: { 'crankshaft-turn': 450 } },
	{ name: 'with the transaxle, cut open', from: [0.05, 1.05, 3.5], at: [0.05, 0.56, 1.5], fov: 20, ground: false, with: ['transaxle'], hide: ['transaxle-case-bolts', 'transaxle-cover-bolts', 'generator-stator-bolts', 'motor-stator-bolts'], cut: [{ nodes: [...castings, ...caps, ...camCaps, 'cylinder-head-bolts'], away: [along] }, { nodes: ['transaxle-housing', 'transaxle-case', 'transaxle-rear-cover', 'generator-stator', 'motor-stator', 'generator-rotor', 'motor-rotor'], away: [[0, 0, 1, 1.569]] }] },
	{ name: 'all apart', from: [2.1, 1.35, 5.3], at: [-0.12, 0.7, 1.5], fov: 28, apart: 1, ground: false, width: 1100, height: 1100 }
];
