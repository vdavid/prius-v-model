/**
 * Two kids in the second row, in child seats and snowsuits: drawn simply, as in a picture book, and like nobody real. Sizes are in the car's own
 * meters, on the cushions of assemblies/middle-row. They look around, lean into bends, and wave now and then.
 */
import {
	BufferAttribute,
	BufferGeometry,
	Group,
	Mesh,
	MeshStandardMaterial,
	SphereGeometry,
	TorusGeometry
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import type { Driving } from '../driving';
import { clamp, noise } from '../random';
import { box, merge, paint } from './shapes';
import { skin, type Limb } from './solid';

type Point = [x: number, y: number, z: number];
interface Look {
	/** Of the car, to the left. */
	x: number;
	/** Against the bigger one. */
	size: number;
	suit: string;
	dark: string;
	hat: string;
	skin: string;
	seat: string;
	ears: boolean;
}
const LOOKS: Look[] = [
	{
		x: -0.45,
		size: 1,
		suit: '#e0a52c',
		dark: '#b57d17',
		hat: '#c8504a',
		skin: '#d9a583',
		seat: '#3a4048',
		ears: false
	},
	{
		x: 0.45,
		size: 0.86,
		suit: '#3e9a92',
		dark: '#2b736d',
		hat: '#8d6f52',
		skin: '#e3b494',
		seat: '#4a3f55',
		ears: true
	}
];
/** Where the cushion's top is, and the seat back's front. */
const CUSHION = 0.625;
const BACK = -0.94;

const ball = (r: number, at: Point, how: string, squash: Point = [1, 1, 1], fine = 14) =>
	paint(new SphereGeometry(r, fine, Math.round(fine * 0.7)).scale(...squash).translate(...at), how);
/** Limbs of one color, melted into each other. */
function soft(limbs: Omit<Limb, 'bone'>[], how: string) {
	const { at, index } = skin(
		limbs.map((one) => ({ bone: 0, ...one })),
		0.013
	);
	const geometry = new BufferGeometry();
	geometry.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
	geometry.setIndex(index);
	return smooth(geometry, how);
}
/** Like `paint`, but round: corners share their normals. */
function smooth(geometry: BufferGeometry, how: string) {
	// One without an index has its round normals already.
	if (geometry.index) geometry.computeVertexNormals();
	const normals = (geometry.index ? geometry.toNonIndexed() : geometry)
		.getAttribute('normal')
		.clone();
	const flat = paint(geometry, how);
	flat.setAttribute('normal', normals);
	return flat;
}
const round = (r: number, at: Point, how: string, squash: Point = [1, 1, 1]) =>
	smooth(new SphereGeometry(r, 26, 18).scale(...squash).translate(...at), how);

const pad = (size: Point, at: Point, how: string) =>
	smooth(new RoundedBoxGeometry(...size, 3, Math.min(...size) * 0.42).translate(...at), how);
/** A shell with sides beside the head, a cushion, and a harness. Its origin is on the car's cushion, at the back. */
function seat({ seat: shell, size }: Look) {
	const high = 0.66 * size;
	return merge([
		pad([0.4, 0.09, 0.4], [0, 0.045, 0.2], shell),
		pad([0.38, high, 0.07], [0, high / 2, 0.02], shell),
		...[-1, 1].flatMap((side) => [
			pad([0.05, 0.17, 0.32], [side * 0.19, 0.13, 0.2], shell),
			pad([0.05, 0.26 * size, 0.17], [side * 0.175, high - 0.13 * size, 0.09], shell),
			pad([0.05, 0.2, 0.1], [side * 0.185, 0.3, 0.07], shell)
		]),
		pad([0.29, 0.05, 0.36], [0, 0.11, 0.22], '#6d747c'),
		pad([0.29, high - 0.08, 0.03], [0, high / 2 + 0.02, 0.065], '#6d747c')
	]);
}
/** All below the neck. The same origin. */
function body({ suit, dark, size, skin: tone }: Look) {
	const s = size;
	const sit = 0.17;
	const shoulder = sit + 0.27 * s;
	const legs = [-1, 1].flatMap((side) => [
		{
			a: [side * 0.06, sit + 0.01, 0.15],
			b: [side * 0.085, sit + 0.03, 0.4 * s + 0.02],
			from: 0.066,
			to: 0.056
		},
		{
			a: [side * 0.085, sit + 0.03, 0.4 * s + 0.02],
			b: [side * 0.09, sit - 0.12, 0.46 * s + 0.02],
			from: 0.056,
			to: 0.05
		}
	]) as Omit<Limb, 'bone'>[];
	const chest: Omit<Limb, 'bone'> = {
		a: [0, sit + 0.03, 0.15],
		b: [0, shoulder - 0.03, 0.14],
		from: 0.1 * s,
		to: 0.085 * s,
		slim: 1.25
	};
	const strap = (side: number) =>
		box([0.028, 0.23 * s, 0.012], [side * 0.05, sit + 0.17 * s, 0.243 * s + 0.005], '#23272c');
	return merge([
		soft([chest, ...legs], suit),
		...[-1, 1].map((side) =>
			round(0.055, [side * 0.09, sit - 0.15, 0.49 * s + 0.03], dark, [0.85, 0.8, 1.35])
		),
		// One arm rests, and the other is `arm`, since it waves.
		soft(
			[
				{
					a: [0.105 * s, shoulder - 0.03, 0.14],
					b: [0.14 * s, shoulder - 0.14 * s, 0.2],
					from: 0.045,
					to: 0.04
				},
				{
					a: [0.14 * s, shoulder - 0.14 * s, 0.2],
					b: [0.07 * s, shoulder - 0.17 * s, 0.3],
					from: 0.04,
					to: 0.034
				}
			],
			suit
		),
		round(0.036, [0.06 * s, shoulder - 0.17 * s, 0.325], dark),
		round(0.05, [0, shoulder + 0.02, 0.14], tone, [1, 1.1, 1]),
		strap(-1),
		strap(1),
		box([0.05, 0.05, 0.02], [0, sit + 0.06, 0.255 * s + 0.004], '#c4413a')
	]);
}
/** From its shoulder. */
const arm = ({ suit, dark, size: s }: Look) =>
	merge([
		soft(
			[
				{ a: [0, 0, 0], b: [-0.045, -0.1 * s, 0.05], from: 0.045, to: 0.04 },
				{ a: [-0.045, -0.1 * s, 0.05], b: [-0.02, -0.1 * s, 0.16], from: 0.04, to: 0.034 }
			],
			suit
		),
		round(0.036, [-0.015, -0.1 * s, 0.185], dark)
	]);
/** From its neck. A big round one, with dots for eyes. */
function head({ hat, skin: tone, ears }: Look) {
	const face: BufferGeometry[] = [
		round(0.103, [0, 0.105, 0.01], tone, [1, 0.96, 0.95]),
		ball(0.013, [0, 0.092, 0.108], '#cf8f6e', [1, 0.9, 0.8]),
		...[-1, 1].flatMap((side) => [
			ball(0.0125, [side * 0.036, 0.112, 0.1], '#22262b', [0.85, 1.15, 0.6]),
			ball(0.004, [side * 0.036 + 0.004, 0.117, 0.107], '#ffffff'),
			ball(0.019, [side * 0.06, 0.082, 0.087], '#e0877a', [1, 0.7, 0.4])
		]),
		// A smile is a piece of a ring.
		smooth(
			new TorusGeometry(0.026, 0.0038, 6, 14, Math.PI * 0.8)
				.rotateZ(Math.PI * 1.1)
				.translate(0, 0.081, 0.102),
			'#8a3f38'
		)
	];
	const cap = smooth(
		new SphereGeometry(0.114, 26, 14, 0, Math.PI * 2, 0, Math.PI * 0.44)
			.rotateX(-0.2)
			.translate(0, 0.112, 0.004),
		hat
	);
	const rim = smooth(
		new TorusGeometry(0.111, 0.017, 10, 28).rotateX(Math.PI / 2 - 0.2).translate(0, 0.134, 0.004),
		ears ? '#a98a6b' : '#f0e6d6'
	);
	const top = ears
		? [-1, 1].flatMap((side) => [
				round(0.035, [side * 0.078, 0.208, 0], hat, [1, 1, 0.6]),
				ball(0.02, [side * 0.078, 0.208, 0.016], '#d9b79a', [1, 1, 0.5])
			])
		: [round(0.036, [0, 0.238, -0.012], '#f0e6d6')];
	return merge([...face, cap, rim, ...top]);
}

export class Kids {
	readonly group = new Group();
	readonly #paint = new MeshStandardMaterial({
		vertexColors: true,
		roughness: 0.85,
		envMapIntensity: 1.1
	});
	readonly #heads: Group[] = [];
	readonly #arms: Group[] = [];

	constructor() {
		const { group } = this;
		group.visible = false;
		for (const look of LOOKS) {
			const one = new Group();
			one.position.set(look.x, CUSHION, BACK);
			// The cushion rises to the front, and so do they.
			one.rotation.x = -0.1;
			const put = (geometry: BufferGeometry, to: Group) => to.add(new Mesh(geometry, this.#paint));
			put(seat(look), one);
			put(body(look), one);
			const [top, left] = [new Group(), new Group()];
			top.position.set(0, 0.2 + 0.27 * look.size, 0.145);
			top.scale.setScalar(0.92 + 0.08 * look.size);
			left.position.set(-0.105 * look.size, 0.14 + 0.27 * look.size, 0.14);
			put(head(look), top);
			put(arm(look), left);
			one.add(top, left);
			this.#heads.push(top);
			this.#arms.push(left);
			group.add(one);
		}
	}
	/** `talks` is the one who says something, and `calm` is for reduced motion. */
	step(time: number, car: Driving, talks: number | undefined, calm: boolean) {
		if (!this.group.visible) return;
		const [side, push] = calm ? [0, 0] : [clamp(car.side, -5, 5), clamp(car.push, -5, 5)];
		this.#heads.forEach((one, k) => {
			const t = calm ? 0 : time;
			const nods = talks === k && !calm ? Math.sin(time * 9) * 0.06 : 0;
			// To the window, to the other one, and to the front.
			const looks = (noise(t * 0.35, k * 17, 1, 91) - 0.5) * 1.7;
			one.rotation.set(nods - push * 0.02, talks === k ? 0 : looks, side * 0.035, 'YXZ');
		});
		this.#arms.forEach((one, k) => {
			const waves = talks === k ? 1 : 0;
			const now = one.rotation.x + (-1.9 * waves - one.rotation.x) * 0.08;
			one.rotation.set(now, 0, calm ? 0 : waves * Math.sin(time * 8) * 0.25);
		});
	}
	dispose() {
		this.group.traverse((one) => one instanceof Mesh && one.geometry.dispose());
		this.#paint.dispose();
	}
}
