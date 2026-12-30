/**
 * Elk (Alces alces, älg): a bull, a cow, or a calf, made of limbs that melt into one skin, on bones that walk. Drawn by us after photos: shoulders
 * higher than the rump, long pale legs, a long face with a hanging muzzle, and a bell below the chin. Looks along +z, and stands on y = 0.
 */
import {
	Bone,
	Color,
	Group,
	Matrix4,
	MeshLambertMaterial,
	Skeleton,
	SkinnedMesh,
	Vector3,
	type Bone as BoneType,
	type BufferGeometry
} from 'three';
import type { ElkForm, Game } from '../game';
import { clamp, hash, mix, noise, random, smooth, toward } from '../random';
import { Flesh, type Limb } from './solid';

const [BODY, NECK, HEAD] = [0, 1, 2];
/** Four bones a leg: from the shoulder or hip, from the elbow or stifle, from the knee or hock, and the foot. */
const legBone = (leg: number, k: number) => 3 + leg * 4 + k;
const BONES = 19;
/** Each leg's joints from the top down to the hoof, as [height, ahead]. Left front, right front, left hind, right hind. */
const FRONT = [
	[1.6, 0.4],
	[0.99, 0.4],
	[0.54, 0.465],
	[0.15, 0.46],
	[0.05, 0.54]
];
const HIND = [
	[1.34, -0.7],
	[0.98, -0.52],
	[0.63, -0.93],
	[0.15, -0.86],
	[0.05, -0.78]
];
const LEGS = [
	{ joints: FRONT, x: 0.165, hind: false },
	{ joints: FRONT, x: -0.165, hind: false },
	{ joints: HIND, x: 0.18, hind: true },
	{ joints: HIND, x: -0.18, hind: true }
];
const NECK_AT = [1.56, 0.62];
const HEAD_AT = [1.68, 1.17];

interface Build {
	/** Against a big bull. */
	size: number;
	/** How heavy its body is. */
	stout: number;
	hump: number;
	/** How long its face is. */
	face: number;
	bell: number;
	coat: string;
	back: string;
	antlers?: 'broad' | 'small';
}
const BUILDS: Record<ElkForm, Build> = {
	bull: {
		size: 1,
		stout: 1,
		hump: 1,
		face: 1.13,
		bell: 1,
		coat: '#33271f',
		back: '#75604b',
		antlers: 'broad'
	},
	young: {
		size: 0.95,
		stout: 0.95,
		hump: 0.85,
		face: 1.1,
		bell: 0.7,
		coat: '#3a2c22',
		back: '#7c664f',
		antlers: 'small'
	},
	shed: { size: 0.99, stout: 1, hump: 1, face: 1.13, bell: 0.9, coat: '#32271f', back: '#705c49' },
	cow: {
		size: 0.93,
		stout: 0.95,
		hump: 0.62,
		face: 1.08,
		bell: 0.35,
		coat: '#3f3025',
		back: '#857059'
	},
	calf: {
		size: 0.72,
		stout: 0.86,
		hump: 0.4,
		face: 0.88,
		bell: 0,
		coat: '#4a3829',
		back: '#87705a'
	}
};

