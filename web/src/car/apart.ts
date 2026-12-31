/** Where each part goes when the car comes apart: away from the middle of what it belongs to, and that away from the middle of the car. */
import { Box3, Vector3 } from 'three';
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

export type Axis = 'x' | 'y' | 'z';
const AXES = ['x', 'y', 'z'] as const;

/** The axis along which boxes are flattest, compared with all of them together: the way they're stacked. */
export function stacked(boxes: Box3[]): Axis {
	const size = boxes.reduce((sum, box) => sum.union(box), new Box3()).getSize(new Vector3());
	const thick = (a: Axis) =>
		boxes.reduce((sum, { min, max }) => sum + max[a] - min[a], 0) / Math.max(size[a], 1e-4);
	return [...AXES].sort((a, b) => thick(a) - thick(b))[0];
}

/**
 * For a thing by itself, as in a parts drawing: its pieces line up along one axis, in the order in which they sit, each clear of all that lay
 * before or behind it. Gives how far each of these boxes moves.
 */
export function spread(boxes: Box3[], along: Axis): Vector3[] {
	const whole = boxes.reduce((sum, box) => sum.union(box), new Box3());
	if (whole.isEmpty()) return boxes.map(() => new Vector3());
	const size = whole.getSize(new Vector3());
	const center = whole.getCenter(new Vector3());
	const across = AXES.filter((a) => a !== along);
	const gap = size.length() * 0.03;
	const middle = ({ min, max }: Box3, a: Axis) => (min[a] + max[a]) / 2;
	/** One lies before the other. Those that only touch at their edges don't. */
	const meet = (a: Box3, b: Box3) =>
		across.every((one) => {
			const slack = 0.1 * Math.min(a.max[one] - a.min[one], b.max[one] - b.min[one]);
			return a.min[one] + slack < b.max[one] && b.min[one] + slack < a.max[one];
		});

	const order = [...boxes.keys()].sort((a, b) => middle(boxes[a], along) - middle(boxes[b], along));
	const moves = new Map<number, number>();
	order.forEach((k, nth) => {
		let move: number | undefined;
		for (let i = 0; i < nth; i++) {
			const before = order[i];
			if (!meet(boxes[before], boxes[k])) continue;
			const free = boxes[before].max[along] + moves.get(before)! + gap - boxes[k].min[along];
			move = Math.max(move ?? 0, free);
		}
		// Beside all others, it goes along with the one before.
		moves.set(k, move ?? (nth ? moves.get(order[nth - 1])! : 0));
	});
	// A long row of many small things would leave the picture.
	const longest = Math.max(...moves.values(), 1e-6);
	const most = Math.min(Math.max(size.length() * 2.2, 0.05), 6);
	const scale = Math.min(1, most / longest);
	const half = (longest * scale) / 2;
	return boxes.map((box, k) => {
		const out = new Vector3();
		for (const a of across) out[a] = (middle(box, a) - center[a]) * 0.4;
		out[along] = moves.get(k)! * scale - half;
		return out;
	});
}
