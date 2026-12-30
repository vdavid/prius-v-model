/** What blender/stills.mjs draws: the area as it is, each step of the job in its order, all apart, and the wipers at work. */
import { angles } from './linkage.mjs';

const M = [0.02, 0.86, 1.42];
/** The engine below, so that nothing floats. */
const engine = { with: ['engine-core'] };
const view = { ...engine, from: [0.75, 2.05, 2.85], at: M, fov: 27, ground: false };
const near = { ...engine, from: [0.35, 1.75, 2.55], at: [-0.1, 0.83, 1.47], fov: 24, ground: false };
const arms = ['wiper-arm-left', 'wiper-arm-right'];
const both = (name) => [`${name}-left`, `${name}-right`];
/** The motor's crank turned by `by` degrees, and everything that follows it. */
const wipe = (by) => ({ 'wiper-crank-turn': by, ...angles(by) });
const glass = { with: ['glass'], from: [0.5, 2.5, 2.35], at: [0.1, 1.12, 1.2], fov: 36, ground: false };

export const SHOTS = [
	{ name: 'closed', ...view, place: 'outdoor' },
	{ name: '1 wiper arms', ...view, takeOff: arms },
	{ name: '2 plastic cowl', ...view, takeOff: ['cowl-louver'] },
	{ name: '3 wiper motor and linkage', ...view, takeOff: ['wiper-link'] },
	{ name: '4 brace', ...view, takeOff: ['cowl-reinforcement'] },
	{ name: '5 metal tray', ...view, takeOff: ['cowl-tray'] },
	{ name: '6 engine cover', ...near, takeOff: ['engine-cover'] },
	{ name: '7 coils', ...near, takeOff: ['ignition-coil'] },
	{ name: '8 spark plugs', ...near, takeOff: ['spark-plug'] },
	{ name: 'all apart', from: [1.7, 1.9, 3.9], at: [0.05, 0.95, 1.5], fov: 23, apart: 1, ground: false },
	{ name: 'coil and plug, cut free', from: [0.5, 1.0, 2.3], at: [-0.13, 0.72, 1.48], fov: 14, hide: ['head-cover', 'mount-wiper-link', 'engine-cover', 'oil-filler-cap', 'cowl-louver', 'cowl-tray', 'cowl-reinforcement', ...both('cowl-side-cover'), ...both('cowl-clip'), ...[1, 2, 3, 4, 5, 6, 7, 8].map((k) => `cowl-tray-bolt-${k}`), ...[1, 2, 3].map((k) => `cowl-reinforcement-bolt-${k}`), ...[1, 2, 3].map((k) => `engine-cover-stud-${k}`), ...Array.from({ length: 12 }, (_, k) => `head-cover-bolt-${k + 1}`), 'head-cover-long-bolt'], joints: { 'ignition-coil-slide/ignition-coil-4': 60, 'ignition-coil-bolt-screw/ignition-coil-bolt-4': 7920, 'spark-plug-screw/spark-plug-3': 3600 }, ground: false },
	{ name: 'linkage, parked', from: [0.4, 1.75, 1.95], at: [0.42, 0.91, 1.3], fov: 32, takeOff: ['cowl-louver'], hide: ['cowl-louver'], ground: false },
	{ name: 'linkage, halfway', from: [0.4, 1.75, 1.95], at: [0.42, 0.91, 1.3], fov: 32, takeOff: ['cowl-louver'], hide: ['cowl-louver'], joints: wipe(97), ground: false },
	{ name: 'wipers parked', ...glass },
	{ name: 'wipers halfway', ...glass, joints: wipe(97) },
	{ name: 'wipers all the way up', ...glass, joints: wipe(180) },
	{ name: 'blade', with: ['glass'], from: [0.35, 1.32, 1.75], at: [0.05, 1.05, 1.24], fov: 14, ground: false },
	{ name: 'linkage from below', from: [0.1, 0.4, 1.9], at: [0.4, 0.95, 1.33], fov: 26, hide: ['cowl-louver', 'cowl-tray', 'engine-cover', 'head-cover', 'cowl-reinforcement', 'mount-wells', 'mount-engine'], ground: false },
	{ name: 'phone', ...view, fov: 32, width: 412, height: 300, light: true }
];
