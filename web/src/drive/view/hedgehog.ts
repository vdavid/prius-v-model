/**
 * A European hedgehog (Erinaceus europaeus, igelkott), drawn by us: a coat of banded spines over a brown furry skirt, a pale pointed face with a
 * dark mask, a wet nose, and short dark legs. As it curls up, its coat closes around it. About 25 cm long, before `SIZE`. Looks along +z, and stands on y = 0.
 * And what else punctures tires: nails and a broken plank.
 */
import {
	BufferAttribute,
	BufferGeometry,
	Color,
	CylinderGeometry,
	DoubleSide,
	Group,
	Mesh,
	MeshLambertMaterial,
	ShaderChunk,
	SphereGeometry,
	Vector3
} from 'three';
import { clamp, mix, noise, random, smooth, toward } from '../random';
import { SLOWS, type Doing, type Spike } from '../punctures';
import { skin, type Limb } from './solid';
import { box, merge, paint } from './shapes';

/** Half its coat's width, its height above the coat's middle, and half its length, on its feet. And a ball's radius. */
const [WIDE, HIGH, LONG, BALL] = [0.074, 0.068, 0.118, 0.079];
/** How high the coat's middle is, on its feet. */
const MIDDLE = 0.062;
const SPINES = 1900;
/** Against a usual one. */
const SIZE = 1.32;
const [ROOT, PALE, BAND, TIP] = ['#4a3a2a', '#b9a37c', '#33261c', '#e2d5b6'].map(
	(one) => new Color(one)
);
const [FUR, FACE, MASK, FOOT] = ['#6d5842', '#a88f6c', '#463528', '#2e241d'].map(
	(one) => new Color(one)
);

/** A place on the coat, by how far around and how far down it is, 0 to 1: on its feet, and as a ball. With the way out of it. */
function coatAt(around: number, down: number) {
	const place = (most: number, size: number[], middle: number) => {
		const up = down * most;
		const out = [
			Math.sin(up) * Math.sin(around),
			Math.cos(up),
			Math.sin(up) * Math.cos(around)
		] as const;
		const way = new Vector3(out[0] / size[0], out[1] / size[1], out[2] / size[2]).normalize();
		return {
			at: new Vector3(out[0] * size[0], middle + out[1] * size[1], out[2] * size[2]),
			way
		};
	};
	const calm = place(1.72 - 0.24 * Math.cos(around), [WIDE, HIGH, LONG], 0);
	return { calm, ball: place(Math.PI * 0.985, [BALL, BALL, BALL], 0) };
}
/** The coat with both its shapes: `morph` 0 is on its feet, 1 is a ball. */
function coat() {
	const next = random(77);
	const at: number[] = [];
	const normal: number[] = [];
	const color: number[] = [];
	const ball: number[] = [];
	const ballNormal: number[] = [];
	const index: number[] = [];
	const corner = (a: Vector3, na: Vector3, b: Vector3, nb: Vector3, tint: Color) => {
		at.push(...a.toArray());
		normal.push(...na.toArray());
		ball.push(...b.toArray());
		ballNormal.push(...nb.toArray());
		color.push(tint.r, tint.g, tint.b);
		return at.length / 3 - 1;
	};
	// The hide below the spines, which one sees between them.
	const [rings, sides] = [9, 18];
	for (let i = 0; i <= rings; i++)
		for (let j = 0; j <= sides; j++) {
			const { calm, ball: round } = coatAt((j / sides) * Math.PI * 2, i / rings);
			const n = corner(calm.at, calm.way, round.at, round.way, BAND);
			if (i < rings && j < sides)
				index.push(n, n + sides + 1, n + 1, n + 1, n + sides + 1, n + sides + 2);
		}
	for (let k = 0; k < SPINES; k++) {
		const around = k * 2.39996;
		const down = Math.acos(1 - 1.985 * ((k + 0.5) / SPINES)) / Math.PI;
		const { calm, ball: round } = coatAt(around, down * 1.06);
		const wild = new Vector3(next() - 0.5, next() - 0.5, next() - 0.5);
		// They lie back, and all stand up once it's a ball.
		const lies = calm.way
			.clone()
			.multiplyScalar(0.75)
			.add(new Vector3(0, 0.15, -0.75))
			.addScaledVector(wild, 0.7)
			.normalize();
		const stands = round.way.clone().addScaledVector(wild, 0.75).normalize();
		const long = 0.021 * mix(0.8, 1.2, next());
		const turn = new Vector3(next() - 0.5, next() - 0.5, next() - 0.5);
		const across = (way: Vector3) => turn.clone().cross(way).normalize().multiplyScalar(0.00125);
		const [ca, ba] = [across(lies), across(stands)];
		const light = mix(0.8, 1.15, next());
		const rows = (
			[
				[0, 1, ROOT],
				[0.35, 1, PALE],
				[0.62, 0.95, BAND],
				[0.84, 0.7, TIP]
			] as const
		).map(([t, wide, tint]) =>
			[-1, 1].map((side) =>
				corner(
					calm.at
						.clone()
						.addScaledVector(lies, t * long)
						.addScaledVector(ca, side * wide),
					calm.way,
					round.at
						.clone()
						.addScaledVector(stands, t * long)
						.addScaledVector(ba, side * wide),
					round.way,
					tint.clone().multiplyScalar(light)
				)
			)
		);
		const tip = corner(
			calm.at.clone().addScaledVector(lies, long),
			calm.way,
			round.at.clone().addScaledVector(stands, long),
			round.way,
			TIP
		);
		for (let r = 0; r < 3; r++) {
			const [[a, b], [c, d]] = [rows[r], rows[r + 1]];
			index.push(a, b, c, c, b, d);
		}
		index.push(rows[3][0], rows[3][1], tip);
	}
	const geometry = new BufferGeometry();
	const set = (from: number[]) => new BufferAttribute(new Float32Array(from), 3);
	geometry.setAttribute('position', set(at));
	geometry.setAttribute('normal', set(normal));
	geometry.setAttribute('color', set(color));
	geometry.morphAttributes.position = [set(ball)];
	geometry.morphAttributes.normal = [set(ballNormal)];
	geometry.setIndex(index);
	return geometry;
}

