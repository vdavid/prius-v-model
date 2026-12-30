/** What else is on the road: others' cars, a parked truck, roadworks, elk, and Swedish signs. */
import {
	AdditiveBlending,
	CapsuleGeometry,
	Color,
	CylinderGeometry,
	DoubleSide,
	Group,
	IcosahedronGeometry,
	Mesh,
	MeshBasicMaterial,
	MeshLambertMaterial,
	MeshStandardMaterial,
	PlaneGeometry,
	SphereGeometry,
	Sprite,
	SpriteMaterial,
	type Object3D,
	type Texture,
	type Vector3
} from 'three';
import type { Game, Sign, SignKind, Thing } from '../game';
import { height } from '../land';
import { box, faces, merge, paint, picture, spot } from './shapes';

// ---------------------------------------------------------------- Cars

/** A slice across a car: how far ahead, its lower edge, where the windows begin, the top, half its width, and half the roof's. */
type Slice = [z: number, low: number, belt: number, top: number, wide: number, roof: number];
const ESTATE: Slice[] = [
	[2.32, 0.36, 0.6, 0.6, 0.74, 0.7],
	[2.18, 0.22, 0.8, 0.8, 0.87, 0.78],
	[1.05, 0.2, 0.98, 0.98, 0.9, 0.76],
	[0.25, 0.2, 0.99, 1.44, 0.9, 0.61],
	[-1.55, 0.2, 1.01, 1.47, 0.9, 0.61],
	[-2.2, 0.22, 1.02, 1.08, 0.88, 0.74],
	[-2.32, 0.36, 0.98, 0.98, 0.8, 0.7]
];
/** An old one with a bed, as teenagers drive them. */
const PICKUP: Slice[] = [
	[2.3, 0.38, 0.72, 0.72, 0.8, 0.76],
	[2.2, 0.24, 0.92, 0.92, 0.86, 0.8],
	[0.95, 0.24, 1, 1, 0.87, 0.76],
	[0.45, 0.24, 1, 1.46, 0.87, 0.66],
	[-0.5, 0.24, 1, 1.46, 0.87, 0.66],
	[-0.62, 0.24, 1, 1.0, 0.87, 0.82],
	[-2.3, 0.3, 0.98, 0.98, 0.86, 0.82]
];
/** Its painted skin, and its glass. */
function hull(slices: Slice[]) {
	const skin: number[][][] = [];
	const glass: number[][][] = [];
	for (let k = 0; k < slices.length - 1; k++) {
		const [a, b] = [slices[k], slices[k + 1]];
		const slopes = Math.abs(a[3] - b[3]) > 0.2;
		for (const side of [1, -1]) {
			const quad = (...corners: number[][]) => (side < 0 ? corners.reverse() : corners);
			const [pa, pb] = [a, b].map(([z, low, belt, top, wide, roof]) => ({
				low: [side * wide * 0.94, low, z],
				bulge: [side * wide, low + (belt - low) * 0.55, z],
				belt: [side * wide * 0.97, belt, z],
				top: [side * roof, top, z],
				middle: [0, top + 0.02, z]
			}));
			skin.push(
				quad(pa.low, pb.low, pb.bulge, pa.bulge),
				quad(pa.bulge, pb.bulge, pb.belt, pa.belt)
			);
			if (a[3] - a[2] > 0.02 || b[3] - b[2] > 0.02)
				glass.push(quad(pa.belt, pb.belt, pb.top, pa.top));
			else skin.push(quad(pa.belt, pb.belt, pb.top, pa.top));
			(slopes ? glass : skin).push(quad(pa.top, pb.top, pb.middle, pa.middle));
		}
	}
	const cap = ([z, low, belt, top, wide, roof]: Slice, front: boolean) => {
		const ring = [
			[-wide * 0.94, low, z],
			[wide * 0.94, low, z],
			[wide * 0.97, belt, z],
			[roof, top, z],
			[-roof, top, z],
			[-wide * 0.97, belt, z]
		];
		if (!front) ring.reverse();
		return front
			? [
					[ring[0], ring[1], ring[2], ring[5]],
					[ring[5], ring[2], ring[3], ring[4]]
				]
			: [
					[ring[4], ring[5], ring[0], ring[3]],
					[ring[3], ring[0], ring[1], ring[2]]
				];
	};
	skin.push(...cap(slices[0], true), ...cap(slices.at(-1)!, false));
	return { skin: faces(skin, '#ffffff'), glass: faces(glass, '#0c1118') };
}
const wheels = (at: number[], x: number, size: number, wide = 0.22) =>
	at.flatMap((z) =>
		[-1, 1].flatMap((side) => [
			paint(
				new CylinderGeometry(size, size, wide, 18)
					.rotateZ(Math.PI / 2)
					.translate(side * x, size, z),
				'#0b0c0e'
			),
			paint(
				new CylinderGeometry(size * 0.62, size * 0.62, wide + 0.02, 10)
					.rotateZ(Math.PI / 2)
					.translate(side * x, size, z),
				'#5c646c'
			)
		])
	);

