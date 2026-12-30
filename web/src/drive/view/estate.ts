/**
 * A big estate as half of Sweden drives it, drawn by us after photos and published sizes (4.94 m long, 1.88 m wide, 1.48 m high): one smooth
 * body, with windows, lamps, and gaps painted on. The police have the same one, in white with blue and yellow.
 */
import { BufferAttribute, BufferGeometry, Vector3, type CanvasTexture } from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { hash } from '../random';
import { picture } from './shapes';

export const LONG = 4.94;
/** Where the axles are, from the middle. */
export const AXLES = [1.6, -1.34];
export const WHEEL = 0.35;

/** Values along the car, joined softly. */
function along(points: [z: number, value: number][]) {
	return (z: number) => {
		let k = 0;
		while (k < points.length - 2 && points[k + 1][0] > z) k++;
		const slope = (n: number) => {
			const [a, b] = [points[Math.max(n - 1, 0)], points[Math.min(n + 1, points.length - 1)]];
			return (b[1] - a[1]) / (b[0] - a[0]);
		};
		const [[z0, v0], [z1, v1]] = [points[k], points[k + 1]];
		const long = z1 - z0;
		const t = Math.min(Math.max((z - z0) / long, 0), 1);
		const [t2, t3] = [t * t, t * t * t];
		return (
			v0 * (2 * t3 - 3 * t2 + 1) +
			slope(k) * long * (t3 - 2 * t2 + t) +
			v1 * (3 * t2 - 2 * t3) +
			slope(k + 1) * long * (t3 - t2)
		);
	};
}
const top = along([
	[2.47, 0.66],
	[2.4, 0.8],
	[2.2, 0.87],
	[1.6, 0.95],
	[1.0, 1.02],
	[0.6, 1.2],
	[0.15, 1.395],
	[-0.4, 1.465],
	[-1.2, 1.455],
	[-1.95, 1.385],
	[-2.2, 1.21],
	[-2.38, 1.03],
	[-2.47, 0.8]
]);
const belt = along([
	[2.47, 0.62],
	[2.4, 0.73],
	[2.2, 0.8],
	[1.6, 0.89],
	[1.0, 0.955],
	[0, 0.985],
	[-1.4, 1.02],
	[-2.2, 1.04],
	[-2.38, 0.98],
	[-2.47, 0.76]
]);
const low = along([
	[2.47, 0.3],
	[2.3, 0.2],
	[1.6, 0.19],
	[-1.4, 0.2],
	[-2.2, 0.25],
	[-2.47, 0.36]
]);
const wide = along([
	[2.47, 0.66],
	[2.38, 0.79],
	[2.2, 0.875],
	[1.7, 0.93],
	[0.8, 0.925],
	[-1.4, 0.935],
	[-2.1, 0.9],
	[-2.38, 0.83],
	[-2.47, 0.76]
]);
const roof = along([
	[2.47, 0.6],
	[2.2, 0.74],
	[1.6, 0.8],
	[1.0, 0.79],
	[0.6, 0.7],
	[0.15, 0.605],
	[-0.4, 0.59],
	[-1.2, 0.585],
	[-1.95, 0.57],
	[-2.2, 0.65],
	[-2.38, 0.74],
	[-2.47, 0.7]
]);

/** Half a slice, from the middle below to the middle above. */
function slice(z: number): [number, number][] {
	const [t, b, l, w, r] = [top(z), belt(z), low(z), wide(z), roof(z)];
	const tall = t - b;
	const glass = (part: number): [number, number] => [
		w * 0.955 + (r - w * 0.955) * part + 0.05 * Math.sin(Math.PI * part) * Math.min(tall * 2, 1),
		b + (tall - 0.03) * part
	];
	return [
		[0, l],
		[w * 0.86, l],
		[w * 0.965, l + 0.05],
		[w * 0.99, l + (b - l) * 0.3],
		[w, l + (b - l) * 0.55],
		[w * 0.995, l + (b - l) * 0.78],
		[w * 0.975, l + (b - l) * 0.94],
		[w * 0.955, b],
		glass(0.35),
		glass(0.7),
		[r, t - 0.03],
		[r * 0.93, t - 0.006],
		[r * 0.6, t + 0.012],
		[0, t + 0.018]
	];
}

