/** What blender/stills.mjs draws. Every view hides the winter wheels, except the two that show them. */
const winter = ['wheel-winter-front', 'wheel-winter-rear'];
const front = ['rear-left', ...winter];
const rear = ['front-left', ...winter];
const F = [0.8, 0.33, 1.39];
const R = [0.8, 0.33, -1.39];
const from = ([a, b, c], x, y, z) => [a + x, b + y, c + z];
const wheels = ['wheel-summer', 'wheel-winter', 'wheel-nut'];
const nuts = (corner) => [1, 2, 3, 4, 5].map((k) => `wheel-nut-${corner}-${k}`);
const still = { ground: false };

export const SHOTS = [
	{ name: 'closed', from: from(F, 1.7, 0.45, 1.5), at: F, fov: 18, hide: front, place: 'outdoor' },
	{ name: 'cover off', from: from(F, 2.2, 0.1, 0.5), at: F, fov: 18, hide: [...front, 'wheel-cover-front'] },
	{ name: 'winter wheel', from: from(F, 1.7, 0.45, 1.5), at: F, fov: 18, hide: ['rear-left', 'wheel-summer-front'], place: 'outdoor' },
	// From where this car's own was photographed: private/photos/this-car/outside-4.jpg, by fit/winter.py.
	{ name: 'winter wheel, as photographed', from: [1.436, 0.613, 1.379], at: [0.511, 0.233, 1.416], fov: 55.2, width: 1100, height: 828, hide: ['rear-left', 'wheel-summer-front'], place: 'outdoor' },
	{ name: 'front, wheel off', from: from(F, 1, 0.35, 0.75), at: from(F, 0, 0, 0.03), fov: 17, hide: ['rear-left'], alsoOff: wheels, ...still },
	{ name: 'front, from the car', from: from(F, -1, 0.35, 0.8), at: from(F, 0, 0, 0.03), fov: 17, hide: ['rear-left'], alsoOff: wheels, ...still },
	{ name: 'front, apart', from: from(F, 1.3, 0.75, 2.1), at: from(F, 0.24, 0, 0.12), fov: 25, hide: front, apart: 1, ...still },
	{ name: 'front, apart without the wheel', from: from(F, 0.75, 0.45, 1.35), at: from(F, 0, 0.01, 0.12), fov: 23, hide: ['rear-left', 'wheel-winter-front', 'wheel-summer-front', 'wheel-cover-front', ...nuts('front')], apart: 1, ...still },
	{ name: 'rear, wheel off', from: from(R, 1, 0.35, -0.75), at: from(R, 0, 0, -0.03), fov: 17, hide: ['front-left'], alsoOff: wheels, ...still },
	{ name: 'rear, from the car', from: from(R, -1, 0.35, -0.8), at: from(R, 0, 0, -0.03), fov: 17, hide: ['front-left'], alsoOff: wheels, ...still },
	{ name: 'rear, apart', from: from(R, 1.3, 0.75, -2.1), at: from(R, 0.26, 0, -0.12), fov: 25, hide: rear, apart: 1, ...still },
	{ name: 'rear, apart without the wheel', from: from(R, 0.75, 0.45, -1.35), at: from(R, 0.02, 0.02, -0.1), fov: 25, hide: ['front-left', 'wheel-winter-rear', 'wheel-summer-rear', 'wheel-cover-rear', ...nuts('rear')], apart: 1, ...still },
	{ name: 'caliper comes off', from: from(F, 0.75, 0.4, 1.1), at: from(F, 0, 0.03, 0.14), fov: 19, hide: ['rear-left'], alsoOff: wheels, takeOff: ['front-caliper'], ...still },
	{ name: 'pads worn out', from: from(F, 0.25, 0.75, 0.8), at: from(F, -0.03, 0, 0.13), fov: 14, hide: ['rear-left'], alsoOff: wheels, joints: { 'front-piston-slide': 24, 'front-caliper-slide': -12, 'front-brake-pad-outer-slide': -12, 'front-brake-pad-inner-slide': 12, 'front-brake-pad-outer-lining-wear': 12, 'front-brake-pad-inner-lining-wear': 12 }, ...still },
	{ name: 'parking brake', from: from(R, 0.95, 0.2, -0.3), at: R, fov: 16, hide: ['front-left', 'rear-hub', 'rear-pad-clip-outer-upper', 'rear-pad-clip-outer-lower', 'rear-pad-clip-inner-upper', 'rear-pad-clip-inner-lower'], alsoOff: ['rear-brake-disc', ...wheels], ...still },
	{ name: 'pads half worn', from: from(F, -0.02, 0.9, 0.13), at: from(F, -0.03, 0, 0.13), fov: 9, hide: ['rear-left', 'front-caliper', 'front-caliper-bracket'], alsoOff: wheels, joints: { 'front-brake-pad-outer-slide': -6, 'front-brake-pad-inner-slide': 6, 'front-brake-pad-outer-lining-wear': 6, 'front-brake-pad-inner-lining-wear': 6 }, ...still },
	{ name: 'front disc', from: from(F, 0.55, 0.3, 0.75), at: F, fov: 18, hide: ['rear-left', 'front-pad-clip-outer-upper', 'front-pad-clip-outer-lower', 'front-pad-clip-inner-upper', 'front-pad-clip-inner-lower', ...[1, 2, 3, 4].map((k) => `front-hub-body-bolt-${k}`), 'front-bracket-bolt-1', 'front-bracket-bolt-2', 'front-hub-body', 'look-front-hub', 'drive-shaft-nut', 'front-dust-shield', 'front-caliper', 'front-caliper-bracket', 'front-brake-pad-outer', 'front-brake-pad-inner', ...[1, 2, 3, 4, 5].map((k) => `hub-bolt-front-${k}`)], alsoOff: wheels, ...still },
	{ name: 'rear disc from behind', from: from(R, -0.75, 0.2, -0.45), at: R, fov: 20, hide: ['front-left', 'rear-pad-clip-outer-upper', 'rear-pad-clip-outer-lower', 'rear-pad-clip-inner-upper', 'rear-pad-clip-inner-lower', 'rear-bracket-bolt-1', 'rear-bracket-bolt-2', 'parking-brake', 'rear-hub-body', 'look-rear-hub', 'rear-caliper', 'rear-caliper-bracket', 'rear-brake-pad-outer', 'rear-brake-pad-inner', ...[1, 2, 3, 4].map((k) => `rear-hub-bearing-bolt-${k}`), ...[1, 2, 3, 4, 5].map((k) => `hub-bolt-rear-${k}`)], alsoOff: wheels, ...still },
	{ name: 'nuts coming off', from: from(R, 0.8, 0.3, -1), at: from(R, 0.06, 0, 0), fov: 17, hide: [...rear, 'wheel-cover-rear'], joints: { 'wheel-nut-screw/wheel-nut-rear-3': 14400, 'wheel-nut-screw/wheel-nut-rear-4': 7200, 'wheel-nut-screw/wheel-nut-rear-5': 4320 }, ...still },
	{ name: 'all four', from: [2.9, 1.5, 3.6], at: [0, 0.25, 0], fov: 32, hide: winter, right: ['front-left', 'rear-left'], place: 'outdoor' },
	{ name: 'phone', from: from(F, 1.9, 0.6, 1.7), at: F, fov: 19, width: 412, height: 380, light: true, hide: front }
];