function limbs({ stout, hump, face, bell }: Build): Limb[] {
	const all: Limb[] = [];
	const add = (
		bone: number,
		[ay, az]: number[],
		[by, bz]: number[],
		from: number,
		to: number,
		slim = 1,
		soft = 0.08,
		x = 0,
		bx = x
	) => all.push({ bone, a: [x, ay, az], b: [bx, by, bz], from, to, slim, soft });
	const w = stout;
	// The trunk: deep in the chest, lighter at the loin.
	add(BODY, [1.375, 0.42], [1.4, -0.5], 0.405 * w, 0.355 * w, 0.76, 0.1);
	add(BODY, [1.5 + 0.12 * hump, 0.36], [1.47, -0.22], 0.33, 0.28, 0.6, 0.16);
	add(BODY, [1.2, 0.62], [1.32, 0.3], 0.27 * w, 0.32 * w, 0.72, 0.14);
	add(BODY, [1.44, -0.62], [1.42, -0.82], 0.35 * w, 0.24 * w, 0.74, 0.12);
	add(BODY, [1.5, -1.02], [1.36, -1.08], 0.045, 0.03, 1, 0.04);
	// The neck goes nearly straight ahead, with a mane on it.
	add(NECK, [1.52, 0.62], [1.62, 1.12], 0.33 * w, 0.205, 0.62, 0.14);
	add(NECK, [1.72, 0.55], [1.72, 1.02], 0.19 * w, 0.13, 0.5, 0.12);
	// The head. Its face gets shorter in a calf.
	const at = (y: number, z: number) => [
		HEAD_AT[0] + (y - HEAD_AT[0]) * face,
		HEAD_AT[1] + (z - HEAD_AT[1]) * face
	];
	add(HEAD, at(1.68, 1.2), at(1.62, 1.36), 0.145, 0.13, 0.86, 0.07);
	add(HEAD, at(1.61, 1.38), at(1.36, 1.69), 0.122, 0.1, 0.78, 0.07);
	add(HEAD, at(1.36, 1.69), at(1.23, 1.79), 0.118, 0.112, 0.86, 0.07);
	add(HEAD, at(1.2, 1.79), at(1.16, 1.795), 0.092, 0.08, 1, 0.05);
	add(HEAD, at(1.5, 1.32), at(1.25, 1.64), 0.1, 0.055, 0.66, 0.06);
	add(HEAD, at(1.165, 1.7), at(1.14, 1.75), 0.045, 0.04, 1.05, 0.04);
	for (const side of [-1, 1]) {
		// Brows, and the wide nostrils.
		add(HEAD, at(1.66, 1.34), at(1.6, 1.42), 0.035, 0.03, 1, 0.05, side * 0.095);
		add(HEAD, at(1.24, 1.85), at(1.2, 1.86), 0.034, 0.03, 1, 0.04, side * 0.052);
	}
	if (bell)
		add(HEAD, [1.44, 1.32], [1.4 - 0.36 * bell, 1.27], 0.05 + 0.025 * bell, 0.022, 0.6, 0.05);
	LEGS.forEach(({ joints: [top, second, third, fourth, hoof], x, hind }, leg) => {
		const bone = (k: number) => legBone(leg, k);
		if (hind) {
			add(bone(0), [1.36, -0.72], second, 0.27 * w, 0.155 * w, 0.56, 0.1, x * 0.9, x * 1.05);
			add(bone(1), second, third, 0.135 * w, 0.056, 0.72, 0.06, x * 1.05, x);
			add(bone(2), [third[0] + 0.03, third[1] - 0.025], third, 0.045, 0.054, 0.9, 0.03, x);
			add(bone(2), third, fourth, 0.05, 0.041, 0.9, 0.03, x);
		} else {
			add(
				bone(0),
				[top[0] - 0.25, top[1] + 0.05],
				second,
				0.24 * w,
				0.125 * w,
				0.52,
				0.1,
				x * 1.1,
				x * 1.05
			);
			add(bone(1), second, third, 0.105 * w, 0.055, 0.76, 0.05, x * 1.05, x);
			add(bone(2), third, third, 0.061, 0.061, 0.9, 0.03, x);
			add(bone(2), third, fourth, 0.045, 0.04, 0.9, 0.03, x);
		}
		add(bone(3), fourth, fourth, 0.05, 0.05, 0.95, 0.02, x);
		// Two long toes.
		for (const toe of [-1, 1])
			add(
				bone(3),
				[fourth[0] - 0.02, fourth[1] + 0.01],
				[hoof[0], hoof[1] + 0.03],
				0.034,
				0.036,
				0.8,
				0.015,
				x + toe * 0.014,
				x + toe * 0.027
			);
	});
	return all;
}
/** Beams that go out sideways, a shovel, and points around it: one side, for x > 0. */
function antler(kind: 'broad' | 'small', side: number): Limb[] {
	const all: Limb[] = [];
	const add = (a: number[], b: number[], from: number, to: number, soft = 0.02) =>
		all.push({
			bone: HEAD,
			a: [a[0] * side, a[1], a[2]],
			b: [b[0] * side, b[1], b[2]],
			from,
			to,
			soft
		});
	if (kind === 'small') {
		add([0.08, 1.8, 1.24], [0.28, 1.84, 1.26], 0.026, 0.021);
		add([0.28, 1.84, 1.26], [0.42, 2.02, 1.22], 0.02, 0.008);
		add([0.26, 1.84, 1.26], [0.37, 1.93, 1.42], 0.018, 0.007);
		return all;
	}
	add([0.08, 1.79, 1.24], [0.3, 1.8, 1.27], 0.036, 0.031);
	add([0.3, 1.8, 1.27], [0.46, 1.86, 1.22], 0.031, 0.034, 0.05);
	// The shovel lies back and tips up, thin across.
	for (const [y, z, x] of [
		[2.02, 1.27, 0.66],
		[2.08, 1.13, 0.66],
		[2.06, 0.98, 0.6]
	])
		add([0.46, 1.87, 1.2], [x, y, z], 0.03, 0.024, 0.075);
	add([0.66, 2.02, 1.27], [0.6, 2.06, 0.98], 0.024, 0.022, 0.06);
	for (const [from, to] of [
		[
			[0.36, 1.81, 1.28],
			[0.44, 1.92, 1.55]
		],
		[
			[0.46, 1.86, 1.27],
			[0.66, 1.97, 1.5]
		],
		[
			[0.64, 2.02, 1.27],
			[0.85, 2.17, 1.38]
		],
		[
			[0.66, 2.06, 1.2],
			[0.87, 2.28, 1.23]
		],
		[
			[0.66, 2.08, 1.12],
			[0.83, 2.32, 1.08]
		],
		[
			[0.63, 2.07, 1.03],
			[0.75, 2.28, 0.93]
		],
		[
			[0.58, 2.05, 0.97],
			[0.62, 2.2, 0.8]
		]
	])
		add(from, to, 0.02, 0.0075, 0.025);
	return all;
}

