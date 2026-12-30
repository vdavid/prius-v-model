/** What blender/stills.mjs draws. */
const ground = false;
export const SHOTS = [
	{ name: 'all of it, from the left rear', from: [3.4, 2.3, -3.2], at: [0, 0.8, 0], fov: 36, with: ['floor-cable', 'computers', 'sensors', 'inverter', 'battery-12v'], ground },
	{ name: 'under the hood', from: [0.2, 2.5, 3.1], at: [0, 0.7, 1.6], fov: 38, ground },
	{ name: 'behind the dashboard', from: [0.2, 1.4, -0.5], at: [0, 0.8, 0.95], fov: 46, ground },
	{ name: 'left sill, door, and roof', from: [2.6, 1.6, 0.9], at: [0.6, 0.85, -0.3], fov: 48, ground }
];
