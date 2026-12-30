/** The board of details: one picture per sample, and one with a phone's materials. Places in millimeters, as in build.py. */
const samples = { loom: [0, 24], 'tape-and-wires': [170, 24], 'hose-spring-clamp': [355, 14], 'hose-worm-and-ear': [530, 22], plugs: [0, -112], boot: [170, -120], housing: [360, -120], 'housing-ribs-fins-boss': [530, -120], molded: [0, -260], 'molded-ribs': [170, -260], pressed: [360, -260], 'weld-and-bolts': [530, -260], stickers: [0, -390] };
const one = (name, more) => {
	const [x, z] = [samples[name][0] / 1000, -samples[name][1] / 1000];
	return { name, from: [x - 0.08, 0.27, z + 0.3], at: [x, 0.01, z], fov: name.includes('fins') ? 27 : 22, width: 960, height: 600, hide: Object.keys(samples).filter((other) => other !== name), ...more };
};
export const SHOTS = [...Object.keys(samples).map((name) => one(name)), { ...one('loom', { light: true }), name: 'loom: light' }, { ...one('molded', { place: 'outdoor' }), name: 'molded: outdoors' }];