const LAMP = {
	white: new MeshBasicMaterial({ color: new Color('#f4f8ff').multiplyScalar(2.2) }),
	red: new MeshBasicMaterial({ color: new Color('#c41414') }),
	orange: new MeshBasicMaterial({ color: new Color('#ff9a1f').multiplyScalar(1.8) })
};
const PAINTS = ['#6d757d', '#20262e', '#a4abb1', '#5a1c1c', '#25405f', '#8d8a80'].map(
	(color) =>
		new MeshStandardMaterial({ color, roughness: 0.32, metalness: 0.35, vertexColors: true })
);
const solid = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
const mirror = new MeshStandardMaterial({
	vertexColors: true,
	roughness: 0.12,
	metalness: 0.4,
	side: DoubleSide
});

/** Built once, when they're first needed. */
const shared = new Map<string, unknown>();
function once<T>(name: string, make: () => T): T {
	if (!shared.has(name)) shared.set(name, make());
	return shared.get(name) as T;
}

const halo = () =>
	once('halo', () =>
		spot([
			[0, 1],
			[0.08, 0.75],
			[0.25, 0.22],
			[0.6, 0.05],
			[1, 0]
		])
	);
/** Light around a lamp, as one sees it at night. Haze doesn't hide it, so lamps show first. */
export function glow(color: string, size: number, at: [number, number, number], power = 1) {
	const material = once(
		`glow-${color}-${power}`,
		() =>
			new SpriteMaterial({
				map: halo(),
				color: new Color(color).multiplyScalar(power),
				blending: AdditiveBlending,
				depthWrite: false,
				fog: false,
				transparent: true
			})
	);
	const sprite = new Sprite(material);
	sprite.scale.setScalar(size);
	sprite.position.set(...at);
	return sprite;
}
/** Light on the road, drawn as a soft spot: one real light per car would cost too much. */
export function pool(color: string, wide: number, long: number, z: number, opacity: number) {
	const mesh = new Mesh(
		once(`pool-${wide}-${long}`, () => new PlaneGeometry(wide, long).rotateX(-Math.PI / 2)),
		once(
			`pool-${color}-${opacity}`,
			() =>
				new MeshBasicMaterial({
					map: once('soft', () =>
						spot([
							[0, 1],
							[0.4, 0.5],
							[1, 0]
						])
					),
					color,
					opacity,
					transparent: true,
					blending: AdditiveBlending,
					depthWrite: false,
					fog: false,
					polygonOffset: true,
					polygonOffsetFactor: -4,
					polygonOffsetUnits: -4
				})
		)
	);
	mesh.position.set(0, 0.03, z);
	mesh.renderOrder = 3;
	return mesh;
}
export function shade(wide: number, long: number, dark = 0.8) {
	const mesh = new Mesh(
		once(`pool-${wide}-${long}`, () => new PlaneGeometry(wide, long).rotateX(-Math.PI / 2)),
		once(
			`shade-${dark}`,
			() =>
				new MeshBasicMaterial({
					map: once('dark', () =>
						spot([
							[0, 1],
							[0.5, 0.85],
							[0.78, 0.4],
							[1, 0]
						])
					),
					color: '#04060a',
					opacity: dark,
					transparent: true,
					depthWrite: false,
					polygonOffset: true,
					polygonOffsetFactor: -2,
					polygonOffsetUnits: -2
				})
		)
	);
	mesh.position.y = 0.02;
	mesh.renderOrder = 2;
	return mesh;
}

