/**
 * The narrow spare wheel, T145/70D17, and what a flat tire looks like. The spare's sizes are its size code's. Its disc is a guess: a black steel one
 * with round holes, as such wheels usually have. We have no picture of this model's.
 */
import {
	DoubleSide,
	LatheGeometry,
	Mesh,
	MeshStandardMaterial,
	Path,
	Shape,
	ShapeGeometry,
	SphereGeometry,
	Vector2,
	type BufferGeometry
} from 'three';
import type { Car } from '../../car/car';
import type { Driving } from '../driving';
import { clamp, smooth } from '../random';
import { REAL } from '../real';
import { merge, paint } from './shapes';

const { wide, around } = REAL.spare;
/** Its rim, 17 inches, and how far its middle is inside of the hub's face. */
const RIM = (17 * 0.0254) / 2;
const INSIDE = -0.02;
/** Where its disc is, from the tire's middle: just inside of the tire's outer side, since the brake's caliper is behind it. */
const FACE = 0.066;
/** This car's usual tire: its radius, half its width, and how far its middle is inside. */
const FULL = { radius: 0.326, half: 0.1025, inside: -0.039 };

/** Around the wheel's axle, which is x, and out is +x. */
const turn = (points: number[][], how: string) =>
	paint(
		new LatheGeometry(
			points.map(([out, r]) => new Vector2(r, out)),
			56
		).rotateZ(-Math.PI / 2),
		how
	);
function wheel(): BufferGeometry {
	const half = wide / 2;
	const disc = new Shape().absarc(0, 0, RIM - 0.02, 0, Math.PI * 2, false);
	disc.holes.push(new Path().absarc(0, 0, 0.114, 0, Math.PI * 2, true));
	for (let k = 0; k < 8; k++) {
		const angle = (k / 8) * Math.PI * 2;
		const [x, y] = [Math.cos(angle) * 0.156, Math.sin(angle) * 0.156];
		disc.holes.push(new Path().absarc(x, y, 0.017, 0, Math.PI * 2, true));
	}
	const steel = '#4a5058';
	// The tire: flat on its tread, with two grooves, and round shoulders.
	const side = [
		[half - 0.012, RIM - 0.004],
		[half, RIM + 0.03],
		[half - 0.004, around - 0.03],
		[half - 0.02, around - 0.004],
		[0.024, around],
		[0.022, around - 0.006],
		[0.016, around - 0.006],
		[0.014, around]
	];
	const parts = [
		turn([...side.map(([x, r]) => [-x, r]), ...side.toReversed()], '#17191c'),
		turn(
			[
				[-half + 0.004, RIM + 0.008],
				[-half + 0.01, RIM - 0.012],
				[-0.02, RIM - 0.03],
				[half - 0.03, RIM - 0.022],
				[half - 0.01, RIM - 0.012],
				[half - 0.003, RIM + 0.009]
			],
			'#3c4249'
		),
		paint(new ShapeGeometry(disc, 40).rotateY(Math.PI / 2).translate(FACE, 0, 0), steel),
		// From the hub it comes out around the caliper. The car's own nuts hold it.
		turn(
			[
				[0.03, 0.03],
				[0.03, 0.074],
				[0.036, 0.084],
				[FACE - 0.004, 0.106],
				[FACE, 0.116]
			],
			steel
		),
		// And back to the rim.
		turn(
			[
				[FACE, RIM - 0.02],
				[FACE - 0.012, RIM - 0.012]
			],
			steel
		)
	];
	return merge(parts).translate(INSIDE, 0, 0);
}

const NAMES = ['front', 'front', 'rear', 'rear'].map((end, k) => ({
	hub: `${end}-hub${k % 2 ? '@right' : ''}`,
	wheel: `wheel-winter-${end}${k % 2 ? '@right' : ''}`
}));
/** Shows on the car what its tires went through. */
export class Spare {
	readonly #car: Car;
	readonly #paint = new MeshStandardMaterial({
		vertexColors: true,
		side: DoubleSide,
		roughness: 0.6,
		envMapIntensity: 0.8
	});
	readonly #wheel = new Mesh(wheel(), this.#paint);
	/** What's left of a flat tire bulges beside its rim, just above the road. */
	readonly #bulge = new Mesh(paint(new SphereGeometry(1, 28, 12), '#17191c'), this.#paint);
	#on = -1;

	constructor(car: Car) {
		this.#car = car;
		this.#wheel.matrixAutoUpdate = false;
		this.#wheel.visible = this.#bulge.visible = false;
		car.group.add(this.#wheel, this.#bulge);
	}
	/** After the car's joints are set. */
	step({ corners, wheels }: Driving) {
		const on = corners.findIndex(({ spare }) => spare);
		if (on !== this.#on) {
			this.#on = on;
			this.#car.setOff(on < 0 ? [] : [NAMES[on].wheel]);
			this.#wheel.visible = on >= 0;
		}
		if (on >= 0) this.#car.matrixOf(NAMES[on].wheel, this.#wheel.matrix);
		const flat = corners.findIndex(({ air }) => air < 1);
		this.#bulge.visible = flat >= 0;
		const hub = flat < 0 ? undefined : this.#car.placeOf(NAMES[flat].hub);
		if (!hub) return;
		const { air, spare } = corners[flat];
		const gone = (1 - clamp(air, 0, 1)) ** 2;
		const low = REAL.flat * gone;
		const { radius, half, inside } = spare
			? { radius: around, half: wide / 2, inside: INSIDE }
			: FULL;
		const side = flat % 2 ? -1 : 1;
		this.#bulge.position.set(hub.x + side * inside, hub.y - radius + low + 0.028, hub.z);
		this.#bulge.rotation.y = flat < 2 ? wheels : 0;
		// As long as the piece of tire that lies on the road.
		const long = Math.sqrt(Math.max(radius ** 2 - (radius - low) ** 2, 1e-4));
		this.#bulge.scale.set(half + 0.022 * smooth(0, 1, gone), 0.034, long * 0.94);
	}
	dispose() {
		this.#wheel.geometry.dispose();
		this.#bulge.geometry.dispose();
		this.#paint.dispose();
	}
}