/** Limbs as one smooth skin, with a color at each corner, and coarse fur on it: how often a corner has a hair, and how long it is, in m. */
function flesh(
	limbs: Limb[],
	size: number,
	tone: (x: number, y: number, z: number) => Color,
	fur: (x: number, y: number, z: number) => [often: number, long: number]
) {
	const { at, normal, index } = skin(limbs, size);
	const next = random(limbs.length);
	const color: number[] = [];
	const corners = at.length;
	for (let k = 0; k < corners; k += 3) {
		const [x, y, z] = at.slice(k, k + 3);
		const tint = tone(x, y, z).multiplyScalar(0.72 + 0.6 * noise(x * 900 + y * 500, z * 260, 1, 7));
		color.push(tint.r, tint.g, tint.b);
	}
	for (let k = 0; k < corners; k += 3) {
		const place = new Vector3().fromArray(at, k);
		const out = new Vector3().fromArray(normal, k);
		const tint = new Color().fromArray(color, k);
		const [often, long] = fur(place.x, place.y, place.z);
		for (let many = often; many > next(); many--) {
			// It hangs back and down.
			const way = new Vector3(next() - 0.5, next() * 0.5 - 0.85, next() * 0.5 - 0.95)
				.normalize()
				.addScaledVector(out, 0.55)
				.normalize();
			const from = place
				.clone()
				.add(new Vector3(next() - 0.5, next() - 0.5, next() - 0.5).multiplyScalar(size));
			const wide = new Vector3().crossVectors(way, out).normalize().multiplyScalar(0.0011);
			const n = at.length / 3;
			at.push(
				...from.clone().add(wide).toArray(),
				...from.clone().sub(wide).toArray(),
				...from.addScaledVector(way, long * mix(0.7, 1.2, next())).toArray()
			);
			const one = tint.clone().multiplyScalar(mix(0.75, 1.5, next()));
			for (let c = 0; c < 3; c++) {
				normal.push(...out.toArray());
				color.push(one.r, one.g, one.b);
			}
			index.push(n, n + 1, n + 2);
		}
	}
	const geometry = new BufferGeometry();
	const set = (name: string, from: number[]) =>
		geometry.setAttribute(name, new BufferAttribute(new Float32Array(from), 3));
	set('position', at);
	set('normal', normal);
	set('color', color);
	geometry.setIndex(index);
	return geometry;
}
const limb = (a: Limb['a'], b: Limb['b'], from: number, to: number, soft = 0.012): Limb => ({
	bone: 0,
	a,
	b,
	from,
	to,
	soft
});
/** Its fur skirt and belly, around the same middle as the coat. */
const belly = () =>
	flesh(
		[
			limb([0, -0.016, 0.05], [0, -0.016, -0.066], 0.052, 0.054, 0.02),
			limb([0, -0.006, 0.072], [0, -0.008, 0.09], 0.044, 0.034, 0.02),
			limb([0.03, -0.024, 0.045], [0.034, -0.024, -0.06], 0.036, 0.038, 0.02),
			limb([-0.03, -0.024, 0.045], [-0.034, -0.024, -0.06], 0.036, 0.038, 0.02)
		],
		0.007,
		(_, y) => FUR.clone().lerp(MASK, smooth(-0.045, -0.07, y) * 0.6),
		(_, y) => [y > 0.02 ? 0 : 1.6, 0.017]
	);