interface Shown {
	root: Object3D;
	/** What moves on it, each frame. */
	step?: (thing: Thing, time: number) => void;
}
const lamps = (
	z: number,
	y: number,
	x: number,
	size: [number, number, number],
	material: MeshBasicMaterial
) =>
	[-1, 1].map((side) => {
		const mesh = new Mesh(
			once(`lamp-${size}`, () => box(size, [0, 0, 0], '#ffffff')),
			material
		);
		mesh.position.set(side * x, y, z);
		return mesh;
	});

function car(slices: Slice[], name: string, look: number) {
	const root = new Group();
	const { skin, glass } = once(name, () => hull(slices));
	const rest = once(`${name}-rest`, () =>
		merge([...wheels([1.38, -1.36], 0.79, 0.32), box([1.5, 0.12, 0.04], [0, 0.42, 2.3], '#14171b')])
	);
	root.add(
		new Mesh(skin, PAINTS[Math.floor(look * PAINTS.length)]),
		new Mesh(glass, mirror),
		new Mesh(rest, solid),
		shade(2.6, 5.6)
	);
	return root;
}
function oncoming(root: Group, nose: number, high: number, wide: number) {
	root.add(...lamps(nose, high, wide, [0.34, 0.13, 0.08], LAMP.white));
	for (const side of [-1, 1]) root.add(glow('#eaf2ff', 2.6, [side * wide, high, nose + 0.12], 0.9));
	root.add(pool('#b8c8dc', 7, 26, nose + 12, 0.2));
}
function rear(root: Group, tail: number, high: number, wide: number) {
	root.add(...lamps(-tail, high, wide, [0.2, 0.3, 0.06], LAMP.red));
	const stops = [-1, 1].map((side) => glow('#ff2a1c', 1.3, [side * wide, high, -tail - 0.1], 0.9));
	for (const one of stops) root.add(one);
	return (brakes: boolean) => stops.forEach((one) => one.scale.setScalar(brakes ? 2 : 0.8));
}
function truck(parked: boolean, look: number): Shown {
	const root = new Group();
	const cargo = ['#8b939b', '#3f5568', '#7b7466'][Math.floor(look * 3)];
	root.add(
		new Mesh(
			once(`truck-${cargo}`, () =>
				merge([
					box([2.5, 2.75, 6.6], [0, 2.4, -1.3], cargo),
					box([2.52, 0.12, 6.62], [0, 1.02, -1.3], '#2b2f34'),
					box([2.35, 1.35, 1.9], [0, 1.25, 3.45], '#a7adb3'),
					box([2.3, 1.1, 1.65], [0, 2.4, 3.3], '#a7adb3'),
					box([2.2, 0.85, 0.05], [0, 2.35, 4.15], '#0c1118'),
					box([2.36, 0.7, 0.7], [0, 2.35, 3.6], '#0c1118'),
					box([2.1, 0.35, 0.1], [0, 0.75, 4.42], '#1b1f24'),
					box([0.9, 0.55, 9], [0, 0.72, 0], '#15181c'),
					box([2.3, 0.14, 0.1], [0, 0.5, -4.55], '#7c1a15'),
					...wheels([3.2, -2.5, -3.6], 1.08, 0.5, 0.32)
				])
			),
			solid
		),
		shade(3.6, 10.6)
	);
	const brakes = rear(root, 4.62, 0.85, 1.0);
	if (!parked) {
		oncoming(root, 4.45, 0.78, 0.92);
		return { root, step: (one) => brakes(one.brakes) };
	}
	const hazards = [-1, 1].flatMap((side) => [
		glow('#ff9a1f', 1.9, [side * 1.1, 0.95, -4.72], 1.3),
		glow('#ff9a1f', 1.4, [side * 1.1, 0.95, 4.5], 1.3)
	]);
	for (const one of hazards) root.add(one);
	return {
		root,
		step: (_, time) => hazards.forEach((one) => (one.visible = time % 0.75 < 0.4))
	};
}
function tractor(look: number): Shown {
	const root = car(PICKUP, 'pickup', look);
	const step = rear(root, 2.33, 0.75, 0.74);
	root.add(...lamps(2.26, 0.78, 0.66, [0.2, 0.2, 0.06], LAMP.white));
	// The triangle for slow ones: a glowing middle with a red edge.
	const three = (size: number, z: number) =>
		[0, 1, 2].map((k) => {
			const angle = Math.PI / 2 + (k * Math.PI * 2) / 3;
			return [-Math.cos(angle) * size, 0.98 + Math.sin(angle) * size, z];
		});
	root.add(
		new Mesh(
			once('slow', () =>
				merge([faces([three(0.3, -2.36)], '#a01414'), faces([three(0.2, -2.375)], '#ff7a1c')])
			),
			once('slow-paint', () => new MeshBasicMaterial({ vertexColors: true, side: DoubleSide }))
		)
	);
	return { root, step: (one) => step(one.brakes) };
}

