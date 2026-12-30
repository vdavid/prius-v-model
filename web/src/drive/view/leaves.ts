/** One picture with all branches, twigs, and barks in it, painted stroke by stroke. So one material does for the whole forest. */
import {
	DataTexture,
	LinearFilter,
	LinearMipmapLinearFilter,
	RGBAFormat,
	SRGBColorSpace
} from 'three';
import { random } from '../random';

const SIZE = 2048;
/** Where each lies in the picture, in pixels: from the left, from the top, how wide, how high. */
const SPOTS = {
	/** From the trunk on the left to the tip on the right: seen from the side, and from above. */
	spruce: [0, 0, 1024, 512],
	spruceTop: [1024, 0, 1024, 512],
	/** A tuft at the end of a branch, and a branch with several. */
	tuft: [0, 512, 512, 512],
	pine: [512, 512, 512, 512],
	/** Twigs that hang down, and ones that go up. */
	hanging: [1024, 512, 512, 1024],
	rising: [1536, 512, 512, 1024],
	juniper: [0, 1024, 512, 512],
	grass: [512, 1024, 512, 512],
	reed: [512, 1536, 384, 512],
	shrub: [1024, 1536, 512, 512],
	birchBark: [0, 1536, 128, 512],
	pineBark: [128, 1536, 128, 512],
	darkBark: [256, 1536, 128, 512],
	grayBark: [384, 1536, 128, 512],
	/** Plain white, for what has its colors at its corners. */
	plain: [1600, 1600, 400, 400]
} as const;
export type Leaf = keyof typeof SPOTS;
/** u and v from 0 to 1 inside of a spot, v going up. */
export function inside(leaf: Leaf, u: number, v: number): [number, number] {
	const [x, y, w, h] = SPOTS[leaf];
	return [(x + 3 + u * (w - 6)) / SIZE, 1 - (y + 3 + (1 - v) * (h - 6)) / SIZE];
}

