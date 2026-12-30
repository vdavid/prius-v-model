const car = { with: ['body', 'glass', 'lamps'], hide: ['front-plate', 'rear-plate'] };
const front = ['plate-holder-front'], rear = ['plate-holder-rear'];
export const SHOTS = [
	{ name: 'front', from: [0.2, 0.72, 3.1], at: [0, 0.476, 2.3], fov: 27, hide: rear, ground: false },
	{ name: 'rear', from: [0.42, 1.1, -3.1], at: [0, 0.86, -2.25], fov: 28, hide: front, ground: false },
	{ name: 'letters', from: [-0.02, 0.62, 2.62], at: [-0.09, 0.476, 2.3], fov: 30, hide: rear, ground: false },
	{ name: 'front, on the car', from: [0.75, 1.35, 4.6], at: [0, 0.6, 2.2], fov: 22, ...car },
	{ name: 'rear, on the car', from: [0.9, 1.45, -4.6], at: [0, 0.9, -2.2], fov: 22, ...car }
];