// ---------------------------------------------------------------- Roadworks

/** Red and yellow bars, as on Swedish roadworks. Without them, the same boards are blue and yellow. */
function stripes() {
	return picture(64, 256, (context) => {
		context.fillStyle = '#e8b90c';
		context.fillRect(0, 0, 64, 256);
		context.fillStyle = '#c01f16';
		for (let k = -1; k < 5; k++) {
			context.beginPath();
			context.moveTo(0, k * 64 + 64);
			context.lineTo(64, k * 64 + 32);
			context.lineTo(64, k * 64 + 64);
			context.lineTo(0, k * 64 + 96);
			context.fill();
		}
	});
}
/** Reflects headlights right back, so it's brighter than what's around it. */
const reflecting = (name: string, map: () => Texture) =>
	once(`plate-${name}`, () => {
		const texture = map();
		return new MeshLambertMaterial({
			map: texture,
			emissiveMap: texture,
			emissive: '#ffffff',
			emissiveIntensity: 0.42,
			alphaTest: 0.5
		});
	});
function board(thing: Thing): Shown {
	const root = new Group();
	const plate = new Mesh(
		once('board', () => new PlaneGeometry(0.28, 1.1).rotateY(Math.PI)),
		reflecting('stripes', stripes)
	);
	plate.position.set(0, 0.72, -0.03);
	root.add(
		plate,
		new Mesh(
			once('board-rest', () =>
				merge([
					box([0.3, 1.12, 0.04], [0, 0.72, 0], '#4a4f55'),
					box([0.42, 0.13, 0.8], [0, 0.07, 0], '#17191c'),
					paint(
						new CylinderGeometry(0.09, 0.09, 0.09, 10).rotateX(Math.PI / 2).translate(0, 1.38, 0),
						'#a06a10'
					)
				])
			),
			solid
		)
	);
	const lamp = glow('#ffb020', 1, [0, 1.38, -0.1], 1.2);
	root.add(lamp);
	// The light runs along the row.
	const nth = Math.round(thing.s / 4.6);
	return { root, step: (_, time) => (lamp.visible = (((time * 5 - nth) % 8) + 8) % 8 < 1.5) };
}
function digger(): Shown {
	const root = new Group();
	const yellow = '#a87a12';
	const arm = (long: number, wide: number, y: number, z: number, turn: number) => {
		const [sin, cos] = [Math.sin(turn), Math.cos(turn)];
		const x = wide / 2;
		const [dy, dz] = [sin * long, cos * long];
		const [ny, nz] = [cos * wide * 0.7, -sin * wide * 0.7];
		const at = (sx: number, along: number, up: number) => [
			sx * x,
			y + dy * along + ny * up,
			z + dz * along + nz * up
		];
		return faces(
			[
				[at(1, 0, -1), at(1, 0, 1), at(1, 1, 0.6), at(1, 1, -0.6)],
				[at(-1, 0, 1), at(-1, 0, -1), at(-1, 1, -0.6), at(-1, 1, 0.6)],
				[at(-1, 0, 1), at(-1, 1, 0.6), at(1, 1, 0.6), at(1, 0, 1)],
				[at(1, 0, -1), at(1, 1, -0.6), at(-1, 1, -0.6), at(-1, 0, -1)]
			],
			yellow
		);
	};
	root.add(
		new Mesh(
			once('digger', () =>
				merge([
					box([0.5, 0.75, 3.2], [0.85, 0.4, 0], '#1a1c1f'),
					box([0.5, 0.75, 3.2], [-0.85, 0.4, 0], '#1a1c1f'),
					box([1.3, 0.3, 1.6], [0, 0.75, 0], '#2b2e32'),
					box([2.2, 0.95, 1.7], [0, 1.4, -1], yellow),
					box([1.0, 1.5, 1.35], [0.55, 1.75, 0.45], yellow),
					box([1.03, 0.85, 1.2], [0.55, 2.02, 0.52], '#0d1319'),
					arm(2.7, 0.34, 1.35, 0.7, 0.95),
					arm(2.2, 0.28, 3.5, 2.25, -1.05),
					box([0.8, 0.6, 0.55], [0, 1.45, 3.25], '#33363a'),
					// What it dug out.
					paint(
						new IcosahedronGeometry(1.05, 1).scale(1, 0.62, 1.3).translate(-0.3, 0.1, 5.4),
						'#3a332d'
					)
				])
			),
			solid
		),
		shade(3.4, 6)
	);
	const lamp = glow('#ffa21a', 2.4, [0.55, 2.62, 0.4], 1.4);
	root.add(lamp);
	return {
		root,
		step: (_, time) => lamp.scale.setScalar(0.4 + 2.4 * Math.max(0, Math.sin(time * 7)) ** 3)
	};
}