export function leaves(): DataTexture {
	const canvas = document.createElement('canvas');
	canvas.width = canvas.height = SIZE;
	const pen = canvas.getContext('2d', { willReadFrequently: true })!;
	const next = random(77);
	const between = (a: number, b: number) => a + (b - a) * next();
	const draw = (leaf: Leaf, how: (w: number, h: number) => void) => {
		const [x, y, w, h] = SPOTS[leaf];
		pen.save();
		pen.beginPath();
		pen.rect(x, y, w, h);
		pen.clip();
		pen.translate(x, y);
		pen.lineCap = 'round';
		how(w, h);
		pen.restore();
	};
	const line = (color: string, wide: number, ...points: number[][]) => {
		pen.strokeStyle = color;
		pen.lineWidth = wide;
		pen.beginPath();
		pen.moveTo(points[0][0], points[0][1]);
		if (points.length === 3)
			pen.quadraticCurveTo(points[1][0], points[1][1], points[2][0], points[2][1]);
		else for (const [x, y] of points.slice(1)) pen.lineTo(x, y);
		pen.stroke();
	};
	const green = (dark: number, yellow = 0) => {
		const l = between(0.75, 1.25) * dark;
		return `rgb(${(40 + 22 * yellow) * l} ${(55 + 11 * yellow) * l} ${(36 - 6 * yellow) * l})`;
	};
	const white = () => {
		const l = between(0.86, 1);
		return `rgb(${168 * l} ${186 * l} ${208 * l})`;
	};
	const snow = (x: number, y: number, r: number, flat = 0.55) => {
		pen.fillStyle = white();
		pen.beginPath();
		pen.ellipse(x, y, r, r * flat, between(-0.2, 0.2), 0, 7);
		pen.fill();
	};
	/** A twig with needles on both sides. */
	const twig = (
		x: number,
		y: number,
		angle: number,
		long: number,
		needles: number,
		dark: number
	) => {
		const [cos, sin] = [Math.cos(angle), Math.sin(angle)];
		line('#2c2219', 2.4, [x, y], [x + cos * long, y + sin * long]);
		for (let t = 0; t < long; t += 2.6) {
			const size = needles * Math.min(1, (1.1 - t / long) * 2.2) * between(0.75, 1.1);
			for (const side of [-1, 1]) {
				const a = angle + side * between(0.55, 0.95);
				const [px, py] = [x + cos * t, y + sin * t];
				line(green(dark), 1.7, [px, py], [px + Math.cos(a) * size, py + Math.sin(a) * size]);
			}
		}
	};

	draw('spruce', (w, h) => {
		const stem = (t: number) => h * (0.3 + 0.17 * Math.sin(t * 2.5) - 0.06 * t);
		for (let k = 0; k < 128; k++) {
			const t = 0.03 + 0.95 * ((k + next()) / 128);
			const long =
				h *
				0.6 *
				(1 - 0.8 * t ** 5) *
				Math.sin(Math.PI * Math.min(t * 0.72 + 0.22, 1)) ** 0.8 *
				between(0.55, 1);
			twig(t * w, stem(t), Math.PI / 2 - between(0.05, 0.5), long, 15, 0.62 + 0.5 * t);
		}
		for (let k = 0; k < 40; k++) {
			const t = 0.08 + 0.9 * next();
			twig(t * w, stem(t), -between(0.1, 0.5), between(24, 60), 13, 1.05);
		}
		line('#2b2018', 9, [0, stem(0)], [w * 0.5, stem(0.45) + 10], [w * 0.97, stem(1)]);
		for (let k = 0; k < 270; k++) {
			const t = 0.05 + 0.94 * next();
			snow(t * w, stem(t) - 5 + between(-9, 7), between(6, 19) * (1.1 - 0.4 * t));
		}
		for (let k = 0; k < 170; k++) {
			const t = 0.05 + 0.92 * next();
			snow(t * w, stem(t) + h * 0.45 * next() ** 1.5, between(3, 9));
		}
	});
	draw('spruceTop', (w, h) => {
		const fan = (t: number) =>
			h * 0.47 * Math.sin(Math.PI * Math.min(t * 0.8 + 0.16, 1)) ** 0.9 * (1 - 0.7 * t ** 5);
		for (let k = 0; k < 120; k++) {
			const t = 0.02 + 0.95 * ((k + next()) / 120);
			for (const side of [-1, 1])
				twig(
					t * w,
					h / 2,
					side * between(0.75, 1.15),
					fan(t) * between(0.7, 1.1),
					14,
					0.7 + 0.4 * t
				);
		}
		line('#2b2018', 8, [0, h / 2], [w * 0.97, h / 2]);
		for (let k = 0; k < 520; k++) {
			const t = 0.04 + 0.94 * next();
			snow(t * w, h / 2 + (next() - next()) * fan(t) * 0.9, between(5, 17), 0.75);
		}
	});
	/** Long needles in all directions, and snow on top of them. */
	const tuft = (x: number, y: number, size: number, dark = 1) => {
		for (let k = 0; k < 7; k++) {
			const a = -Math.PI / 2 + between(-1.5, 1.5);
			const long = size * between(0.35, 0.62);
			const [tx, ty] = [x + Math.cos(a) * long, y + Math.sin(a) * long * 0.8];
			line('#3a2a1c', 3, [x, y], [tx, ty]);
			for (let n = 0; n < 110; n++) {
				const t = between(0.35, 1.05);
				const b = a + between(-1.35, 1.35);
				const [px, py] = [x + (tx - x) * t, y + (ty - y) * t];
				const needle = size * between(0.14, 0.27);
				line(
					green(dark * between(0.75, 1.15), 0.55),
					1.8,
					[px, py],
					[px + Math.cos(b) * needle, py + Math.sin(b) * needle]
				);
			}
			if (next() < 0.75)
				for (let n = 0; n < 7; n++)
					snow(
						tx + between(-0.13, 0.13) * size,
						ty + between(-0.09, 0.02) * size,
						size * between(0.025, 0.07)
					);
		}
	};
	draw('tuft', (w, h) => {
		tuft(w * 0.5, h * 0.8, w * 0.62);
		tuft(w * 0.3, h * 0.82, w * 0.42, 0.85);
		tuft(w * 0.7, h * 0.82, w * 0.42, 0.85);
	});
	draw('pine', (w, h) => {
		line('#6b4630', 9, [0, h * 0.75], [w * 0.4, h * 0.8], [w * 0.92, h * 0.5]);
		for (const [x, y, size] of [
			[0.3, 0.72, 0.36],
			[0.5, 0.7, 0.42],
			[0.68, 0.6, 0.42],
			[0.82, 0.5, 0.36],
			[0.45, 0.55, 0.3]
		])
			tuft(x * w, y * h, size * w, 0.95);
	});
	/** Bare twigs that fork. */
	const fork = (
		x: number,
		y: number,
		a: number,
		long: number,
		wide: number,
		color: () => string,
		fall: number,
		deep: number
	) => {
		const bend = a + fall * between(0.4, 1);
		const mid = [x + Math.cos(a) * long * 0.5, y + Math.sin(a) * long * 0.5];
		const end = [mid[0] + Math.cos(bend) * long * 0.5, mid[1] + Math.sin(bend) * long * 0.5];
		line(color(), wide, [x, y], mid, end);
		if (!deep) return end;
		const count = 3 + Math.floor(next() * 3);
		for (let k = 0; k < count; k++) {
			const t = between(0.25, 1);
			const side = next() < 0.5 ? -1 : 1;
			fork(
				x + (end[0] - x) * t,
				y + (end[1] - y) * t,
				bend + side * between(0.25, 0.7),
				long * between(0.35, 0.6),
				Math.max(wide * 0.62, 1.7),
				color,
				fall,
				deep - 1
			);
		}
		return end;
	};
	const frosted = (r: number, g: number, b: number) => () => {
		const l = between(0.7, 1.3);
		return next() < 0.16 ? 'rgb(140 155 175)' : `rgb(${r * l} ${g * l} ${b * l})`;
	};
	draw('hanging', (w, h) => {
		const color = frosted(66, 54, 52);
		for (let k = 0; k < 15; k++) {
			let [x, y] = [w * between(0.12, 0.88), h * between(0.0, 0.3)];
			let a = Math.PI / 2 + between(-0.3, 0.3);
			const steps = 9;
			const long = (h * between(0.45, 0.72)) / steps;
			for (let n = 0; n < steps; n++) {
				const [px, py] = [x + Math.cos(a) * long, y + Math.sin(a) * long];
				line(color(), 4 - n * 0.28, [x, y], [px, py]);
				for (const side of [-1, 1])
					if (next() < 0.55)
						fork(
							px,
							py,
							a + side * between(0.25, 0.6),
							long * between(0.7, 1.4),
							2,
							color,
							side * -0.25,
							1
						);
				[x, y] = [px, py];
				a += between(-0.1, 0.1);
			}
		}
		line(color(), 7, [w * 0.02, h * 0.16], [w * 0.5, h * 0.0], [w * 0.98, h * 0.18]);
	});
	draw('rising', (w, h) => {
		const color = frosted(82, 74, 62);
		for (let k = 0; k < 7; k++)
			fork(
				w * 0.5,
				h * between(0.8, 0.99),
				-Math.PI / 2 + between(-0.5, 0.5),
				h * between(0.45, 0.72),
				6,
				color,
				between(-0.12, 0.12),
				3
			);
	});
	draw('juniper', (w, h) => {
		for (let k = 0; k < 420; k++) {
			const x = w * between(0.14, 0.86);
			const y = h * between(0.24, 0.98);
			if (Math.abs(x / w - 0.5) > 0.31 * ((y / h - 0.2) / 0.8) ** 0.75) continue;
			twig(x, y, -Math.PI / 2 + between(-0.45, 0.45), between(40, 90), 9, between(0.7, 1.1));
			if (next() < 0.3) snow(x + between(-9, 9), y - between(10, 40), between(9, 22));
		}
	});
	const blades = (
		w: number,
		h: number,
		count: number,
		tall: number,
		color: () => string,
		wide: number
	) => {
		for (let k = 0; k < count; k++) {
			const x = w * (0.5 + (next() - next()) * 0.42);
			const lean = (x / w - 0.5) * w * 0.55 + between(-40, 40);
			const top = h * (1 - tall * between(0.45, 1));
			line(
				color(),
				wide,
				[x, h],
				[x + lean * 0.3, (h + top) / 2],
				[x + lean, top + Math.abs(lean) * 0.4]
			);
		}
	};
	const straw = () => {
		const l = between(0.65, 1.15);
		return next() < 0.14 ? white() : `rgb(${128 * l} ${108 * l} ${74 * l})`;
	};
	draw('grass', (w, h) => blades(w, h, 120, 0.86, straw, 3));
	draw('reed', (w, h) => {
		blades(w, h, 60, 0.9, straw, 4);
		for (let k = 0; k < 13; k++) {
			const [x, y] = [w * between(0.18, 0.82), h * between(0.04, 0.25)];
			line('rgb(120 100 70)', 4, [x + between(-14, 14), h], [x, y + 30]);
			for (let n = 0; n < 26; n++)
				line(straw(), 3, [x, y + n * 2], [x + between(4, 26), y + n * 2 + between(6, 22)]);
		}
	});
	draw('shrub', (w, h) => {
		const color = () =>
			next() < 0.5
				? green(0.8, 0.8)
				: `rgb(${between(60, 90)} ${between(44, 60)} ${between(36, 46)})`;
		for (let k = 0; k < 44; k++)
			fork(
				w * between(0.2, 0.8),
				h * between(0.93, 1),
				-Math.PI / 2 + between(-0.7, 0.7),
				h * between(0.18, 0.42),
				3.4,
				color,
				between(-0.2, 0.2),
				2
			);
		for (let k = 0; k < 150; k++) {
			const x = w * (0.5 + (next() - next()) * 0.36);
			snow(x, h * (0.98 - 0.28 * next() * (1 - Math.abs(x / w - 0.5) * 1.6)), between(6, 17));
		}
	});
	const bark = (leaf: Leaf, color: (v: number) => string, marks: (w: number, h: number) => void) =>
		draw(leaf, (w, h) => {
			for (let y = 0; y < h; y += 2) {
				pen.fillStyle = color(1 - y / h);
				pen.fillRect(0, y, w, 2);
			}
			marks(w, h);
			// Snow that the wind has blown onto one side.
			for (let k = 0; k < 90; k++) {
				pen.fillStyle = `rgb(165 182 204 / ${between(0.2, 0.75)})`;
				pen.fillRect(
					w * (0.12 + 0.16 * (next() - 0.5)),
					h * next(),
					between(4, 15),
					between(5, 20)
				);
			}
		});
	const mix = (a: number[], b: number[], t: number) =>
		`rgb(${a.map((one, k) => one + (b[k] - one) * t).join(' ')})`;
	bark(
		'birchBark',
		() => mix([168, 172, 172], [138, 140, 140], next()),
		(w, h) => {
			for (let k = 0; k < 150; k++) {
				pen.fillStyle = `rgb(30 28 28 / ${between(0.4, 0.95)})`;
				const low = next() ** 1.7;
				pen.fillRect(w * next(), h * (1 - low), between(6, 34), between(1.5, 4 + 8 * (1 - low)));
			}
			pen.fillStyle = 'rgb(35 32 31 / 0.75)';
			for (let k = 0; k < 60; k++)
				pen.fillRect(w * next(), h * (1 - 0.1 * next()), between(6, 22), between(8, 30));
		}
	);
	const cracks = (dark: string, count: number) => (w: number, h: number) => {
		for (let k = 0; k < count; k++) {
			const [x, y] = [w * next(), h * next()];
			line(dark, between(1, 3), [x, y], [x + between(-5, 5), y + between(10, 40)]);
		}
	};
	// Gray and thick below, orange and thin above.
	bark(
		'pineBark',
		(v) =>
			mix(
				[72, 58, 50],
				[158, 92, 50],
				Math.min(Math.max((v - 0.3) / 0.35, 0), 1) * between(0.8, 1)
			),
		cracks('rgb(36 26 22 / 0.6)', 330)
	);
	bark(
		'darkBark',
		() => mix([58, 50, 45], [80, 70, 62], next()),
		cracks('rgb(24 20 18 / 0.7)', 300)
	);
	bark(
		'grayBark',
		() => mix([112, 114, 112], [136, 136, 130], next()),
		cracks('rgb(52 50 50 / 0.6)', 260)
	);
	draw('plain', (w, h) => {
		pen.fillStyle = '#ffffff';
		pen.fillRect(0, 0, w, h);
	});

	// Where nothing is painted, the color of what's near goes on, or edges would get dark rims.
	const { data } = pen.getImageData(0, 0, SIZE, SIZE);
	for (const [x, y, w, h] of Object.values(SPOTS)) {
		const sum = [0, 0, 0, 0];
		for (let v = y; v < y + h; v += 3)
			for (let u = x; u < x + w; u += 3) {
				const k = (v * SIZE + u) * 4;
				if (data[k + 3] < 200) continue;
				for (let n = 0; n < 3; n++) sum[n] += data[k + n];
				sum[3]++;
			}
		for (let v = y; v < y + h; v++)
			for (let u = x; u < x + w; u++) {
				const k = (v * SIZE + u) * 4;
				if (data[k + 3] > 8) continue;
				for (let n = 0; n < 3; n++) data[k + n] = sum[n] / (sum[3] || 1);
			}
	}
	// A data texture has its first row at the bottom.
	const turned = new Uint8Array(data.length);
	for (let y = 0; y < SIZE; y++)
		turned.set(data.subarray(y * SIZE * 4, (y + 1) * SIZE * 4), (SIZE - 1 - y) * SIZE * 4);
	const texture = new DataTexture(turned, SIZE, SIZE, RGBAFormat);
	texture.colorSpace = SRGBColorSpace;
	texture.generateMipmaps = true;
	texture.minFilter = LinearMipmapLinearFilter;
	texture.magFilter = LinearFilter;
	texture.anisotropy = 4;
	texture.needsUpdate = true;
	return texture;
}