const color = (hex: string) => new Color(hex);
function make(form: ElkForm): BufferGeometry {
	const build = BUILDS[form];
	const flesh = new Flesh();
	const next = random(form.length * 7 + form.charCodeAt(0));
	const [coat, back, belly, leg, hoof, muzzle, pale] = [
		color(build.coat),
		color(build.back),
		color('#211a16'),
		color(form === 'calf' ? '#4c4236' : '#524a40'),
		color('#17130f'),
		color('#6d5d4f'),
		color('#8d7f70')
	];
	const all = limbs(build);
	const tone = ([x, y, z]: number[], [, up]: number[]) => {
		const rough = noise(z * 10, y * 10 + x * 7, 1, 3) - 0.5;
		const made = belly.clone().lerp(coat, smooth(0.95, 1.4, y + rough * 0.12));
		if (z < 1.05) {
			made.lerp(back, smooth(1.45, 1.9, y + rough * 0.22) * 0.85);
			// Legs are pale gray from the knees down, and on the inside.
			const high = z < 0 ? 0.9 : 0.78;
			made.lerp(leg, smooth(high, high - 0.24, y + rough * 0.1));
			made.lerp(pale, smooth(-0.98, -1.06, z) * smooth(1.0, 1.2, y) * 0.55);
			made.lerp(hoof, smooth(0.12, 0.085, y));
		} else {
			const along = (z - 1.2) / build.face;
			made.lerp(back, 0.35 * smooth(1.6, 1.8, y));
			made.lerp(muzzle, smooth(0.36, 0.6, along) * 0.8);
			made.lerp(hoof, smooth(0.655, 0.69, along) * smooth(1.27, 1.22, y) * 0.8);
		}
		// Snow that fell on its back.
		if (up > 0.72 && y > 1.6 && z < 1)
			made.lerp(
				color('#aebccd'),
				0.55 * smooth(0.55, 0.8, noise(x * 9, z * 9, 1, 5)) * smooth(0.72, 0.95, up)
			);
		return made;
	};
	const strand = (
		p: number[],
		way: number[],
		long: number,
		wide: number,
		tint: Color,
		bones: number[],
		pulls: number[],
		normal: number[]
	) => {
		const turn = next() * 3.1;
		const [sx, sz] = [Math.cos(turn) * wide, Math.sin(turn) * wide];
		const a = flesh.corner([p[0] - sx, p[1], p[2] - sz], normal, tint, bones, pulls);
		const b = flesh.corner([p[0] + sx, p[1], p[2] + sz], normal, tint, bones, pulls);
		const c = flesh.corner(
			[p[0] + way[0] * long, p[1] + way[1] * long, p[2] + way[2] * long],
			normal,
			tint,
			bones,
			pulls
		);
		flesh.face(a, b, c);
	};
	flesh.add(all, BONES, 0.026, tone, (p, n, tint, bones, pulls) => {
		const [x, y, z] = p;
		const mane = z > -0.15 && z < 1.12 && y > 1.72 && Math.abs(x) < 0.13;
		const throat = z > 0.55 && z < 1.35 && y < 1.5 && y > 0.85 && n[1] < -0.2;
		const beard = z > 1.15 && z < 1.4 && y < 1.36 && Math.abs(x) < 0.08 && build.bell > 0;
		const rest = y > 0.95 && z < 1.05;
		const often = mane ? 0.9 : beard ? 0.95 : throat ? 0.7 : rest ? 0.2 : 0;
		if (next() > often) return;
		const long =
			(mane ? 0.075 + 0.05 * build.hump : beard ? 0.13 : throat ? 0.09 : 0.05) *
			mix(0.6, 1.2, next());
		const out = mane ? 0.75 : 0.35;
		const way = [
			n[0] * out + (next() - 0.5) * 0.25,
			beard || throat ? -0.9 : mane ? 0.35 : n[1] * out - 0.45,
			(beard ? 0 : -0.75) + (next() - 0.5) * 0.3
		];
		tint.multiplyScalar(mix(0.7, 1.25, next()));
		strand(p, way, long, 0.007, tint, bones, pulls, n);
	});
	const horn = color('#a08a68');
	const tip = color('#d2c4a4');
	if (build.antlers)
		for (const side of [-1, 1])
			flesh.add(antler(build.antlers, side), BONES, 0.0115, ([x, y]) =>
				horn.clone().lerp(tip, smooth(0.35, 0.85, Math.abs(x)) * 0.5 + smooth(2, 2.3, y) * 0.5)
			);
	else if (form === 'shed')
		// Where they were.
		for (const side of [-1, 1])
			flesh.add(
				[
					{
						bone: HEAD,
						a: [side * 0.08, 1.78, 1.24],
						b: [side * 0.12, 1.81, 1.24],
						from: 0.03,
						to: 0.027
					}
				],
				BONES,
				0.012,
				() => color('#6b5846')
			);
	// Ears: long leaves, pale inside.
	const ear = 0.27 * mix(1, build.face, 0.3);
	for (const side of [-1, 1]) {
		const root = new Vector3(side * 0.095, 1.765, 1.17);
		const tipAt = new Vector3(side * 0.62, 0.66, -0.3).normalize();
		const across = new Vector3(side * -0.42, 0.55, 0.62).cross(tipAt).normalize();
		const front = new Vector3().crossVectors(tipAt, across).normalize();
		if (front.z < 0) front.negate();
		for (const face of [1, -1]) {
			const rows: number[][] = [];
			for (let k = 0; k <= 6; k++) {
				const t = k / 6;
				const wide = 0.066 * Math.sin(Math.PI * Math.min(0.17 + t * 0.83, 1)) ** 0.8;
				rows.push(
					[-1, 0, 1].map((u) => {
						const p = root
							.clone()
							.addScaledVector(tipAt, t * ear)
							.addScaledVector(across, u * wide)
							.addScaledVector(
								front,
								(u ? 0.03 : 0) * Math.sin(Math.PI * t) - (face < 0 ? 0.008 : 0)
							);
						const n = front.clone().multiplyScalar(face);
						const tint = face > 0 && !u ? pale.clone() : coat.clone().lerp(back, 0.4);
						return flesh.corner(p.toArray(), n.toArray(), tint, [HEAD], [1]);
					})
				);
			}
			for (let k = 0; k < 6; k++)
				for (let u = 0; u < 2; u++) {
					const [a, b, c, d] = [rows[k][u], rows[k][u + 1], rows[k + 1][u + 1], rows[k + 1][u]];
					flesh.face(a, b, c, a, c, d);
				}
		}
		// Eyes: dark, at the sides of the head.
		const eye = eyeAt(build, side);
		flesh.add([{ bone: HEAD, a: eye, b: eye, from: 0.026, to: 0.026 }], BONES, 0.013, (_, [, up]) =>
			color(up > 0.55 ? '#8c98a8' : '#050404')
		);
	}
	return flesh.done();
}
const eyeAt = ({ face }: Build, side: number): [number, number, number] => [
	side * 0.112,
	HEAD_AT[0] + (1.605 - HEAD_AT[0]) * face,
	HEAD_AT[1] + (1.4 - HEAD_AT[1]) * face
];

