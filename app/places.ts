/** Where the detailed car's wheels, doors, windows, and seats are in the picture, for the words the screens put there. As `../places.ts`. */
import { Matrix4, Vector3, type PerspectiveCamera } from 'three';
import { corners, seats, type Seat } from '../../src/logic/living';
import { middle } from '../../src/car/camera';
import type { Anchor } from '../../src/car/labels';
import type { SeatPlaces } from '../../src/car/people';
import type { Body } from './body';

/** The middle of the hips, in meters, on this car's own seats. */
export const seatPlaces: SeatPlaces = {
	driver: { at: [0.374, 0.6, 0.06], size: 1 },
	passenger: { at: [-0.374, 0.6, 0.06], size: 1 },
	'2l': { at: [0.45, 0.65, -0.8], size: 0.94 },
	'2c': { at: [0, 0.655, -0.8], size: 0.9 },
	'2r': { at: [-0.45, 0.65, -0.8], size: 0.94 },
	'3l': { at: [0.255, 0.68, -1.5], size: 0.82 },
	'3r': { at: [-0.255, 0.68, -1.5], size: 0.82 }
};

interface Spot {
	name: string;
	/** What it moves with, and where that stood when the car was closed. */
	on?: { node: string; rest: Matrix4 };
	at: Vector3;
	out?: Vector3;
}

export function createDetailedPlaces({ car }: Body) {
	const spots: Spot[] = [];
	const add = (name: string, at: number[], node?: string, out?: number[]) => {
		const rest = new Matrix4();
		const on = node && car.matrixOf(node, rest) ? { node, rest: rest.invert() } : undefined;
		spots.push({
			name,
			on,
			at: new Vector3().fromArray(at),
			out: out && new Vector3().fromArray(out).normalize()
		});
	};
	for (const corner of corners) {
		const [front, left] = [corner[0] === 'f', corner[1] === 'l'];
		const side = left ? 1 : -1;
		const [end, hand] = [front ? 'front' : 'rear', left ? 'left' : 'right'];
		const hub = car.placeOf(`${end}-hub`)!;
		const door = `${end}-door-${hand}`;
		add(`wheel-${corner}`, [0.86 * side, hub.y, hub.z]);
		add(`door-${corner}`, [0.86 * side, 0.72, front ? 0.36 : -0.66], door, [side, 0, 0]);
		const window = [0.65 * side, 1.25, front ? 0.22 : -0.68];
		add(`window-${corner}`, window, door, [side, 0.2, 0]);
	}
	add('tailgate', [0, 0.95, -2.2], 'tailgate', [0, 0.1, -1]);
	add('hood', [0, 0.95, 1.72], 'hood', [0, 0.7, 0.7]);
	for (const { seat } of seats) {
		const [x, y, z] = seatPlaces[seat as Seat].at;
		add(`seat-${seat}`, [x, y + 0.72, z - 0.2]);
	}

	const [spot, center, now] = [new Vector3(), new Vector3(), new Matrix4()];
	return (camera: PerspectiveCamera, width: number, height: number, inside: boolean): Anchor[] => {
		center.fromArray(middle).project(camera);
		return spots.flatMap(({ name, on, at, out }) => {
			if (name.startsWith('seat-') !== inside) return [];
			spot.copy(at);
			if (on && car.matrixOf(on.node, now)) spot.applyMatrix4(on.rest).applyMatrix4(now);
			if (out) {
				const toward = out.dot(camera.position) - out.dot(spot);
				if (toward < 0.12 * camera.position.distanceTo(spot)) return [];
			}
			spot.project(camera);
			return {
				text: name,
				x: ((spot.x + 1) / 2) * width,
				y: ((1 - spot.y) / 2) * height,
				side: spot.x < center.x ? -1 : 1
			};
		});
	};
}
