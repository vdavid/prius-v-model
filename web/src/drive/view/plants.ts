/** Houses, bales, and poles, as shapes with colors in them. */
import {
	BufferAttribute,
	ConeGeometry,
	CylinderGeometry,
	OctahedronGeometry,
	type BufferGeometry
} from 'three';

import type { Yard } from '../land';
import { hash } from '../random';
import { box, faces, merge, paint, picture } from './shapes';

/** A house with a pitched roof, its ridge along z. */
function shell(
	long: number,
	wide: number,
	high: number,
	ridge: number,
	wall: string,
	roof: string
) {
	const [z, x, eave] = [long / 2, wide / 2, 0.45];
	const over = high - (eave * (ridge - high)) / x;
	const gable = (side: number) => {
		const all = [
			[-x, -0.6, z * side],
			[x, -0.6, z * side],
			[x, high, z * side],
			[0, ridge, z * side],
			[-x, high, z * side]
		];
		if (side < 0) all.reverse();
		return [all.slice(0, 4), [all[0], all[3], all[4]]];
	};
	return [
		faces(
			[
				[
					[x, -0.6, z],
					[x, -0.6, -z],
					[x, high, -z],
					[x, high, z]
				],
				[
					[-x, -0.6, -z],
					[-x, -0.6, z],
					[-x, high, z],
					[-x, high, -z]
				],
				...gable(1),
				...gable(-1)
			],
			wall
		),
		// Snow lies on the roof, and the tiles show at the edge.
		faces(
			[
				[
					[x + eave, over + 0.14, z + 0.4],
					[x + eave, over + 0.14, -z - 0.4],
					[0, ridge + 0.14, -z - 0.4],
					[0, ridge + 0.14, z + 0.4]
				],
				[
					[-x - eave, over + 0.14, -z - 0.4],
					[-x - eave, over + 0.14, z + 0.4],
					[0, ridge + 0.14, z + 0.4],
					[0, ridge + 0.14, -z - 0.4]
				]
			],
			'#8496aa'
		),
		faces(
			[
				[
					[0, ridge + 0.13, z + 0.4],
					[-x - eave, over + 0.13, z + 0.4],
					[-x - eave, over - 0.05, z + 0.4],
					[0, ridge - 0.05, z + 0.4]
				],
				[
					[0, ridge - 0.05, z + 0.4],
					[x + eave, over - 0.05, z + 0.4],
					[x + eave, over + 0.13, z + 0.4],
					[0, ridge + 0.13, z + 0.4]
				],
				[
					[0, ridge - 0.05, -z - 0.4],
					[-x - eave, over - 0.05, -z - 0.4],
					[-x - eave, over + 0.13, -z - 0.4],
					[0, ridge + 0.13, -z - 0.4]
				],
				[
					[0, ridge + 0.13, -z - 0.4],
					[x + eave, over + 0.13, -z - 0.4],
					[x + eave, over - 0.05, -z - 0.4],
					[0, ridge - 0.05, -z - 0.4]
				],
				[
					[x + eave, over - 0.05, z + 0.4],
					[x + eave, over - 0.05, -z - 0.4],
					[x + eave, over + 0.13, -z - 0.4],
					[x + eave, over + 0.13, z + 0.4]
				],
				[
					[-x - eave, over - 0.05, -z - 0.4],
					[-x - eave, over - 0.05, z + 0.4],
					[-x - eave, over + 0.13, z + 0.4],
					[-x - eave, over + 0.13, -z - 0.4]
				]
			],
			roof
		)
	];
}
const RED = '#6b1f1a';
const WHITE = '#a9b1b9';
/** Windows are apart from the rest, since there's light in them. */
export interface Built {
	solid: BufferGeometry;
	lit?: BufferGeometry;
}
/** Light in windows: each is a quad, and shows the whole picture. */
function lights(panes: number[][][]) {
	const lit = faces(panes, '#ffffff');
	const uv = panes.flatMap(() => [0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]);
	lit.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
	return lit;
}
/** Collects windows with white frames on walls: `side` is which way the wall looks along the other axis. */
function windows(parts: BufferGeometry[], trim = WHITE) {
	const panes: number[][][] = [];
	const add = (
		x: number,
		y: number,
		z: number,
		side: number,
		along: 'x' | 'z',
		w = 0.55,
		h = 0.72
	) => {
		const out = (far: number, a: number, b: number) =>
			along === 'z' ? [x + side * far, y + b, z - side * a] : [x + side * a, y + b, z + side * far];
		const size: [number, number, number] =
			along === 'z' ? [0.08, h * 2 + 0.28, w * 2 + 0.28] : [w * 2 + 0.28, h * 2 + 0.28, 0.08];
		parts.push(box(size, out(0.02, 0, 0) as [number, number, number], trim));
		panes.push([out(0.07, -w, -h), out(0.07, w, -h), out(0.07, w, h), out(0.07, -w, h)]);
	};
	return { panes, add };
}
const SNOWY = '#8496aa';
const corners = (long: number, wide: number, high: number, color = WHITE) =>
	[-1, 1].flatMap((x) =>
		[-1, 1].map((z) =>
			box([0.2, high + 0.6, 0.2], [(x * wide) / 2, high / 2 - 0.3, (z * long) / 2], color)
		)
	);
