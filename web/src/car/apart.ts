/** Where each part goes when the car comes apart: away from the middle of what it belongs to, and that away from the middle of the car. */
import { Vector3 } from 'three';
import type { LayerId } from './layers';

/** How far a whole layer moves by itself, in meters: up is up, and `z` is to the front. By eye, so that they clear each other. */
const LAYER: Partial<Record<LayerId, [number, number, number]>> = {
	body: [0, 1.15, 0],
	glass: [0, 1.75, 0],
	doors: [0, 0.25, 0],
	interior: [0, 0.75, 0],
	seats: [0, 0.35, 0],
	engine: [0, 0.2, 1.15],
	hybrid: [0, -0.1, 0.9],
	cooling: [0, 0.1, 1.5],
	climate: [0, 0.5, 0.9],
	battery: [0, -0.2, 0],
	electrics: [0, 0.55, 0.1],
	exhaust: [0, -0.85, 0],
	fuel: [0, -0.6, -0.5],
	brakes: [0, -0.35, 0],
	chassis: [0, -0.35, 0.1]
};
/** The whole thing rises, so that nothing goes through the floor. */
const LIFT = 0.95;
const middle = new Vector3(0, 0.65, 0);

export function way(part: Vector3, cluster: Vector3, layer: LayerId): Vector3 {
	const [x, y, z] = LAYER[layer] ?? [0, 0, 0];
	const out = cluster
		.clone()
		.sub(middle)
		.multiply(new Vector3(0.95, 0.35, 0.42));
	return out.add(part.clone().sub(cluster).multiplyScalar(0.5)).add(new Vector3(x, y + LIFT, z));
}
