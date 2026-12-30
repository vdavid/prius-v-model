/** What blender/stills.mjs draws: the lining, what's behind it, a strut at both ends, the lock, and the tailgate open. */
const car = { with: ['body', 'glass', 'lamps', 'body-shell'] };
const inside = { from: [0.15, 1.15, -0.2], at: [0, 1.06, -2.1], fov: 40, ground: false, width: 1200, height: 900 };
const bare = ['tailgate-lining', 'tailgate-garnish-top', 'tailgate-garnish-side-left', 'tailgate-garnish-side-right'];
const pale = { color: { 'tailgate-inner-frame': '#b9bec2' } };

export const SHOTS = [
	{ name: 'lining', ...inside },
	{ name: 'behind the lining', ...inside, ...pale, hide: bare },
	{ name: 'open', from: [1.7, 1.35, -5.6], at: [0, 1.35, -2.0], fov: 32, ...car, joints: { 'tailgate-turn': 84 }, width: 1300, height: 950 },
	{ name: 'half open, from the side', from: [3.4, 1.7, -3.6], at: [0.3, 1.35, -2.1], fov: 24, ...car, joints: { 'tailgate-turn': 40 }, ground: false },
	{ name: 'lock', from: [0.5, 0.95, -1.75], at: [0, 0.72, -2.17], fov: 26, ground: false, ...pale, hide: [...bare, 'tailgate-inner-frame', 'tailgate-weight'] }
];
