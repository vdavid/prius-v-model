/** What else is on the road: others' cars, a parked truck, roadworks, elk, and Swedish signs. */
import {
	AdditiveBlending,
	BoxGeometry,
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
	PointLight,
	SphereGeometry,
	Sprite,
	SpriteMaterial,
	type Object3D,
	type Texture
} from 'three';
import type { ElkForm, Game, Sign, SignKind, Thing } from '../game';
import { height } from '../land';
import type { Spike } from '../punctures';
import type { Leg, RouteSign } from '../route';
import { Elk, elkShape, fur, shines } from './elk';
import { AXLES, estatePicture, estateShape, WHEEL } from './estate';
import { Hedgehog, hedgehogParts, nails, plank } from './hedgehog';
import { plateOf } from './plates';
import { box, faces, merge, paint, picture, spot } from './shapes';

// ---------------------------------------------------------------- Cars

/** A slice across a car: how far ahead, its lower edge, where the windows begin, the top, half its width, and half the roof's. */
type Slice = [z: number, low: number, belt: number, top: number, wide: number, roof: number];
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
	step?: (thing: Thing, time: number, game: Game, lit: boolean) => void;
	dispose?: () => void;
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
const HUES = ['#6d757d', '#20262e', '#a4abb1', '#5a1c1c', '#25405f', '#8d8a80', '#d3d8dc'];
/** The estate, in a color of its own or as the police have it. */
function estate(police: boolean, look: number) {
	const root = new Group();
	const color = police ? '#ffffff' : HUES[Math.floor(look * HUES.length)];
	const map = once(`estate-map-${police}`, () => estatePicture(police));
	const body = new Mesh(
		once('estate', estateShape),
		once(
			`estate-${police}-${color}`,
			() =>
				new MeshStandardMaterial({
					map,
					color,
					roughness: 0.26,
					metalness: police ? 0.05 : 0.3,
					// Their foil throws light back.
					...(police && { emissiveMap: map, emissive: '#ffffff', emissiveIntensity: 0.07 })
				})
		)
	);
	const rest = once(`estate-rest-${police}`, () => {
		const wheel = (x: number, z: number) => {
			const side = Math.sign(x);
			const parts = [
				paint(
					new CylinderGeometry(WHEEL, WHEEL, 0.23, 26).rotateZ(Math.PI / 2).translate(x, WHEEL, z),
					'#0b0c0e'
				),
				paint(
					new CylinderGeometry(0.235, 0.235, 0.02, 20)
						.rotateZ(Math.PI / 2)
						.translate(x + side * 0.112, WHEEL, z),
					'#15181b'
				)
			];
			for (let k = 0; k < 5; k++)
				parts.push(
					paint(
						new BoxGeometry(0.03, 0.225, 0.062)
							.translate(0, 0.118, 0)
							.rotateX((k / 5) * Math.PI * 2 + z)
							.translate(x + side * 0.118, WHEEL, z),
						'#8b949c'
					)
				);
			return parts;
		};
		return merge([
			...[-0.8, 0.8].flatMap((x) => AXLES.flatMap((z) => wheel(x, z))),
			// Mirrors and rails.
			...[-1, 1].flatMap((side) => [
				paint(
					new SphereGeometry(1, 10, 8).scale(0.1, 0.075, 0.06).translate(side * 1.0, 1.02, 0.72),
					police ? '#c3d912' : '#1b1f24'
				),
				box([0.03, 0.035, 1.9], [side * 0.55, 1.475, -0.95], '#20252a')
			])
		]);
	});
	root.add(body, new Mesh(rest, solid), shade(2.7, 5.9));
	return root;
}
/** How bright each half of the blue lights is: softly in turn, about twice a second together, or steady for those who want no motion. */
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const pulses = (time: number) =>
	[0, 0.5].map((off) =>
		still ? 0.6 : Math.max(0, Math.sin((time * 1.1 + off) * Math.PI * 2)) ** 1.5
	);
