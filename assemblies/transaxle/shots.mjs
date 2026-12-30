/** What blender/stills.mjs draws: the transaxle closed, cut open, the gears from the front, and taken apart. Places are the car's, in meters. */
const A = [0.24, 0.385, 1.500];
const numbered = (name, many) => Array.from({ length: many }, (_, k) => `${name}-${k + 1}`);
const covers = ['lower', 'generator', 'motor'].map((one) => `transaxle-coolant-cover-${one}`);
const housing = ['transaxle-housing', 'transaxle-case', 'transaxle-rear-cover', 'transaxle-generator-cover', ...covers];
const bolts = ['transaxle-case-bolts', 'transaxle-cover-bolts', 'transaxle-generator-cover-bolts', ...numbered(`${covers[0]}-bolt`, 6), ...numbered(`${covers[1]}-bolt`, 6), ...numbered(`${covers[2]}-bolt`, 10)];
const motors = ['generator-stator', 'motor-stator', 'generator-rotor', 'motor-rotor'];
const engine = ['input-damper', 'input-damper-bolts'];
const bearings = ['generator-right', 'generator-left', 'ring-right', 'ring-left', 'motor-right', 'motor-left', 'counter-right', 'counter-left', 'differential-right', 'differential-left'].map((one) => `bearing-${one}`);
const seals = ['input-shaft-seal', 'differential-seal-left', 'differential-seal-right'];
const pump = ['oil-pump-shaft', 'oil-pump-rotor-outer', 'oil-pump-cover'];
/** What `transaxle_small.py` has on and in the case, which would float in the air without it. The parking lock stays. */
const loose = [...numbered('transaxle-engine-bolt', 7), ...['drain', 'filler', 'top'].flatMap((one) => [`transaxle-${one}-plug`, `transaxle-${one}-gasket`]), 'transaxle-coolant-drain-gasket', 'transaxle-breather', 'transaxle-magnet', 'transaxle-strainer', 'transaxle-oil-separator', 'transaxle-cable-bracket-1', 'transaxle-cable-bracket-2', 'generator-cable-cap', 'motor-cable-cap', 'oil-pump-cover-seal', 'oil-pump-cover-plug', 'oil-pump-cover-plug-ring', 'counter-gear-shim', 'differential-shim'];
const bare = [...housing, ...bolts, ...seals, ...loose];
/** For a look at gears alone: the parking lock would stand in front. */
const parking = ['parking-motor', 'parking-motor-seal', ...numbered('parking-motor-bolt', 3), ...numbered('parking-motor-bolt-cap', 3), 'parking-lock-lever', 'parking-shaft-spacer', 'parking-shaft-clip', 'parking-detent-spring', 'parking-rod', 'parking-stopper'];
const front = { from: [-0.75, 0.545, 1.580], at: [0.2, 0.370, 1.490], fov: 24, ground: false };
/** Everything in front of the first shaft's middle, seen from the car's front. */
const open = (nodes, z = 1.569) => ({ nodes, away: [[0, 0, 1, z]] });

export const SHOTS = [
	{ name: 'closed, from the front left', from: [1.25, 0.775, 2.430], at: A, fov: 22, ground: false },
	{ name: 'closed, from the engine, damper off', from: [-1.05, 0.53, 1.60], at: [0.1, 0.39, 1.52], fov: 24, ground: false, hide: ['input-damper', 'input-damper-bolts'] },
	{ name: 'cut open, from the front', from: [0.3, 0.645, 2.830], at: [0.25, 0.400, 1.480], fov: 19, ground: false, hide: bolts, cut: [open([...housing, 'generator-stator', 'motor-stator', 'generator-rotor', 'motor-rotor'])] },
	{ name: 'case cut off', from: [-0.35, 0.975, 2.430], at: [0.24, 0.385, 1.480], fov: 21, ground: false, hide: [...bolts, 'generator-stator-bolts', 'motor-stator-bolts'], cut: [{ nodes: [...housing, 'generator-stator', 'motor-stator'], away: [[0, 0, 1, 1.569], [0, 1, 0, 0.422]] }] },
	{ name: 'all that turns', from: [-0.55, 0.875, 2.280], at: [0.24, 0.395, 1.480], fov: 20, ground: false, hide: [...bare, 'generator-stator', 'motor-stator', 'oil-pump-cover'] },
	{ name: 'gears from the engine\'s side', ...front, hide: [...bare, ...motors, ...engine, ...bearings, ...pump, 'reduction-carrier'] },
	{ name: 'parking lock', from: [-0.25, 0.27, 2.05], at: [0.235, 0.352, 1.655], fov: 14, ground: false, hide: [...bare, ...motors, ...engine, ...bearings, 'counter-gear', 'differential', 'side-gear-left', 'side-gear-right'] },
	{ name: 'power split', from: [-0.4, 0.465, 1.600], at: [0.22, 0.420, 1.568], fov: 13, ground: false, hide: [...bare, ...parking, ...motors, ...engine, ...bearings, 'counter-gear', 'differential', 'side-gear-left', 'side-gear-right'], cut: [{ nodes: ['power-split-carrier', 'power-split-sun'], away: [[-1, 0, 0, -0.2285]] }, ] },
	{ name: 'motor\'s reduction', from: [0.95, 0.495, 1.630], at: [0.28, 0.420, 1.568], fov: 13, ground: false, hide: [...bare, ...parking, ...motors, ...engine, ...bearings, ...pump, 'counter-gear', 'differential', 'side-gear-left', 'side-gear-right'], cut: [{ nodes: ['motor-sun', 'reduction-carrier'], away: [[1, 0, 0, 0.279]] }] },
	{ name: 'differential, cut open', from: [0.05, 0.775, 0.730], at: [0.18, 0.340, 1.380], fov: 16, ground: false, hide: [...bare, ...parking, ...motors, ...engine, ...bearings, ...pump, 'ring-gear', 'power-split-carrier', 'power-split-sun', 'reduction-carrier', 'motor-sun', 'counter-gear', 'parking-pawl', 'parking-pawl-shaft'], cut: [{ nodes: ['look-differential'], away: [[0, 0, -1, -1.380]] }] },
	{ name: 'all apart', from: [1.5, 1.35, 3.1], at: [0.42, 0.4, 1.48], fov: 31, apart: 1, ground: false, width: 1500 },
];