/** The picture's pixels: both sides, the top, and the two ends, at so many a meter. */
const SCALE = 260;
const [WIDE, HIGH] = [1820, 1344];
const PLACES = {
	left: [0, 0],
	right: [0, 416],
	top: [0, 832],
	front: [1310, 0],
	rear: [1310, 416]
};
type Place = keyof typeof PLACES;
/** Meters to pixels. The left side has its nose on the left. */
function spot(place: Place, x: number, y: number, z: number): [number, number] {
	const [u, v] = PLACES[place];
	switch (place) {
		case 'left':
			return [u + (2.5 - z) * SCALE, v + (1.55 - y) * SCALE];
		case 'right':
			return [u + (2.5 + z) * SCALE, v + (1.55 - y) * SCALE];
		case 'top':
			return [u + (2.5 - z) * SCALE, v + (0.97 - x) * SCALE];
		case 'front':
			return [u + (0.97 + x) * SCALE, v + (1.55 - y) * SCALE];
		case 'rear':
			return [u + (0.97 - x) * SCALE, v + (1.55 - y) * SCALE];
	}
}

export function estateShape(): BufferGeometry {
	const stops = [
		2.47, 2.455, 2.43, 2.38, 2.3, 2.2, 2.05, 1.85, 1.6, 1.3, 1.1, 1.0, 0.92, 0.75, 0.55, 0.35, 0.2,
		0.1, 0, -0.2, -0.5, -0.9, -1.3, -1.65, -1.88, -1.98, -2.1, -2.22, -2.32, -2.39, -2.44, -2.47
	];
	const rows = stops.map((z) => {
		const half = slice(z);
		const mirrored = half
			.slice(1, -1)
			.reverse()
			.map(([x, y]) => [-x, y]);
		return [...half, ...mirrored].map(([x, y]) => new Vector3(x, y, z));
	});
	const at: number[] = [];
	/** Per triangle: it belongs to the roof, the hood, or the glass between them. */
	const above: boolean[] = [];
	const face = (...corners: Vector3[]) => corners.forEach((one) => at.push(one.x, one.y, one.z));
	const round = rows[0].length;
	for (let k = 0; k < rows.length - 1; k++)
		for (let n = 0; n < round; n++) {
			const m = (n + 1) % round;
			const [a, b, c, d] = [rows[k][n], rows[k][m], rows[k + 1][m], rows[k + 1][n]];
			// From the roof's edge over the middle to the other edge.
			above.push(n >= 10 && n < 16, n >= 10 && n < 16);
			face(a, c, b);
			face(a, d, c);
		}
	for (const [row, front] of [
		[rows[0], true],
		[rows.at(-1)!, false]
	] as const) {
		const middle = row.reduce((sum, one) => sum.add(one), new Vector3()).divideScalar(round);
		for (let n = 0; n < round; n++) {
			const [a, b] = [row[n], row[(n + 1) % round]];
			if (front) face(middle, a, b);
			else face(middle, b, a);
		}
	}
	const soft = new BufferGeometry();
	soft.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));

	const smooth = mergeVertices(soft);
	smooth.computeVertexNormals();
	const flat = smooth.toNonIndexed();
	const [spots, normals] = [flat.getAttribute('position'), flat.getAttribute('normal')];
	const uv = new Float32Array(spots.count * 2);
	const [a, b, c, n] = [new Vector3(), new Vector3(), new Vector3(), new Vector3()];
	for (let k = 0; k < spots.count; k += 3) {
		a.fromBufferAttribute(spots, k);
		b.fromBufferAttribute(spots, k + 1);
		c.fromBufferAttribute(spots, k + 2);
		n.crossVectors(b.clone().sub(a), c.clone().sub(a)).normalize();
		const place: Place =
			n.z > 0.62 && a.z > 2
				? 'front'
				: n.z < -0.75 && a.z < -2
					? 'rear'
					: above[k / 3]
						? 'top'
						: n.x > 0
							? 'left'
							: 'right';
		[a, b, c].forEach((one, m) => {
			const [u, v] = spot(place, one.x, one.y, one.z);
			uv.set([u / WIDE, 1 - v / HIGH], (k + m) * 2);
		});
	}
	flat.setAttribute('uv', new BufferAttribute(uv, 2));
	flat.setAttribute('normal', normals);
	return flat;
}