/** The house where the way begins: red with white corners, a storey and a half, and a veranda with a roof on posts toward −x. No house we know. */
export function home(): Built {
	const [long, wide, high, ridge] = [12, 7.8, 4.2, 7.9];
	const parts = [...shell(long, wide, high, ridge, RED, '#2b2422'), ...corners(long, wide, high)];
	const { panes, add } = windows(parts);
	// Boards stand upright, with a strip over each joint.
	for (let z = -5.6; z <= 5.7; z += 0.56)
		for (const side of [-1, 1])
			parts.push(box([0.05, high + 0.3, 0.06], [(side * wide) / 2, high / 2 - 0.2, z], '#5c1a16'));
	for (const z of [-4.5, -2.6, 2.6, 4.5]) {
		add(-wide / 2, 1.75, z, -1, 'z', 0.55, 0.78);
		add(wide / 2, 1.75, z, 1, 'z', 0.55, 0.78);
	}
	for (const side of [-1, 1]) {
		for (const x of [-2, 2]) add(x, 1.75, (side * long) / 2, side, 'x', 0.55, 0.78);
		for (const x of [-0.75, 0.75]) add(x, 4.9, (side * long) / 2, side, 'x', 0.45, 0.62);
	}
	// The veranda: floor, steps, posts with braces, railing, roof, and a door with a lamp beside it.
	const out = -wide / 2;
	parts.push(
		box([2.3, 0.4, 4.6], [out - 1.15, 0.15, 0], '#7c8894'),
		box([0.5, 0.22, 1.6], [out - 2.5, 0.06, 0], '#8c98a4'),
		box([0.07, 2.15, 1.05], [out - 0.03, 1.42, 0], '#28463b'),
		box([0.1, 2.35, 1.3], [out - 0.01, 1.45, 0], WHITE),
		box([2.6, 0.1, 5], [out - 1.2, 2.98, 0], WHITE),
		box([2.75, 0.2, 5.15], [out - 1.2, 3.13, 0], SNOWY),
		box([0.7, 1.7, 0.7], [0.5, ridge + 0.3, 2.2], '#4a3a36'),
		box([0.85, 0.14, 0.85], [0.5, ridge + 1.2, 2.2], SNOWY)
	);
	for (const z of [-2.2, -0.85, 0.85, 2.2])
		parts.push(box([0.12, 2.65, 0.12], [out - 2.2, 1.65, z], WHITE));
	for (const [z, w] of [
		[-1.52, 1.35],
		[1.52, 1.35]
	] as const) {
		for (const y of [0.62, 1.22]) parts.push(box([0.06, 0.08, w], [out - 2.2, y, z], WHITE));
		for (let k = -3; k <= 3; k++)
			parts.push(box([0.035, 0.6, 0.035], [out - 2.2, 0.92, z + k * 0.19], WHITE));
	}
	for (const z of [-2.25, 2.25])
		for (const y of [0.62, 1.22]) parts.push(box([2.1, 0.08, 0.06], [out - 1.1, y, z], WHITE));
	add(out - 0.02, 2.75, 0, -1, 'z', 0.4, 0.14);
	return { solid: merge(parts), lit: lights(panes) };
}
/** A roof on posts for the car, with a shed at its back. */
export function carport(): Built {
	const parts = [
		box([3.8, 0.16, 6], [0, 2.5, 0], '#33291f'),
		box([4, 0.24, 6.2], [0, 2.7, 0], SNOWY),
		box([3.7, 2.4, 1.4], [0, 1.2, -2.2], RED),
		box([0.05, 2, 0.95], [1.87, 1.05, -2.2], '#3c4c44'),
		...[-1.75, 1.75].flatMap((x) =>
			[-0.4, 2.8].map((z) => box([0.14, 2.6, 0.14], [x, 1.2, z], WHITE))
		),
		// Winter wood under the roof, and a shovel.
		box([0.5, 1.2, 1.9], [-1.4, 0.55, 0.4], '#6b4a2c'),
		box([0.04, 1.3, 0.04], [1.6, 0.7, 0.4], '#8a6a42'),
		box([0.42, 0.4, 0.05], [1.6, 0.2, 0.42], '#a3231c')
	];
	return { solid: merge(parts) };
}
/** Neighbors: red, yellow, gray, or white, each with a porch toward +x. */
export function villa(which: number): Built {
	const [wall, trim, tiles] = [
		[RED, WHITE, '#2b2422'],
		['#8a713f', '#b4bbc2', '#4a2a22'],
		['#59636b', '#aeb6bd', '#22262b'],
		['#939b9f', '#6d7a80', '#3a2320']
	][which];
	const tall = which % 2 ? 5.2 : 3;
	const [long, wide, ridge] = [10.4, 7.2, tall + 2.9];
	const parts = [
		...shell(long, wide, tall, ridge, wall, tiles),
		...corners(long, wide, tall, trim)
	];
	const { panes, add } = windows(parts, trim);
	const floors = which % 2 ? [1.5, 4.1] : [1.5];
	for (const y of floors)
		for (const side of [-1, 1]) {
			for (const z of [-3.7, -1.8, 1.8, 3.7]) {
				// Not everyone is at home.
				if ((which + Math.round(z) + side) % 4 === 0) continue;
				add((side * wide) / 2, y, z, side, 'z');
			}
			for (const x of [-1.8, 1.8]) add(x, y, (side * long) / 2, side, 'x');
		}
	if (floors.length < 2)
		for (const side of [-1, 1]) add(0, 4, (side * long) / 2, side, 'x', 0.45, 0.5);
	parts.push(
		box([1.5, 0.3, 2], [wide / 2 + 0.7, 0.05, 0], '#7e8c9b'),
		box([1.6, 0.1, 2.2], [wide / 2 + 0.75, 2.55, 0], trim),
		box([1.7, 0.18, 2.3], [wide / 2 + 0.75, 2.69, 0], SNOWY),
		box([0.07, 2.1, 1], [wide / 2 + 0.03, 1.2, 0], '#3a2a22'),
		...[-0.95, 0.95].map((z) => box([0.1, 2.4, 0.1], [wide / 2 + 1.4, 1.3, z], trim)),
		box([0.6, 1.4, 0.6], [0.6, ridge + 0.3, 1.4], '#4a3a36')
	);
	return { solid: merge(parts), lit: lights(panes) };
}
/** Where one waits for the bus: glass on three sides, a bench, a light, and the open side toward +x. */
export function hut(): Built {
	const parts = [
		box([1.5, 0.1, 3.4], [0, 2.4, 0], '#3b4249'),
		box([1.6, 0.14, 3.5], [0, 2.52, 0], SNOWY),
		box([0.04, 1.9, 3.2], [-0.66, 1.25, 0], '#3d4b57'),
		...[-1.6, 1.6].map((z) => box([1.2, 1.9, 0.04], [-0.05, 1.25, z], '#3d4b57')),
		...[-0.66, 0.6].flatMap((x) =>
			[-1.6, 1.6].map((z) => box([0.07, 2.4, 0.07], [x, 1.2, z], '#2b3138'))
		),
		box([0.4, 0.06, 2], [-0.4, 0.5, 0], '#6b4a2c')
	];
	return {
		solid: merge(parts),
		lit: lights([
			[
				[0.5, 2.34, -1.2],
				[0.5, 2.34, 1.2],
				[-0.5, 2.34, 1.2],
				[-0.5, 2.34, -1.2]
			]
		])
	};
}
/** One storey of wood under a wide low roof, its door and big windows toward +x, and paper stars in them. */
export function preschool(): Built {
	const [long, wide, high, ridge] = [26, 9.2, 3.3, 5.4];
	const wall = '#77603a';
	const parts = [...shell(long, wide, high, ridge, wall, '#2a2f34'), ...corners(long, wide, high)];
	const { panes, add } = windows(parts);
	for (const z of [-11, -8.4, -5.8, 5.8, 8.4, 11]) {
		add(wide / 2, 1.6, z, 1, 'z', 0.95, 0.85);
		add(-wide / 2, 1.8, z, -1, 'z', 0.8, 0.6);
	}
	for (const z of [-3, 3]) add(wide / 2, 1.75, z, 1, 'z', 0.6, 0.6);
	for (const side of [-1, 1])
		for (const x of [-2.4, 2.4]) add(x, 1.7, (side * long) / 2, side, 'x', 0.8, 0.7);
	for (let z = -12.6; z <= 12.7; z += 0.7)
		for (const side of [-1, 1])
			parts.push(box([0.05, high + 0.3, 0.06], [(side * wide) / 2, high / 2 - 0.2, z], '#655030'));
	const x = wide / 2;
	parts.push(
		// The entrance: a red door under a roof of its own.
		box([2.2, 0.24, 4], [x + 1.1, 0.04, 0], '#7e8c9b'),
		box([0.08, 2.2, 1.6], [x + 0.04, 1.2, 0], '#8c2119'),
		box([2.5, 0.12, 4.4], [x + 1.2, 2.72, 0], WHITE),
		box([2.6, 0.2, 4.5], [x + 1.2, 2.88, 0], SNOWY),
		...[-1.9, 1.9].map((z) => box([0.14, 2.6, 0.14], [x + 2.1, 1.4, z], '#8c2119')),
		// Hooks and mittens drying beside it, as far as one sees from a car.
		...['#1f5aa0', '#d59a16', '#2f7a43', '#a3231c'].map((color, k) =>
			box([0.05, 0.2, 0.13], [x + 0.08, 1.35, 1.15 + k * 0.24], color)
		),
		box([0.7, 0.9, 0.7], [0, ridge + 0.2, -6], '#4a3a36')
	);
	return { solid: merge(parts), lit: lights(panes) };
}
export function yard(kind: Yard['kind']): Built {
	if (kind === 'bales') {
		// Hay in white plastic, as it lies on every farm.
		const parts = [];
		for (const [x, y, z] of [
			[0, 0, 0],
			[0, 0, 1.4],
			[0, 0, 2.8],
			[0, 0, -1.4],
			[0, 0, -2.8],
			[1.35, 0, 0.7],
			[1.35, 0, 2.1],
			[0.1, 1.2, 0.7],
			[0.1, 1.2, 2]
		])
			parts.push(
				paint(
					new CylinderGeometry(0.62, 0.62, 1.25, 12).rotateZ(Math.PI / 2).translate(x, y + 0.6, z),
					'#9fabb8'
				)
			);
		return { solid: merge(parts) };
	}
	const house = kind === 'house';
	const [long, wide, high, ridge] = house ? [10.4, 6.8, 4.3, 7.1] : [17, 9, 4.6, 8.4];
	const parts = shell(long, wide, high, ridge, RED, house ? '#3a2320' : '#22262b');
	for (const x of [-1, 1])
		for (const z of [-1, 1])
			parts.push(
				box([0.2, high + 0.6, 0.2], [(x * wide) / 2, high / 2 - 0.3, (z * long) / 2], WHITE)
			);
	const panes: number[][][] = [];
	const frame = (
		x: number,
		y: number,
		z: number,
		side: number,
		along: 'x' | 'z',
		w = 0.55,
		h = 0.72
	) => {
		// `side`: which way it looks along the other axis.
		const out = (far: number, a: number, b: number) =>
			along === 'z' ? [x + side * far, y + b, z - side * a] : [x + side * a, y + b, z + side * far];
		const size: [number, number, number] =
			along === 'z' ? [0.08, h * 2 + 0.28, w * 2 + 0.28] : [w * 2 + 0.28, h * 2 + 0.28, 0.08];
		parts.push(box(size, out(0.02, 0, 0) as [number, number, number], WHITE));
		panes.push([out(0.07, -w, -h), out(0.07, w, -h), out(0.07, w, h), out(0.07, -w, h)]);
	};
	if (house) {
		for (const side of [-1, 1]) {
			for (const z of [-3.6, -1.6, 1.7, 3.7]) frame((side * wide) / 2, 1.55, z, side, 'z');
			for (const x of [-1.7, 1.7]) frame(x, 1.55, (side * long) / 2, side, 'x');
			frame(0, 4.5, (side * long) / 2, side, 'x', 0.45, 0.6);
		}
		parts.push(box([0.6, 1.5, 0.6], [0.6, ridge + 0.4, 1.4], '#4a3a36'));
		// The porch.
		parts.push(
			box([1.2, 0.3, 2.2], [wide / 2 + 0.55, 0.05, 0.05], '#7e8c9b'),
			box([0.07, 2.1, 1], [wide / 2 + 0.03, 1.1, 0.05], '#3c4c44')
		);
	} else {
		for (const side of [-1, 1]) {
			parts.push(box([0.08, 3.4, 3.6], [(side * wide) / 2, 1.5, 0], '#54201c'));
			for (const z of [-1.8, 1.8])
				parts.push(box([0.1, 3.4, 0.14], [(side * wide) / 2 + side * 0.03, 1.5, z], WHITE));
			frame(0, 5.6, (side * long) / 2, side, 'x', 0.4, 0.4);
		}
	}
	return { solid: merge(parts), lit: lights(panes) };
}
/** A lit window in late December: a cross in it, and seven candles behind. */
export const windowPicture = () =>
	picture(96, 128, (context) => {
		const glow = context.createLinearGradient(0, 0, 0, 128);
		glow.addColorStop(0, '#8a5520');
		glow.addColorStop(1, '#e09a48');
		context.fillStyle = glow;
		context.fillRect(0, 0, 96, 128);
		context.fillStyle = '#6d2c18';
		context.fillRect(0, 0, 13, 128);
		context.fillRect(83, 0, 13, 128);
		context.strokeStyle = '#5b2d12';
		context.lineWidth = 4;
		context.beginPath();
		context.moveTo(18, 118);
		context.lineTo(48, 92);
		context.lineTo(78, 118);
		context.stroke();
		context.fillStyle = '#fff3cf';
		for (let k = 0; k < 7; k++) {
			context.beginPath();
			context.arc(20 + k * 9.4, 106 - (3 - Math.abs(3 - k)) * 8, 3.4, 0, 7);
			context.fill();
		}
		context.fillStyle = '#b9bec2';
		context.fillRect(45, 0, 6, 128);
		context.fillRect(0, 44, 96, 6);
	});

