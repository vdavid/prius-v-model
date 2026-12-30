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
export function yard(kind: Yard['kind']): { solid: BufferGeometry; lit?: BufferGeometry } {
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
	const lit = faces(panes, '#ffffff');
	const uv = panes
		.flatMap(() => [
			[0, 0],
			[1, 0],
			[1, 1],
			[0, 0],
			[1, 1],
			[0, 1]
		])
		.flat();
	lit.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
	return { solid: merge(parts), lit };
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