// ---------------------------------------------------------------- Elk

/** Looks along +z. The legs are apart, since they walk. */
function elk(look: number): Shown {
	const root = new Group();
	const bull = look < 0.55;
	const coat = (at: Vector3) =>
		new Color('#2b211b').lerp(new Color('#40362f'), Math.max(0, Math.min(1, (1.15 - at.y) / 0.9)));
	const ball = (
		size: [number, number, number],
		at: [number, number, number],
		turn = 0,
		how: string | typeof coat = '#2f241d'
	) =>
		paint(
			new SphereGeometry(1, 12, 9)
				.scale(...size)
				.rotateX(turn)
				.translate(...at),
			how
		);
	const body = once(`elk-${bull}`, () => {
		const parts = [
			ball([0.36, 0.46, 0.85], [0, 1.42, -0.1]),
			ball([0.33, 0.5, 0.5], [0, 1.6, 0.42]),
			ball([0.32, 0.42, 0.46], [0, 1.42, -0.62]),
			ball([0.19, 0.27, 0.52], [0, 1.78, 0.98], -0.5),
			// A long face with a hanging nose, and the skin below the chin.
			ball([0.13, 0.17, 0.27], [0, 2.0, 1.4], 0.35),
			ball([0.1, 0.13, 0.32], [0, 1.86, 1.68], 0.55, '#3a2e26'),
			ball([0.09, 0.11, 0.12], [0, 1.7, 1.9], 0.3, '#4a3d34'),
			ball([0.045, 0.2, 0.06], [0, 1.6, 1.38]),
			ball([0.05, 0.17, 0.07], [0.19, 2.2, 1.24], -0.3),
			ball([0.05, 0.17, 0.07], [-0.19, 2.2, 1.24], -0.3)
		];
		if (bull)
			for (const side of [-1, 1]) {
				parts.push(
					paint(
						new CylinderGeometry(0.03, 0.04, 0.42, 6)
							.rotateZ(-side * 1.35)
							.translate(side * 0.3, 2.2, 1.3),
						'#8a7a62'
					)
				);
				// A shovel with points.
				const edge = [
					[0.42, 2.16],
					[0.78, 2.12],
					[0.98, 2.26],
					[0.92, 2.36],
					[1.04, 2.52],
					[0.9, 2.5],
					[0.9, 2.72],
					[0.78, 2.56],
					[0.7, 2.74],
					[0.62, 2.5],
					[0.46, 2.34]
				];
				parts.push(
					faces(
						edge.slice(1, -1).map(([x, y], k) => {
							const next = edge[k + 2];
							const depth = (px: number) => 1.3 - (px - 0.42) * 0.35;
							return [
								[side * 0.42, 2.22, 1.3],
								[side * x, y, depth(x)],
								[side * next[0], next[1], depth(next[0])]
							];
						}),
						'#94846b'
					)
				);
			}
		return merge(parts);
	});
	root.add(new Mesh(body, solid), shade(1.6, 3.2, 0.55));
	const leg = once('elk-leg', () =>
		merge([
			paint(new CapsuleGeometry(0.1, 0.45, 3, 8).translate(0, -0.25, 0), coat),
			paint(new CylinderGeometry(0.055, 0.045, 0.85, 7).translate(0, -0.85, 0), '#5a524a'),
			box([0.1, 0.09, 0.14], [0, -1.28, 0.02], '#16130f')
		])
	);
	const legs = [
		[0.17, 0.45],
		[-0.17, 0.45],
		[0.17, -0.68],
		[-0.17, -0.68]
	].map(([x, z]) => {
		const mesh = new Mesh(leg, solid);
		mesh.position.set(x, 1.32, z);
		root.add(mesh);
		return mesh;
	});
	const eyes = [-1, 1].map((side) => glow('#cfe6b8', 0.16, [side * 0.13, 2.03, 1.5], 0.8));
	for (const one of eyes) root.add(one);
	return {
		root,
		step: (one) =>
			legs.forEach(
				(mesh, k) =>
					(mesh.rotation.x = one.speed ? 0.42 * Math.sin(one.d * 3.1 + (k % 3 ? Math.PI : 0)) : 0)
			)
	};
}