/** Its head, around the neck. */
function head() {
	const nose = new Vector3(0, -0.013, 0.083);
	const parts = [
		flesh(
			[
				limb([0, 0, 0], [0, -0.001, 0.026], 0.035, 0.03),
				limb([0, -0.004, 0.026], [0, -0.012, 0.072], 0.026, 0.0085, 0.02),
				limb([0.016, -0.012, 0.012], [0.011, -0.015, 0.032], 0.017, 0.012),
				limb([-0.016, -0.012, 0.012], [-0.011, -0.015, 0.032], 0.017, 0.012),
				limb([0, -0.021, 0.03], [0, -0.02, 0.055], 0.013, 0.007)
			],
			0.0042,
			(x, y, z) => {
				// The mask goes from the eyes down the snout, between a pale forehead and pale cheeks.
				const dark =
					smooth(0.034, 0.05, z) * smooth(0.021, 0.013, Math.abs(x)) * smooth(-0.02, -0.01, y);
				return FACE.clone().lerp(MASK, 0.85 * dark);
			},
			(_, __, z) => [z < 0.05 ? 0.75 : 0.2, mix(0.012, 0.004, smooth(0, 0.05, z))]
		),
		ball(nose.toArray(), 0.0072, '#0c0a0a', [1, 0.85, 0.85])
	];
	for (const side of [-1, 1]) {
		parts.push(ball([side * 0.0226, 0.0072, 0.0432], 0.007, '#070606'));
		// A bit of sky in each eye.
		parts.push(ball([side * 0.0268, 0.0112, 0.0474], 0.0015, '#dfe8f2'));
		parts.push(ball([side * 0.0265, 0.021, 0.0135], 0.0118, '#7d664c', [0.85, 1, 0.42]));
		parts.push(ball([side * 0.0268, 0.0208, 0.0175], 0.0078, '#4d3a2c', [0.8, 1, 0.3]));
	}
	return merge(parts.map((one) => (one.index ? one.toNonIndexed() : one)));
}
function ball(at: number[], size: number, tint: string, by = [1, 1, 1]) {
	const made = new SphereGeometry(size, 12, 9);
	made.scale(by[0], by[1], by[2]).translate(at[0], at[1], at[2]);
	made.deleteAttribute('uv');
	const { r, g, b } = new Color(tint);
	const count = made.getAttribute('position').count;
	made.setAttribute(
		'color',
		new BufferAttribute(
			new Float32Array(count * 3).map((_, k) => [r, g, b][k % 3]),
			3
		)
	);
	return made;
}
/** One leg from its hip, with a flat foot. */
const leg = () =>
	merge([
		paint(
			new CylinderGeometry(0.0125, 0.0085, 0.036, 8).translate(0, -0.016, 0),
			`#${FOOT.getHexString()}`
		),
		paint(
			new SphereGeometry(0.0125, 8, 6).scale(0.85, 0.42, 1.35).translate(0, -0.034, 0.006),
			'#3a2d24'
		)
	]);
/** A lid that comes down from the inside, for one who's offended. */
const lid = () =>
	paint(
		new SphereGeometry(0.0079, 10, 5, 0, Math.PI * 2, 0, Math.PI / 2),
		`#${FACE.getHexString()}`
	);