/** Two poles with a beam across, as lines through the woods have them. Three wires hang from it. */
export const PORTAL = { high: 12.4, wires: [-3.6, 0, 3.6], hangs: 1.1 };
export const portal = () => {
	const wood = '#4a3d33';
	return merge([
		...[-1.9, 1.9].map((x) =>
			paint(new CylinderGeometry(0.12, 0.18, 13.4, 8).translate(x, 6.2, 0), wood)
		),
		box([8.4, 0.2, 0.16], [0, PORTAL.high, 0.14], '#5b5e61'),
		box([0.12, 5.2, 0.08], [0, 10, 0.1], wood).rotateZ(0),
		...PORTAL.wires.map((x) =>
			paint(
				new CylinderGeometry(0.07, 0.07, PORTAL.hangs, 7).translate(
					x,
					PORTAL.high - PORTAL.hangs / 2,
					0.14
				),
				'#5a3a2c'
			)
		)
	]);
};
/** Ice with snow blown over it. */
export const icePicture = () =>
	picture(512, 512, (context) => {
		context.fillStyle = '#5c6d80';
		context.fillRect(0, 0, 512, 512);
		for (let k = 0; k < 260; k++) {
			const light = 0.12 + 0.3 * hash(k, 1);
			context.fillStyle = `rgb(172 189 210 / ${light})`;
			context.beginPath();
			context.ellipse(
				hash(k, 2) * 512,
				hash(k, 3) * 512,
				20 + 90 * hash(k, 4),
				5 + 20 * hash(k, 5),
				0.5 + 0.3 * hash(k, 6),
				0,
				7
			);
			context.fill();
		}
		context.strokeStyle = 'rgb(150 170 195 / 0.35)';
		context.lineWidth = 1.2;
		for (let k = 0; k < 16; k++) {
			let [x, y] = [hash(k, 7) * 512, hash(k, 8) * 512];
			context.beginPath();
			context.moveTo(x, y);
			for (let n = 0; n < 9; n++) {
				x += (hash(k, 9) - 0.5) * 60 + (hash(k, n, 10) - 0.5) * 30;
				y += (hash(k, 11) - 0.5) * 60 + (hash(k, n, 12) - 0.5) * 30;
				context.lineTo(x, y);
			}
			context.stroke();
		}
	});

/** A dark spruce for the yard, 3 m high, and its lights in a rising line around it. */
export const yule = () =>
	merge(
		[0, 1, 2, 3, 4].map((k) =>
			paint(
				new ConeGeometry(1.05 - k * 0.19, 1.15, 11, 1, true).translate(0, 0.65 + k * 0.52, 0),
				k % 2 ? '#1d2a1c' : '#223020'
			)
		)
	);
export const yuleLights = () =>
	merge(
		Array.from({ length: 46 }, (_, k) => {
			const t = k / 45;
			const [turn, out] = [t * 34, 1.08 * (1 - t) + 0.05];
			return paint(
				new OctahedronGeometry(0.045).translate(
					Math.cos(turn) * out,
					0.3 + 2.85 * t,
					Math.sin(turn) * out
				),
				'#ffffff'
			);
		})
	);