// ---------------------------------------------------------------- Signs

const YELLOW = '#f3c112';
const SIGNRED = '#c4161c';
function threeSided(context: CanvasRenderingContext2D, size: number, color: string) {
	const [x, y] = [128, 146];
	context.fillStyle = context.strokeStyle = color;
	context.lineJoin = 'round';
	context.lineWidth = 18;
	context.beginPath();
	for (let k = 0; k < 3; k++) {
		const angle = -Math.PI / 2 + (k * Math.PI * 2) / 3;
		context.lineTo(x + Math.cos(angle) * size, y + Math.sin(angle) * size);
	}
	context.closePath();
	context.fill();
	context.stroke();
}
function warning(symbol: (context: CanvasRenderingContext2D) => void) {
	return () =>
		picture(256, 256, (context) => {
			threeSided(context, 122, YELLOW);
			threeSided(context, 116, SIGNRED);
			threeSided(context, 82, YELLOW);
			context.fillStyle = context.strokeStyle = '#111111';
			context.lineCap = context.lineJoin = 'round';
			symbol(context);
		});
}
const shape = (context: CanvasRenderingContext2D, points: number[][]) => {
	context.beginPath();
	for (const [x, y] of points) context.lineTo(x, y);
	context.closePath();
	context.fill();
};
const line = (context: CanvasRenderingContext2D, wide: number, points: number[][]) => {
	context.lineWidth = wide;
	context.beginPath();
	for (const [x, y] of points) context.lineTo(x, y);
	context.stroke();
};
/** Drawn by us, after the shapes and colors of Transportstyrelsen's rules (TSFS 2019:74). */
const PLATES: Record<SignKind, () => Texture> = {
	elk: warning((context) => {
		shape(context, [
			[88, 142],
			[100, 130],
			[118, 132],
			[152, 137],
			[166, 144],
			[168, 162],
			[158, 168],
			[128, 166],
			[108, 164],
			[100, 152],
			[84, 156],
			[76, 164],
			[71, 160],
			[80, 146]
		]);
		for (const [a, b, c] of [
			[108, 104, 106],
			[118, 122, 118],
			[152, 148, 154],
			[163, 168, 164]
		])
			line(context, 5, [
				[a, 160],
				[b, 178],
				[c, 196]
			]);
		line(context, 5, [
			[90, 140],
			[84, 124],
			[72, 118]
		]);
		line(context, 5, [
			[84, 126],
			[92, 112]
		]);
		line(context, 4, [
			[78, 121],
			[76, 110]
		]);
	}),
	works: warning((context) => {
		context.beginPath();
		context.arc(118, 104, 9, 0, 7);
		context.fill();
		line(context, 13, [
			[114, 120],
			[102, 150]
		]);
		line(context, 9, [
			[102, 152],
			[116, 170],
			[110, 194]
		]);
		line(context, 9, [
			[100, 152],
			[92, 174],
			[80, 194]
		]);
		line(context, 7, [
			[116, 122],
			[132, 138],
			[146, 146]
		]);
		line(context, 5, [
			[108, 132],
			[158, 170]
		]);
		shape(context, [
			[134, 196],
			[150, 176],
			[166, 168],
			[180, 182],
			[190, 196]
		]);
	}),
	'bend-left': warning((context) => {
		line(context, 14, [
			[142, 194],
			[142, 160],
			[130, 142],
			[112, 128]
		]);
		shape(context, [
			[94, 114],
			[124, 112],
			[106, 142]
		]);
	}),
	'bend-right': warning((context) => {
		line(context, 14, [
			[114, 194],
			[114, 160],
			[126, 142],
			[144, 128]
		]);
		shape(context, [
			[162, 114],
			[132, 112],
			[150, 142]
		]);
	}),
	'limit-50': limit('50'),
	'limit-80': limit('80'),
	'arrow-left': arrow(-1),
	'arrow-right': arrow(1),
	triangle: () =>
		picture(256, 256, (context) => {
			threeSided(context, 112, '#e02418');
			threeSided(context, 62, '#f0641c');
			threeSided(context, 36, '#1a1c20');
		})
};
function limit(text: string) {
	return () =>
		picture(256, 256, (context) => {
			for (const [size, color] of [
				[126, YELLOW],
				[120, SIGNRED],
				[92, YELLOW]
			] as const) {
				context.fillStyle = color;
				context.beginPath();
				context.arc(128, 128, size, 0, 7);
				context.fill();
			}
			context.fillStyle = '#111111';
			context.font = '700 118px "Hanken Grotesk", sans-serif';
			context.textAlign = 'center';
			context.textBaseline = 'middle';
			context.fillText(text, 128, 134);
		});
}
/** Yellow on blue, on the outside of a bend. */
function arrow(way: 1 | -1) {
	return () =>
		picture(256, 256, (context) => {
			context.fillStyle = '#12457f';
			context.fillRect(0, 0, 256, 256);
			context.strokeStyle = YELLOW;
			context.lineJoin = 'miter';
			line(context, 58, [
				[128 - way * 48, -10],
				[128 + way * 48, 128],
				[128 - way * 48, 266]
			]);
		});
}
function sign(kind: SignKind): Object3D {
	const root = new Group();
	const low = kind.startsWith('arrow');
	const small = kind === 'triangle';
	const size = small ? 0.5 : low ? 0.6 : 0.95;
	const high = small ? 0.27 : low ? 1.05 : 2.35;
	const plate = new Mesh(
		once(`sign-${size}`, () => new PlaneGeometry(size, size).rotateY(Math.PI)),
		reflecting(kind, PLATES[kind])
	);
	plate.position.set(0, high, -0.04);
	root.add(plate);
	if (!small)
		root.add(
			new Mesh(
				once(`pole-${high}`, () =>
					paint(
						new CylinderGeometry(0.03, 0.03, high + 0.35, 7).translate(
							0,
							(high + 0.35) / 2 - 0.4,
							0
						),
						'#6b737b'
					)
				),
				solid
			)
		);
	return root;
}

