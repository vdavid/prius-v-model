/** What blender/stills.mjs draws. */
const soft = ['left', 'right'].flatMap((side) => [`look-front-seat-${side}-cushion`, `look-front-seat-${side}-back`, `front-seat-${side}-cushion-heater`, `front-seat-${side}-back-heater`]);
const foam = ['left', 'right'].flatMap((side) => [`front-seat-${side}-cushion-foam`, `front-seat-${side}-back-foam`]);
const belts = ['front-belt-left-reel', 'front-belt-right-reel', 'front-belt-left', 'front-belt-right', 'front-belt-left-low', 'front-belt-right-low', 'front-belt-left-shoulder', 'front-belt-right-shoulder'];
const covers = ['left', 'right'].flatMap((side) => ['side-shield', 'inner-shield', 'track-cover-1', 'track-cover-2', 'track-cover-3', 'track-cover-4', 'hinge-cover-1', 'hinge-cover-2'].map((one) => `front-seat-${side}-${one}`)).concat('front-seat-left-lower-shield-1', 'front-seat-left-lower-shield-2');
const M = [0, 0.8, -0.05];
export const SHOTS = [
	{ name: 'from the front left', from: [2.6, 1.7, 2.9], at: M, fov: 24, ground: false },
	{ name: 'from behind', from: [1.6, 1.8, -3.2], at: M, fov: 24, ground: false },
	{ name: 'side', from: [6, 0.85, -0.05], at: [0, 0.85, -0.05], fov: 12, ground: false },
	{ name: 'driver up and forward, passenger reclined', from: [2.6, 1.7, 2.9], at: M, fov: 27, ground: false, joints: { 'front-seat-left-slide': 120, 'front-seat-left-height': 48, 'front-headrest-left-slide': 60, 'front-seat-right-recline': -70, 'front-seat-right-slide': 120 } },
	{ name: 'as one opens the door', from: [1.75, 1.65, 1.25], at: [0.35, 0.86, 0.02], fov: 34, ground: false },
	{ name: 'its rear, from the second row', from: [0.75, 1.35, -1.2], at: [0.33, 0.88, -0.1], fov: 40, ground: false },
	{ name: 'belts on', from: [1.5, 1.6, 1.7], at: [0.25, 0.82, 0.0], fov: 34, ground: false, joints: { 'front-belt-left-pull': 657.3, 'front-belt-right-pull': 330 } },
	{ name: 'reel and buckle', from: [-0.35, 0.75, 0.75], at: [0.55, 0.5, -0.12], fov: 26, ground: false },
	{ name: 'the frames, from the front left', from: [2.1, 2.0, 2.6], at: [0, 0.75, 0.05], fov: 26, ground: false, hide: [...soft, ...foam, ...covers, ...belts] },
	{ name: 'the driver’s frame, low', from: [1.75, 1.35, 1.5], at: [0.375, 0.48, 0.15], fov: 24, ground: false, hide: [...soft, ...foam, ...covers, ...belts, 'front-seat-right-group'] },
	{ name: 'the driver’s frame, lifted and slid forward', from: [1.75, 1.35, 1.5], at: [0.375, 0.48, 0.2], fov: 24, ground: false, hide: [...soft, ...foam, ...covers, ...belts, 'front-seat-right-group'], joints: { 'front-seat-left-height': 48, 'front-seat-left-slide': 120 } },
	{ name: 'foam without its cover', from: [1.75, 1.45, 1.6], at: [0.375, 0.75, 0.1], fov: 30, ground: false, hide: [...soft, ...belts, 'front-seat-right-group'] },
	{ name: 'from below', from: [1.0, -0.5, 1.4], at: [0.375, 0.5, 0.1], fov: 26, ground: false, hide: [...belts, 'front-seat-right-group'] }
];