const [BLUE, YELLOW, GLASS, GAP, BLACK] = ['#0b4f9c', '#c3d912', '#0b1017', '#5d666f', '#14171b'];
/** `police`: with their pattern. Without it, the paint is white and gets its color from the material. */
export function estatePicture(police: boolean): CanvasTexture {
	return picture(WIDE, HIGH, (context) => {
		const paint = police ? '#dfe4ea' : '#ffffff';
		context.fillStyle = paint;
		context.fillRect(0, 0, WIDE, HIGH);
		const area = (place: Place, color: string, points: number[][]) => {
			context.fillStyle = color;
			context.beginPath();
			for (const [p, q] of points) {
				const side = place === 'left' || place === 'right';
				const end = place === 'front' || place === 'rear';
				const [u, v] = side
					? spot(place, 0, q, p)
					: end
						? spot(place, p, q, 0)
						: spot(place, q, 0, p);
				context.lineTo(u, v);
			}
			context.closePath();
			context.fill();
		};
		const square = (place: Place, color: string, a: number, b: number, c: number, d: number) =>
			area(place, color, [
				[a, c],
				[b, c],
				[b, d],
				[a, d]
			]);
		const write = (text: string, place: Place, p: number, q: number, size: number, turn = 0) => {
			const side = place === 'left' || place === 'right';
			const [u, v] = side
				? spot(place, 0, q, p)
				: place === 'top'
					? spot(place, q, 0, p)
					: spot(place, p, q, 0);
			context.save();
			context.translate(u, v);
			context.rotate(turn);
			context.font = `800 ${size * SCALE * 1.36}px "Hanken Grotesk", Arial, sans-serif`;
			context.textAlign = 'center';
			context.textBaseline = 'middle';
			context.fillStyle = BLUE;
			context.fillText(text, 0, 0);
			context.restore();
		};
		for (const side of ['left', 'right'] as const) {
			if (police) {
				square(side, BLUE, 2.4, 1.3, 0.78, 0.98);
				area(side, paint, [
					[2.4, 0.7],
					[1.2, 0.7],
					[1.2, 0.86],
					[1.7, 0.84],
					[2.4, 0.76]
				]);
				square(side, YELLOW, 2.5, 1.95, 0.46, 0.66);
				square(side, YELLOW, 1.24, 0.9, 0.3, 0.93);
				square(side, BLUE, 0.9, 0.3, 0.3, 0.58);
				square(side, YELLOW, 0.3, -0.2, 0.3, 0.58);
				square(side, BLUE, -0.2, -0.98, 0.3, 0.58);
				square(side, YELLOW, -1.2, -1.92, 0.74, 1.0);
				square(side, BLUE, -1.92, -2.5, 0.7, 1.0);
				square(side, YELLOW, -1.75, -2.5, 0.42, 0.7);
				area(side, YELLOW, [
					[1.02, 1.0],
					[0.1, 1.42],
					[-0.4, 1.5],
					[-2.1, 1.5],
					[-2.3, 1.0]
				]);
			}
			// Windows in one band, and the pillars between them.
			area(side, GLASS, [
				[0.83, 1.02],
				[0.7, 1.07],
				[0.06, 1.35],
				[-0.4, 1.4],
				[-1.4, 1.39],
				[-1.9, 1.32],
				[-2.08, 1.1],
				[-1.95, 1.055]
			]);
			for (const [z, slope] of [
				[-0.18, 0.02],
				[-1.13, 0.05]
			])
				area(side, police ? YELLOW : '#20252b', [
					[z + 0.05, 1.02],
					[z - 0.05, 1.02],
					[z - 0.05 - slope, 1.42],
					[z + 0.05 - slope, 1.42]
				]);
			// Doors.
			context.strokeStyle = GAP;
			context.lineWidth = 2.5;
			for (const line of [
				[
					[0.98, 0.96],
					[0.93, 0.7],
					[0.93, 0.34],
					[-0.15, 0.32],
					[-0.18, 1.0]
				],
				[
					[-0.15, 0.32],
					[-0.9, 0.33],
					[-1.08, 0.75],
					[-1.14, 1.0]
				],
				[
					[1.98, 0.42],
					[2.02, 0.62]
				]
			]) {
				context.beginPath();
				for (const [z, y] of line) context.lineTo(...spot(side, 0, y, z));
				context.stroke();
			}
			for (const z of [0.0, -0.95]) {
				square(side, GAP, z + 0.02, z - 0.19, 0.865, 0.895);
				square(side, police ? '#f2f5f8' : '#e8ecef', z + 0.02, z - 0.19, 0.872, 0.897);
			}
			square(side, BLACK, 2.5, -2.5, 0.1, 0.27);
			for (const z of AXLES) {
				context.fillStyle = '#07090b';
				context.beginPath();
				context.arc(...spot(side, 0, WHEEL, z), 0.4 * SCALE, 0, 7);
				context.fill();
			}
			// Lamps go around both corners.
			area(side, '#101419', [
				[2.5, 0.64],
				[2.12, 0.7],
				[2.05, 0.79],
				[2.5, 0.77]
			]);
			area(side, '#e9eef5', [
				[2.5, 0.69],
				[2.18, 0.725],
				[2.18, 0.74],
				[2.5, 0.715]
			]);
			area(side, '#7d1210', [
				[-2.27, 0.8],
				[-2.5, 0.8],
				[-2.5, 1.04],
				[-2.2, 1.36],
				[-2.12, 1.36],
				[-2.31, 1.0]
			]);
			if (police) {
				write('POLIS', side, 0.4, 0.75, 0.19);
				// A small crest: a shield under a crown.
				const [u, v] = spot(side, 0, 0.78, -0.62);
				context.fillStyle = '#d8a417';
				context.beginPath();
				context.ellipse(u, v, 17, 24, 0, 0, 7);
				context.fill();
				context.fillRect(u - 11, v - 38, 22, 13);
				context.fillStyle = BLUE;
				context.beginPath();
				context.ellipse(u, v + 2, 11, 16, 0, 0, 7);
				context.fill();
			}
		}
		if (police) {
			for (const x of [-1, 1]) {
				area('top', BLUE, [
					[2.25, x * 0.62],
					[1.0, x * 0.5],
					[0.9, x * 0.98],
					[2.45, x * 0.98]
				]);
				area('top', paint, [
					[2.3, x * 0.685],
					[1.0, x * 0.63],
					[1.0, x * 0.66],
					[2.3, x * 0.71]
				]);
				square('top', YELLOW, 0.95, -2.5, x * 0.55, x * 0.98);
			}
			square('top', YELLOW, 0.16, 0.05, -0.98, 0.98);
			write('POLIS', 'top', 1.72, 0, 0.22, Math.PI / 2);
		}
		// Windshield, sunroof or not, and the rear window.
		area('top', GLASS, [
			[1.0, 0.7],
			[0.98, 0],
			[1.0, -0.7],
			[0.16, -0.545],
			[0.13, 0],
			[0.16, 0.545]
		]);
		if (!police) square('top', GLASS, -0.1, -0.95, -0.42, 0.42);
		area('top', GLASS, [
			[-2.03, 0.5],
			[-2.03, -0.5],
			[-2.36, -0.62],
			[-2.36, 0.62]
		]);
		context.strokeStyle = GAP;
		context.lineWidth = 2.5;
		context.strokeRect(...spot('top', 0.72, 0, 2.26), 1.2 * SCALE, 1.44 * SCALE);

		const plate = (place: Place, y: number) => {
			square(place, '#1a1d22', -0.275, 0.275, y - 0.07, y + 0.07);
			square(place, '#dfe4e8', -0.26, 0.26, y - 0.055, y + 0.055);
			square(
				place,
				'#123f8f',
				place === 'front' ? -0.26 : 0.26,
				place === 'front' ? -0.225 : 0.225,
				y - 0.055,
				y + 0.055
			);
			// Nobody's number: only marks.
			for (let k = 0; k < 6; k++)
				square(place, '#1a1d22', -0.17 + k * 0.065, -0.125 + k * 0.065, y - 0.032, y + 0.032);
		};
		if (police)
			for (const x of [-1, 1]) {
				square('front', YELLOW, x * 0.5, x * 0.97, 0.46, 0.65);
				square('front', BLUE, x * 0.5, x * 0.97, 0.36, 0.46);
			}
		area('front', '#0a0c0f', [
			[-0.4, 0.74],
			[0.4, 0.74],
			[0.44, 0.66],
			[0.36, 0.5],
			[-0.36, 0.5],
			[-0.44, 0.66]
		]);
		for (let k = -10; k <= 10; k++)
			square('front', '#59626b', k * 0.036 - 0.005, k * 0.036 + 0.005, 0.52, 0.725);
		area('front', '#aab3bb', [
			[-0.33, 0.735],
			[-0.29, 0.735],
			[0.33, 0.505],
			[0.29, 0.505]
		]);
		context.fillStyle = '#aab3bb';
		context.beginPath();
		context.arc(...spot('front', 0, 0.62, 0), 17, 0, 7);
		context.fill();
		for (const x of [-1, 1]) {
			area('front', '#101419', [
				[x * 0.45, 0.77],
				[x * 0.97, 0.79],
				[x * 0.97, 0.66],
				[x * 0.5, 0.64]
			]);
			square('front', '#e9eef5', x * 0.5, x * 0.97, 0.7, 0.718);
			area('front', BLACK, [
				[x * 0.5, 0.36],
				[x * 0.9, 0.4],
				[x * 0.88, 0.27],
				[x * 0.55, 0.27]
			]);
		}
		square('front', BLACK, -0.45, 0.45, 0.27, 0.38);
		plate('front', 0.44);

		if (police) {
			square('rear', BLUE, -0.97, -0.5, 0.42, 0.7);
			square('rear', YELLOW, -0.5, 0, 0.42, 0.7);
			square('rear', BLUE, 0, 0.5, 0.42, 0.7);
			square('rear', YELLOW, 0.5, 0.97, 0.42, 0.7);
			square('rear', paint, -0.36, 0.36, 0.5, 0.95);
			write('POLIS', 'rear', 0, 0.86, 0.12);
		}
		for (const x of [-1, 1])
			area('rear', '#7d1210', [
				[x * 0.5, 0.86],
				[x * 0.97, 0.8],
				[x * 0.97, 1.1],
				[x * 0.72, 1.1],
				[x * 0.7, 0.93],
				[x * 0.5, 0.92]
			]);
		plate('rear', 0.7);
		square('rear', BLACK, -0.97, 0.97, 0.1, 0.4);
		// Winter: salt and slush, more of it further down.
		for (const side of ['left', 'right'] as const)
			for (let k = 0; k < 1500; k++) {
				const y = 0.2 + 0.55 * hash(k, 51) ** 2.2;
				const [u, v] = spot(side, 0, y, 2.4 - 4.8 * hash(k, 52));
				context.fillStyle = `rgb(150 156 164 / ${0.16 * hash(k, 53)})`;
				context.fillRect(u, v, 3 + 8 * hash(k, 54), 2 + 3 * hash(k, 55));
			}
	});
}
