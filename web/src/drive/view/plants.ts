/** Trees, houses, and bales, as shapes with colors in them. */
import {
	BufferAttribute,
	Color,
	ConeGeometry,
	CylinderGeometry,
	IcosahedronGeometry,
	type BufferGeometry,
	type Vector3
} from 'three';
import { hash, random } from '../random';
import type { TreeKind, Yard } from '../land';
import { box, faces, merge, paint, picture } from './shapes';

const snow = new Color('#8fa0b4');
const tint = (base: string, white: (at: Vector3) => number) => {
	const color = new Color(base);
	return (at: Vector3) => color.clone().lerp(snow, white(at));
};

function spruce() {
	const next = random(3);
	const parts = [paint(new CylinderGeometry(0.1, 0.17, 2, 6).translate(0, 1, 0), '#2c211a')];
	const tiers = 6;
	for (let k = 0; k < tiers; k++) {
		const t = k / tiers;
		const [wide, high] = [2.15 * (1 - t) ** 0.85 + 0.25, 3.3 - 1.1 * t];
		const cone = new ConeGeometry(wide, high, 9, 1, true, next() * 6);
		const at = cone.getAttribute('position');
		// The rim hangs unevenly, as branches do.
		for (let n = 0; n < at.count; n++)
			if (at.getY(n) < 0) {
				const way = 0.78 + 0.4 * hash(Math.round(at.getX(n) * 50), Math.round(at.getZ(n) * 50), k);
				at.setXYZ(n, at.getX(n) * way, at.getY(n) - 0.35 * (way - 0.9), at.getZ(n) * way);
			}
		const middle = 1.9 + t * 9.6;
		cone.translate(0, middle, 0);
		parts.push(
			paint(
				cone,
				tint(k % 2 ? '#1b2a18' : '#22331d', (p) =>
					p.y < middle ? 0.4 * hash(p.x * 90, p.z * 90, k) : 0.03
				)
			)
		);
	}
	return merge(parts);
}
function pine() {
	const parts = [
		paint(new CylinderGeometry(0.11, 0.2, 9, 7).translate(0, 4.5, 0), (at: Vector3) =>
			new Color('#33271f').lerp(new Color('#7a4a2c'), Math.min(at.y / 9, 1))
		)
	];
	const crowns: number[][] = [
		[0, 9.6, 0, 1.9],
		[0.9, 8.4, 0.4, 1.35],
		[-0.8, 8.1, -0.5, 1.3],
		[0.1, 10.9, -0.2, 1.2]
	];
	for (const [x, y, z, size] of crowns)
		parts.push(
			paint(
				new IcosahedronGeometry(size, 1).scale(1, 0.55, 1).translate(x, y, z),
				tint('#27361f', (at) => (at.y > y + size * 0.2 ? 0.42 : 0.02))
			)
		);
	return merge(parts);
}
function birch() {
	const next = random(8);
	const bark = (at: Vector3) =>
		new Color(hash(Math.round(at.y * 3), Math.round(at.x * 40), 2) < 0.2 ? '#2a2c2f' : '#9aa1a6');
	const parts = [paint(new CylinderGeometry(0.05, 0.14, 9, 6, 9).translate(0, 4.5, 0), bark)];
	for (let k = 0; k < 13; k++) {
		const long = 2.6 - k * 0.13;
		const branch = new CylinderGeometry(0.008, 0.035, long, 3).translate(0, long / 2, 0);
		branch
			.rotateZ(0.55 + next() * 0.35)
			.rotateY(next() * 6.28)
			.translate(0, 2.8 + k * 0.48, 0);
		parts.push(paint(branch, '#4a4344'));
	}
	return merge(parts);
}
export const TREES: Record<TreeKind, () => BufferGeometry> = { spruce, pine, birch };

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