/** Fur: fine streaks along the body, and hair at the edge that catches the light. */
export function fur() {
	const material = new MeshLambertMaterial({ vertexColors: true, side: 2 });
	material.onBeforeCompile = (shader) => {
		shader.vertexShader = shader.vertexShader
			.replace('#include <common>', '#include <common>\nvarying vec3 rest;')
			.replace('#include <begin_vertex>', '#include <begin_vertex>\nrest = position;');
		shader.fragmentShader = shader.fragmentShader
			.replace(
				'#include <common>',
				`#include <common>
				varying vec3 rest;
				float tuft(vec3 at) {
					vec3 cell = floor(at), in1 = fract(at);
					in1 = in1 * in1 * (3.0 - 2.0 * in1);
					vec4 n = vec4(dot(cell, vec3(1.0, 57.0, 113.0))) + vec4(0.0, 1.0, 57.0, 58.0);
					vec4 a = fract(sin(n) * 43758.5453), b = fract(sin(n + 113.0) * 43758.5453);
					vec4 m = mix(a, b, in1.z);
					vec2 q = mix(m.xz, m.yw, in1.x);
					return mix(q.x, q.y, in1.y);
				}`
			)
			.replace(
				'#include <color_fragment>',
				`#include <color_fragment>
				float hair = tuft(rest * vec3(150.0, 95.0, 26.0)) * 0.6 + tuft(rest * vec3(60.0, 38.0, 11.0)) * 0.4;
				diffuseColor.rgb *= 0.55 + 0.95 * hair;`
			)
			.replace(
				'#include <opaque_fragment>',
				`float rim = 1.0 - abs(dot(normalize(vViewPosition), normal));
				outgoingLight *= 1.0 + 0.9 * rim * rim * rim;
				#include <opaque_fragment>`
			);
	};
	return material;
}

