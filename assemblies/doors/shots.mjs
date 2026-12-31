/** What blender/stills.mjs draws: the lining, what's behind it, the lifter at both ends, the lock and strap, and all doors open. */
const car = { with: ['body', 'glass', 'body-shell'] };
const inner = (which) => ['lining', 'film', 'lining-screw-left-1', 'lining-screw-left-2'].map((one) => `${which}-door-${one}${one.startsWith('lining-screw') ? '' : '-left'}`);
const clips = (which) => Array.from({ length: 9 }, (_, k) => `${which}-door-lining-clip-left-${k + 1}`);
const front = { from: [-1.6, 0.9, 0.42], at: [0.8, 0.86, 0.42], fov: 34, ground: false, width: 1100, height: 1050 };
const rear = { ...front, from: [-1.6, 0.9, -0.68], at: [0.8, 0.88, -0.68] };
/** Without the outer panels. */
const outside = { ...car, from: [4.6, 0.95, 0.42], at: [0.8, 0.95, 0.42], fov: 20, ground: false, color: { 'front-door-inner-frame-left': '#b9bec2', 'rear-door-inner-frame-left': '#b9bec2' }, hide: ['look-front-door-left', 'look-rear-door-left', 'side-panel-left', 'front-fender-left', 'body-shell'] };
const only = { hide: ['doors-right'] };
/** Black paint hides what's pressed into it. */
const pale = { color: { 'front-door-inner-frame-left': '#b9bec2', 'rear-door-inner-frame-left': '#b9bec2' } };
const bare = (which) => [...only.hide, ...inner(which), ...clips(which)];

export const SHOTS = [
	{ name: 'front lining', ...front, ...only },
	{ name: 'rear lining', ...rear, ...only },
	{ name: 'front lining, its shape', ...front, fov: 26, ...only, color: { 'front-door-lining-left': '#8b9095' } },
	{ name: 'rear lining, its shape', ...rear, fov: 26, ...only, color: { 'rear-door-lining-left': '#8b9095' } },
	{ name: 'behind the front lining', ...front, ...pale, hide: bare('front') },
	{ name: 'behind the rear lining', ...rear, ...pale, hide: bare('rear') },
	{ name: 'front lifter from outside, closed', ...outside },
	{ name: 'front lifter from outside, open', ...outside, joints: { 'front-door-window-turn': 14 } },
	{ name: 'rear lifter from outside, open', ...outside, from: [4.6, 0.95, -0.68], at: [0.8, 0.95, -0.68], joints: { 'rear-door-window-turn': 8.2 } },
	{ name: 'front armrest', from: [-0.1, 1.35, 0.15], at: [0.72, 0.84, 0.45], fov: 26, ground: false, ...only },
	{ name: 'front lock', from: [0.2, 1.0, -0.62], at: [0.83, 0.8, -0.03], fov: 16, ground: false, ...pale, hide: bare('front') },
	{ name: 'doors open', from: [5.2, 1.7, -1.6], at: [0.9, 0.8, -0.1], fov: 27, ...car, joints: { 'front-door-turn': 55, 'rear-door-turn': 60, 'front-door-window-turn': 12 }, width: 1300, height: 850 },
	{ name: 'front hinges and strap', from: [2.6, 0.9, 1.9], at: [0.86, 0.66, 0.86], fov: 18, ...car, hide: ['front-fender-left'], joints: { 'front-door-turn': 50 }, ground: false }
];
