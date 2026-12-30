/** What blender/stills.mjs draws. */
const M = [-0.06, 0.72, 1.6];
export const SHOTS = [
	{ name: 'all of it, from the front left', from: [1.5, 1.4, 3.1], at: M, fov: 24, ground: false },
	{ name: 'on the engine, from the front', from: [0.5, 1.5, 3.2], at: [-0.12, 0.68, 1.56], fov: 20, ground: false, with: ['engine-core', 'intake'], hide: ['air-box-lid', 'air-box-case', 'air-filter', 'air-hose-elbow', 'air-inlet', 'air-silencer-small', 'air-hose-lower', 'intake-manifold', 'throttle-body'] },
	{ name: 'rail and injectors', from: [0.35, 1.15, 2.3], at: [-0.13, 0.76, 1.61], fov: 17, ground: false },
	{ name: 'one injector in its port, cut', from: [0.75, 0.85, 1.85], at: [-0.268, 0.72, 1.59], fov: 9, ground: false, with: ['engine-core'], cut: [{ nodes: ['cylinder-head', 'fuel-rail', 'fuel-injector-1', 'fuel-injector-seat-1', 'fuel-injector-ring-1', 'camshaft-housing'], away: [[1, 0, 0, -0.268]] }], hide: ['throttle-water-hose-1', 'throttle-water-hose-2', 'vapor-hose-front', 'vapor-hose-rear', 'vapor-hose-manifold', 'vapor-pipe', 'vapor-valve', 'vapor-valve-bracket', 'crankcase-valve-hose', 'engine-cover-cushion-1', 'engine-cover-cushion-2', 'engine-cover-cushion-3', 'fuel-injector-2', 'fuel-injector-3', 'fuel-injector-4', 'cylinder-block', 'timing-cover'] },
	{ name: 'valve and hoses, from the left', from: [1.3, 1.0, 2.1], at: [0.08, 0.72, 1.6], fov: 24, ground: false },
	{ name: 'all apart', from: [1.5, 1.4, 3.3], at: M, fov: 28, apart: 1, ground: false }
];