/** How a leg stands, as angles: 0 is straight down, more is backward. */
const angle = (from: number[], to: number[]) => Math.atan2(from[1] - to[1], from[0] - to[0]);
const span = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const MOLD = [FRONT, HIND].map((j) => ({
	angles: [0, 1, 2, 3].map((k) => angle(j[k], j[k + 1])),
	whole: angle(j[0], j[3]),
	long: [span(j[0], j[1]), span(j[1], j[2]), span(j[2], j[3])]
}));
const corner = (a: number, b: number, c: number) =>
	Math.acos(clamp((a * a + b * b - c * c) / (2 * a * b), -1, 1));

/** Walking, all four feet land one by one. Trotting, they go in pairs across. */
const WALK = { stride: 1.55, ground: 0.63, lift: 0.17, phases: [0.25, 0.75, 0, 0.5] };
const TROT = { stride: 2.5, ground: 0.42, lift: 0.3, phases: [0, 0.5, 0.5, 0] };

export class Elk {
	readonly root = new Group();
	readonly #build: Build;
	readonly #bones: BoneType[] = [];
	readonly #skeleton: Skeleton;
	readonly #seed: number;
	/** Strides so far, how much it walks and trots, how high its head is, and where it looks. */
	#phase = 0;
	#moves = 0;
	#trots = 0;
	#head = 0;
	#yaw = 0;
	#last?: number;