function police(waits: boolean): Shown {
	const root = estate(true, 0);
	if (!waits) oncoming(root, 2.41, 0.7, 0.64, true);
	const stops = rear(root, 2.41, 0.92, 0.75, true);
	const bulbs = [-1, 1].map((side) => {
		const material = new MeshBasicMaterial({ color: '#0a1a4a' });
		const mesh = new Mesh(
			once('blue-light', () => new BoxGeometry(0.56, 0.085, 0.27)),
			material
		);
		mesh.position.set(side * 0.31, 1.56, -0.12);
		const halo = glow('#2f62ff', 1, [side * 0.34, 1.6, -0.1], 1.5);
		root.add(mesh, halo);
		return { material, halo };
	});
	root.add(
		new Mesh(
			once('light-bar', () => box([1.26, 0.03, 0.3], [0, 1.505, -0.12], '#14171b')),
			solid
		)
	);
	return {
		root,
		step(one, time) {
			stops(one.brakes);
			const each = one.blue ? pulses(time) : [0, 0];
			bulbs.forEach(({ material, halo }, k) => {
				material.color.setRGB(0.012 + 0.5 * each[k], 0.03 + 1.1 * each[k], 0.13 + 4 * each[k]);
				halo.visible = each[k] > 0.02;
				halo.scale.setScalar(0.6 + 3 * each[k]);
			});
		},
		dispose: () => bulbs.forEach(({ material }) => material.dispose())
	};
}
/** How big an oncoming one's lights look. */
const HEAD = 2.6;
function oncoming(root: Group, nose: number, high: number, wide: number, slim = false) {
	const size: [number, number, number] = slim ? [0.36, 0.055, 0.05] : [0.34, 0.13, 0.08];
	root.add(...lamps(nose, high, wide, size, LAMP.white));
	for (const side of [-1, 1]) {
		const light = glow('#eaf2ff', HEAD, [side * wide, high, nose + 0.12], 0.9);
		light.name = 'head';
		root.add(light);
	}
	root.add(pool('#b8c8dc', 7, 26, nose + 12, 0.2));
}
function rear(root: Group, tail: number, high: number, wide: number, slim = false) {
	root.add(...lamps(-tail, high, wide, slim ? [0.13, 0.24, 0.03] : [0.2, 0.3, 0.06], LAMP.red));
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

function elk(form: ElkForm, look: number): Shown {
	const root = new Group();
	const shape = once(`elk-${form}`, () => elkShape(form));
	const one = new Elk(form, look, shape, once('fur', fur));
	const eyes = [-1, 1].map((side) => {
		const eye = glow('#e6f0c4', 0.1, [0, 0, 0], 1.1);
		eye.position.copy(one.eyes(side));
		one.head.add(eye);
		return eye;
	});
	root.add(one.root, shade(1.7, 3.3, 0.55));
	return {
		root,
		step(thing, time, game, lit) {
			const to = Math.atan2(game.car.x - thing.box.x, game.car.z - thing.box.z) - thing.box.heading;
			const yaw = Math.atan2(Math.sin(to), Math.cos(to));
			const far = Math.hypot(game.car.x - thing.box.x, game.car.z - thing.box.z);
			one.step(time, Math.abs(thing.across) * thing.speed, yaw, far < 130);
			// Each eye shows only from its own side, and from ahead.
			const shine = shines(game, thing, lit);
			eyes.forEach((eye, k) => {
				const seen = Math.max(0, Math.sin(yaw * 0.35) * (k ? 1 : -1) * 0.7 + 0.75);
				eye.visible = shine > 0.02;
				eye.scale.setScalar(shine * seen * (0.13 + far * 0.0028));
			});
		},
		dispose: () => one.dispose()
	};
}

// ---------------------------------------------------------------- What punctures a tire

interface Pricks {
	root: Group;
	step?: (one: Spike, time: number, game: Game, lit: boolean) => void;
}
function spike({ kind, look }: Pick<Spike, 'kind' | 'look'>): Pricks {
	const root = new Group();
	if (kind !== 'hedgehog') {
		const lies = new Mesh(
			once(kind, kind === 'nails' ? nails : plank),
			once('spikes', () => new MeshLambertMaterial({ vertexColors: true, side: DoubleSide }))
		);
		root.add(lies, shade(0.5, 1, 0.5));
		return { root };
	}
	const one = new Hedgehog(once('hedgehog', hedgehogParts), look);
	const eyes = [-1, 1].map((side) => {
		const eye = glow('#ffd9b0', 0.05, [side * 0.021, 0.006, 0.042], 1);
		one.head.add(eye);
		return eye;
	});
	root.add(one.root, shade(0.42, 0.52, 0.7));
	return {
		root,
		step(thing, time, game, lit) {
			const { car } = game;
			const to = Math.atan2(car.x - thing.x, car.z - thing.z) - thing.heading;
			const yaw = Math.atan2(Math.sin(to), Math.cos(to));
			const far = Math.hypot(car.x - thing.x, car.z - thing.z);
			one.step(thing, time, yaw);
			// Two sparks low above the ground: that's how one sees it in time.
			const shine = shines(game, { box: thing }, lit) * (thing.curl < 0.5 ? 1 : 0);
			eyes.forEach((eye, k) => {
				const seen = Math.max(0, Math.cos(yaw) * 0.6 + Math.sin(yaw) * (k ? 0.6 : -0.6) + 0.25);
				eye.visible = shine * seen > 0.02;
				eye.scale.setScalar(shine * Math.min(seen, 1) * (0.05 + far * 0.0038));
			});
		}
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
type Limit = 30 | 50 | 70 | 80 | 100;
/** Drawn by us, after the shapes and colors of Transportstyrelsen's rules (TSFS 2019:74). */
const PLATES: Record<Exclude<SignKind, RouteSign> | `limit-${Limit}` | 'parking', () => Texture> = {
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
	'limit-30': limit('30'),
	'limit-50': limit('50'),
	'limit-70': limit('70'),
	'limit-80': limit('80'),
	'limit-100': limit('100'),
	'arrow-left': arrow(-1),
	'arrow-right': arrow(1),
	parking: () =>
		picture(256, 256, (context) => {
			context.fillStyle = '#eef2f5';
			context.fillRect(0, 0, 256, 256);
			context.fillStyle = '#12457f';
			context.fillRect(10, 10, 236, 236);
			context.fillStyle = '#eef2f5';
			context.font = '700 200px "Hanken Grotesk", sans-serif';
			context.textAlign = 'center';
			context.textBaseline = 'middle';
			context.fillText('P', 132, 140);
		}),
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
function sign(kind: SignKind, leg?: Leg): Object3D {
	const root = new Group();
	const own = leg && plateOf(kind, leg);
	if (own) {
		const { wide, high, up, draw } = own;
		const plate = new Mesh(
			once(`sign-${wide}-${high}`, () => new PlaneGeometry(wide, high).rotateY(Math.PI)),
			reflecting(`${kind}-${leg}`, draw)
		);
		plate.position.set(0, up, -0.05);
		const back = box([wide - 0.04, high - 0.04, 0.02], [0, up, -0.03], '#7d858d');
		root.add(
			plate,
			new Mesh(
				once(`poles-${kind}-${leg}`, () =>
					merge([
						...(kind === 'give-way' || kind === 'exit' || high === wide ? [] : [back]),
						...(wide > 1.3 ? [-wide * 0.3, wide * 0.3] : [0]).map((x) =>
							paint(
								new CylinderGeometry(0.035, 0.035, up + 0.5, 7).translate(x, up / 2 - 0.25, 0),
								'#6b737b'
							)
						)
					])
				),
				solid
			)
		);
		return root;
	}
	const low = kind.startsWith('arrow');
	const small = kind === 'triangle';
	const size = small ? 0.5 : low ? 0.6 : 0.95;
	const high = small ? 0.27 : low ? 1.05 : 2.35;
	const plate = new Mesh(
		once(`sign-${size}`, () => new PlaneGeometry(size, size).rotateY(Math.PI)),
		reflecting(kind, PLATES[kind as keyof typeof PLATES] ?? PLATES.parking)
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
	readonly #pricks = new Map<number, Pricks>();
	#many = -1;
	/** Blue light on snow, road, and trees. It's always there, since a light that comes and goes makes all paints anew. */
	readonly #blue = new PointLight('#2456ff', 0, 70, 1.25);
	#version = -1;

	constructor(game: Game) {
		this.#game = game;
		this.group.add(this.#blue);
	}
	#make(thing: Thing): Shown {
		switch (thing.kind) {
			case 'car': {
				const root = estate(false, thing.look);
				// One in a lay-by has its lamps off.
				if (!thing.wish) return { root };
				oncoming(root, 2.41, 0.7, 0.64, true);
				const brakes = rear(root, 2.41, 0.92, 0.75, true);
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
				return elk(thing.form ?? 'cow', thing.look);
			case 'police':
				return police(!thing.wish);
		}
	}
	/** `lit`: the headlights are on. */
	step(time: number, lit = true) {
		const { things, signs, road, version } = this.#game;
		if (version !== this.#version) {
			this.#version = version;
			const here = new Set([...things, ...signs].map(({ id }) => id));
			for (const [id, { root, dispose }] of this.#shown)
				if (!here.has(id)) {
					dispose?.();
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
		this.#spikes(time, lit);
		const { x: here, z: there } = this.#game.car;
		const near = things
			.filter(({ blue }) => blue)
			.sort(
				(a, b) =>
					Math.hypot(a.box.x - here, a.box.z - there) - Math.hypot(b.box.x - here, b.box.z - there)
			)[0];
		this.#blue.intensity = 0;
		if (near) {
			const [left, right] = pulses(time);
			const { x, z } = near.box;
			this.#blue.position.set(x, height(road, x, z, near) + 2.1, z);
			this.#blue.intensity = 55 * Math.max(left, right);
		}
		for (const one of things) {
			const { root, step } = this.#shown.get(one.id)!;
			const { x, z, heading } = one.box;
			root.position.set(x, one.up ?? height(road, x, z, one), z);
			root.rotation.y = heading;
			step?.(one, time, this.#game, lit);
			if (one.wish < 0)
				for (const light of root.children)
					if (light.name === 'head') light.scale.setScalar(one.flashes ? HEAD * 2.6 : HEAD);
		}
	}
	#spikes(time: number, lit: boolean) {
		const { punctures, road, car } = this.#game;
		const { all, version } = punctures;
		if (version !== this.#many) {
			this.#many = version;
			const here = new Set(all.map(({ id }) => id));
			for (const [id, { root }] of this.#pricks)
				if (!here.has(id)) {
					root.removeFromParent();
					this.#pricks.delete(id);
				}
			for (const one of all)
				if (!this.#pricks.has(one.id)) {
					const made = spike(one);
					this.#pricks.set(one.id, made);
					this.group.add(made.root);
				}
		}
		for (const one of all) {
			const { root, step } = this.#pricks.get(one.id)!;
			root.visible = Math.hypot(one.x - car.x, one.z - car.z) < 240;
			if (!root.visible) continue;
			root.position.set(one.x, height(road, one.x, one.z, one), one.z);
			root.rotation.y = one.heading;
			step?.(one, time, this.#game, lit);
		}
	}
	#plant({ id, kind, s, d }: Sign) {
		const root = sign(kind, this.#game.route?.leg);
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
		const kinds: Thing['kind'][] = [
			'police',
			'car',
			'lorry',
			'truck',
			'tractor',
			'board',
			'digger'
		];
		for (const kind of kinds)
			for (const look of [0, 0.2, 0.4, 0.6, 0.8, 0.99])
				all.add(this.#make({ kind, look, s: 0 } as Thing).root);
		for (const form of ['bull', 'young', 'shed', 'cow', 'calf'] as const)
			all.add(elk(form, 0).root);
		for (const kind of ['hedgehog', 'nails', 'plank'] as const)
			all.add(spike({ kind, look: 0 }).root);
		for (const kind of Object.keys(PLATES) as SignKind[]) all.add(sign(kind));
		for (const { kind } of this.#game.route?.signs ?? [])
			all.add(sign(kind, this.#game.route!.leg));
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