/** Hairs and spines are flat, and get the light of the skin below them from both their sides. */
function hide() {
	const material = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
	material.onBeforeCompile = (shader) => {
		shader.fragmentShader = shader.fragmentShader.replace(
			'#include <normal_fragment_begin>',
			ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0')
		);
	};
	return material;
}
export interface HedgehogParts {
	coat: BufferGeometry;
	belly: BufferGeometry;
	head: BufferGeometry;
	leg: BufferGeometry;
	lid: BufferGeometry;
	hide: MeshLambertMaterial;
}
/** Shared by all of them. */
export const hedgehogParts = (): HedgehogParts => ({
	coat: coat(),
	belly: belly(),
	head: head(),
	leg: leg(),
	lid: lid(),
	hide: hide()
});

/** Where its legs hang on the body: left front, right front, left hind, right hind. */
const HIPS = [
	[0.034, 0.055],
	[-0.034, 0.055],
	[0.038, -0.058],
	[-0.038, -0.058]
];
export class Hedgehog {
	readonly root = new Group();
	readonly head = new Group();
	/** All of it that rolls. */
	readonly #body = new Group();
	readonly #coat: Mesh;
	readonly #belly: Mesh;
	readonly #legs: Mesh[];
	readonly #lids: Mesh[];
	#steps = 0;
	#sniffs = 0;
	#sulks = 0;
	#yaw = 0;
	#last?: number;