// ---------------------------------------------------------------- All of them

/** Keeps the picture's things in step with the game's. */
export class Things {
	readonly group = new Group();
	readonly #game: Game;
	readonly #shown = new Map<number, Shown>();
	#version = -1;

	constructor(game: Game) {
		this.#game = game;
	}
	#make(thing: Thing): Shown {
		switch (thing.kind) {
			case 'car': {
				const root = car(ESTATE, 'estate', thing.look);
				oncoming(root, 2.27, 0.68, 0.64);
				const brakes = rear(root, 2.32, 0.88, 0.7);
				return { root, step: (one) => brakes(one.brakes) };
			}
			case 'lorry':
				return truck(false, thing.look);
			case 'truck':
				return truck(true, thing.look);
			case 'tractor':
				return tractor(thing.look);
			case 'board':
				return board(thing);
			case 'digger':
				return digger();
			case 'elk':
				return elk(thing.look);
		}
	}
	step(time: number) {
		const { things, signs, road, version } = this.#game;
		if (version !== this.#version) {
			this.#version = version;
			const here = new Set([...things, ...signs].map(({ id }) => id));
			for (const [id, { root }] of this.#shown)
				if (!here.has(id)) {
					root.removeFromParent();
					this.#shown.delete(id);
				}
			for (const one of signs) if (!this.#shown.has(one.id)) this.#plant(one);
			for (const one of things)
				if (!this.#shown.has(one.id)) {
					const made = this.#make(one);
					this.#shown.set(one.id, made);
					this.group.add(made.root);
				}
		}
		for (const one of things) {
			const { root, step } = this.#shown.get(one.id)!;
			const { x, z, heading } = one.box;
			root.position.set(x, height(road, x, z, one), z);
			root.rotation.y = heading;
			step?.(one, time);
		}
	}
	#plant({ id, kind, s, d }: Sign) {
		const root = sign(kind);
		const { road } = this.#game;
		const { x, z, heading } = road.place(s, d);
		root.position.set(x, height(road, x, z, { s, d }), z);
		root.rotation.y = heading;
		this.#shown.set(id, { root });
		this.group.add(root);
	}
	/** Makes one of each, so that none has to be made while driving. */
	warm(): Object3D {
		const all = new Group();
		const kinds: Thing['kind'][] = ['car', 'lorry', 'truck', 'tractor', 'board', 'digger', 'elk'];
		for (const kind of kinds)
			for (const look of [0, 0.2, 0.4, 0.6, 0.8, 0.99])
				all.add(this.#make({ kind, look, s: 0 } as Thing).root);
		for (const kind of Object.keys(PLATES) as SignKind[]) all.add(sign(kind));
		return all;
	}
}
/** They're shared by all games on the page, and go with its last picture. */
export function forget() {
	for (const one of shared.values())
		for (const each of [one, ...Object.values(one as object)])
			(each as { dispose?: () => void } | undefined)?.dispose?.();
	shared.clear();
	for (const one of [...Object.values(LAMP), ...PAINTS, solid, mirror]) one.dispose();
}