	constructor(
		form: ElkForm,
		look: number,
		geometry: BufferGeometry,
		material: MeshLambertMaterial
	) {
		this.#build = BUILDS[form];
		this.#seed = look * 100;
		const heads: [number, number, number][] = [
			[0, 0, 0],
			[0, ...NECK_AT] as never,
			[0, ...HEAD_AT] as never
		];
		const places = [...heads];
		const parents = [-1, BODY, NECK];
		LEGS.forEach(({ joints, x }, leg) => {
			for (let k = 0; k < 4; k++) {
				places.push([x, joints[k][0], joints[k][1]]);
				parents.push(k ? legBone(leg, k - 1) : BODY);
			}
		});
		places.forEach(([x, y, z], k) => {
			const bone = new Bone();
			const [px, py, pz] = places[parents[k]] ?? [0, 0, 0];
			bone.position.set(x - px, y - py, z - pz);
			this.#bones.push(bone);
			this.#bones[parents[k]]?.add(bone);
		});
		const mesh = new SkinnedMesh(geometry, material);
		mesh.add(this.#bones[0]);
		this.#skeleton = new Skeleton(
			this.#bones,
			places.map(([x, y, z]) => new Matrix4().makeTranslation(-x, -y, -z))
		);
		mesh.bind(this.#skeleton, new Matrix4());
		// Its box doesn't follow its bones.
		mesh.frustumCulled = false;
		this.root.add(mesh);
		this.root.scale.setScalar(this.#build.size * mix(0.96, 1.04, hash(look * 1000, 3)));
	}
	/** Where its eyes are, in its own meters. */
	eyes(side: number) {
		const [x, y, z] = eyeAt(this.#build, side);
		return new Vector3(x + side * 0.02, y - HEAD_AT[0], z - HEAD_AT[1]);
	}
	get head() {
		return this.#bones[HEAD];
	}
	/** `speed` in m/s, `yaw` is where it looks, against where it goes. `alert`: it has seen the car. */
	step(time: number, speed: number, yaw: number, alert: boolean) {
		const dt = clamp(time - (this.#last ?? time), 0, 0.1);
		const first = this.#last === undefined;
		this.#last = time;
		const size = this.root.scale.x;
		const pace = speed / size;
		const ease = (now: number, goal: number, rate: number) =>
			first ? goal : toward(now, goal, dt * rate);
		this.#moves = ease(this.#moves, Math.min(pace / 0.7, 1), 2.4);
		this.#trots = ease(this.#trots, smooth(2, 2.7, pace), 2);
		const trots = this.#trots;
		const stride = mix(WALK.stride, TROT.stride, trots);
		this.#phase += (pace * dt) / stride;
		const idle = time * 0.6 + this.#seed;
		const grazes = !alert && this.#moves < 0.2;
		this.#head +=
			((grazes ? -1 : alert && this.#moves < 0.5 ? 1 : 0.15) - this.#head) *
			(first ? 1 : 1 - Math.exp(-dt * 3));
		this.#yaw +=
			(clamp(alert ? yaw : 0.3 * Math.sin(idle * 0.4), -1.5, 1.5) - this.#yaw) *
			(first ? 1 : 1 - Math.exp(-dt * 3.5));

		const moves = this.#moves;
		const turns = this.#phase * Math.PI * 2;
		const bob =
			moves * (mix(0.012, 0.035, trots) * Math.cos(turns * 2 + 0.6) - 0.02 - 0.015 * trots);
		const roll = moves * mix(0.018, 0.008, trots) * Math.sin(turns);
		const bones = this.#bones;
		bones[BODY].position.y = bob + 0.004 * Math.sin(idle * 2.4);
		bones[BODY].rotation.z = roll;
		// Raised, level, or down at a bush.
		const up = this.#head;
		const nod = moves * 0.045 * Math.sin(turns * 2 + 1);
		bones[NECK].rotation.set((up > 0 ? -0.42 * up : -0.55 * up) + nod, this.#yaw * 0.42, 0, 'YXZ');
		bones[HEAD].rotation.set(
			(up > 0 ? 0.16 * up : -0.12 * up) - nod * 0.7 + (grazes ? 0.05 * Math.sin(idle * 5) : 0),
			this.#yaw * 0.58,
			0,
			'YXZ'
		);
		LEGS.forEach(({ joints, hind }, leg) => {
			const mold = MOLD[hind ? 1 : 0];
			const place = (gait: typeof WALK) => {
				const at = (((this.#phase + gait.phases[leg]) % 1) + 1) % 1;
				const reach = gait.stride * gait.ground;
				if (at < gait.ground)
					return {
						z: reach * (0.5 - at / gait.ground),
						y: 0,
						fold: 0.5 * smooth(gait.ground * 0.8, gait.ground, at)
					};
				const t = (at - gait.ground) / (1 - gait.ground);
				return {
					z: reach * (smooth(0, 1, t) - 0.5),
					y: gait.lift * Math.sin(Math.PI * t ** 0.8),
					fold: mix(0.5, 0, smooth(0.55, 1, t)) + 0.9 * Math.sin(Math.PI * Math.min(t * 1.3, 1))
				};
			};
			const [a, b] = [place(WALK), place(TROT)];
			const z = moves * mix(a.z, b.z, trots);
			const y = moves * mix(a.y, b.y, trots);
			const fold = moves * mix(a.fold, b.fold, trots);
			const foot = [joints[3][0] + y + 0.05 * Math.min(fold, 0.5) - bob, joints[3][1] + z];
			// The shoulder and the hip swing along, and the two bones below reach the foot.
			const top = (hind ? 0.55 : 0.78) * (angle(joints[0], foot) - mold.whole);
			const now0 = mold.angles[0] + top;
			const knee = [
				joints[0][0] - Math.cos(now0) * mold.long[0],
				joints[0][1] - Math.sin(now0) * mold.long[0]
			];
			const [, l1, l2] = mold.long;
			const far = clamp(span(knee, foot), Math.abs(l1 - l2) + 0.01, l1 + l2 - 0.001);
			const line = angle(knee, foot);
			const way = hind ? 1 : -1;
			const one = line + way * corner(l1, far, l2) - mold.angles[1];
			const two = line - way * corner(l2, far, l1) - mold.angles[2];
			const bone = (k: number) => bones[legBone(leg, k)];
			bone(0).rotation.x = top;
			bone(1).rotation.x = one - top;
			bone(2).rotation.x = two - one;
			bone(3).rotation.x = fold - two;
		});
	}
	dispose() {
		this.#skeleton.dispose();
	}
}
export { make as elkShape };

/** How bright an eye shines back into the headlights: 0 to 1. */
export function shines(game: Game, thing: { box: { x: number; z: number } }, lit: boolean) {
	const { x, z, heading } = game.car;
	const [dx, dz] = [thing.box.x - x, thing.box.z - z];
	const far = Math.hypot(dx, dz);
	const ahead = (dx * Math.sin(heading) + dz * Math.cos(heading)) / Math.max(far, 0.1);
	return lit ? smooth(0.93, 0.985, ahead) * smooth(150, 90, far) * smooth(4, 12, far) : 0;
}