	constructor({ coat, belly, head, leg, lid, hide }: HedgehogParts, look: number) {
		this.#coat = new Mesh(coat, hide);
		this.#belly = new Mesh(belly, hide);
		this.#legs = HIPS.map(() => new Mesh(leg, hide));
		this.#lids = [-1, 1].map((side) => {
			const mesh = new Mesh(lid, hide);
			mesh.position.set(side * 0.0226, 0.0072, 0.0432);
			mesh.rotation.z = side * -0.5;
			return mesh;
		});
		this.head.add(new Mesh(head, hide), ...this.#lids);
		this.#body.add(this.#coat, this.#belly, this.head, ...this.#legs);
		this.root.add(this.#body);
		// Well fed ones, a third larger than real, so that one sees them in time.
		this.root.scale.setScalar(SIZE * mix(0.95, 1.08, look));
	}
	/** `yaw` is where the car is, against where it looks. */
	step(one: Spike, time: number, yaw: number) {
		const dt = clamp(time - (this.#last ?? time), 0, 0.1);
		this.#last = time;
		const { curl, doing, since, look } = one;
		const ease = (now: number, on: boolean, rate = 3) => toward(now, Number(on), dt * rate);
		const is = (...all: Doing[]) => all.includes(doing) && curl < 0.4;
		this.#sniffs = ease(this.#sniffs, is('sniffs'));
		this.#sulks = ease(this.#sulks, is('sulks', 'leaves'), 2);
		const calm = 1 - smooth(0, 0.7, curl);
		this.#steps += (one.pace * dt) / 0.085;
		const turns = this.#steps * Math.PI * 2;
		const goes = Math.min(one.pace / 0.2, 1) * calm;
		// Breathing, quicker as a frightened ball.
		const breath = 1 + 0.012 * Math.sin(time * mix(4, 9, curl) + look * 9);
		const body = this.#body;
		body.position.y = mix(MIDDLE + 0.012, BALL, curl) + goes * 0.002 * Math.sin(turns * 2);
		// A ball rolls the way it goes, whichever way it looked.
		body.rotation.set(0, 0, goes * 0.05 * Math.sin(turns));
		if (doing === 'rolls') {
			const { s, d } = one.rolled;
			const [cos, sin] = [Math.cos(one.turn), Math.sin(one.turn)];
			const far = Math.hypot(s, d);
			// It rolls a whole number of times, since it comes to rest on its feet.
			const all = far + (one.shove.s ** 2 + one.shove.d ** 2) / 2 / SLOWS;
			const times = Math.max(Math.round(all / BALL / SIZE / Math.PI / 2), 1);
			const [x, z] = [d * cos - s * sin, s * cos + d * sin];
			if (far) axis.set(z, 0, -x).normalize();
			body.quaternion.setFromAxisAngle(axis, (far / all) * times * Math.PI * 2);
		}
		this.#coat.morphTargetInfluences![0] = smooth(0, 1, curl);
		this.#coat.scale.setScalar(breath);
		// Everything soft goes inside.
		this.#belly.scale.setScalar(mix(0.55, 1, calm));
		this.#legs.forEach((mesh, k) => {
			const swing = Math.sin(turns + (k === 0 || k === 3 ? 0 : Math.PI));
			const [x, z] = HIPS[k];
			const lift = Math.max(0, Math.cos(turns + (k === 0 || k === 3 ? 0 : Math.PI)));
			mesh.position.set(x * calm, mix(-0.01, -0.036 + 0.005 * goes * lift, calm), z * calm);
			mesh.rotation.x = -swing * 0.55 * goes;
			mesh.visible = calm > 0.05;
		});
		const { head } = this;
		const sniff = this.#sniffs;
		const sulk = this.#sulks;
		const looks =
			doing === 'sulks' ? clamp(yaw, -0.7, 0.7) : sniff * 0.5 * Math.sin(time * 0.9 + look * 20);
		this.#yaw += (looks - this.#yaw) * (1 - Math.exp(-dt * 5));
		// Somebody offended shakes its head, twice.
		const shakes =
			doing === 'sulks' && since > 1.6 && since < 3.1 ? 0.28 * Math.sin((since - 1.6) * 13) : 0;
		head.position.set(
			0,
			mix(-0.01, -0.006 + sulk * 0.01, calm),
			mix(0.02, 0.094, calm) + goes * 0.002 * Math.sin(turns * 2 + 1)
		);
		head.rotation.set(
			mix(1.2, 0.12, calm) +
				sniff * (0.2 + 0.05 * Math.sin(time * 17) + 0.18 * Math.sin(time * 1.3 + look * 7)) -
				sulk * 0.24,
			this.#yaw + shakes,
			0,
			'YXZ'
		);
		head.scale.setScalar(mix(0.45, 1, calm));
		head.visible = calm > 0.03;
		this.#lids.forEach((mesh) => mesh.scale.set(1.25, mix(0.05, 1.3, sulk), 1.25));
		for (const mesh of this.#lids) mesh.visible = sulk > 0.05;
	}
}
const axis = new Vector3();

/** Some nails and a box they fell out of, larger than real ones, so that one can see them in time. */
export function nails() {
	const next = random(5);
	const parts = [
		box([0.22, 0.1, 0.16], [0.12, 0.05, 0.16], '#8a6a42'),
		box([0.2, 0.02, 0.14], [0.12, 0.1, 0.16], '#2b2119'),
		box([0.16, 0.05, 0.005], [0.12, 0.05, 0.078], '#c9c2b0')
	];
	for (let k = 0; k < 34; k++) {
		const [x, z] = [(next() - 0.5) * 0.62, (next() - 0.55) * 0.8];
		const [turn, tips] = [next() * 6.28, next() < 0.35 ? 0.9 : 1.5];
		const shape = merge([
			paint(new CylinderGeometry(0.0035, 0.0022, 0.1, 5), '#aab3bb'),
			paint(new CylinderGeometry(0.009, 0.009, 0.003, 7).translate(0, 0.05, 0), '#c9d1d8')
		]);
		parts.push(
			shape
				.rotateX(tips)
				.rotateY(turn)
				.translate(x, tips < 1 ? 0.035 : 0.008, z)
		);
	}
	return merge(parts);
}
/** One that broke off a barrier, with its nails up. */
export function plank() {
	const parts = [
		box([0.13, 0.028, 0.86], [0, 0.03, 0], '#b08a5a'),
		box([0.132, 0.03, 0.16], [0, 0.03, 0.2], '#b3261c'),
		box([0.132, 0.03, 0.16], [0, 0.03, -0.16], '#e8e4da'),
		box([0.05, 0.022, 0.12], [0.03, 0.03, 0.46], '#c79f6b'),
		box([0.03, 0.02, 0.1], [-0.04, 0.028, -0.46], '#c79f6b')
	];
	for (const [x, z] of [
		[0.03, 0.32],
		[-0.03, 0.3],
		[0.02, -0.02],
		[-0.03, -0.3],
		[0.035, -0.33]
	])
		parts.push(
			paint(new CylinderGeometry(0.0012, 0.004, 0.075, 5).translate(x, 0.08, z), '#c3ccd4')
		);
	return merge(parts);
}
