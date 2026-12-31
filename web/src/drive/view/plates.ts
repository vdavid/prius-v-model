/**
 * The route's own signs, drawn by us after the shapes, colors, and proportions of Transportstyrelsen's rules (TSFS 2019:74). All names on them are
 * made up: there's no such town, village, or street.
 */
import type { CanvasTexture } from 'three';
import type { Leg, RouteSign } from '../route';
import { picture } from './shapes';

type Pen = CanvasRenderingContext2D;
export interface Plate {
	/** Its size, and how high its middle is, in meters. */
	wide: number;
	high: number;
	up: number;
	draw: () => CanvasTexture;
}
const [BLUE, GREEN, RED, YELLOW, WHITE, BLACK] = [
	'#0f4796',
	'#0a7a58',
	'#c4161c',
	'#f3c112',
	'#eef2f5',
	'#111111'
];
const shape = (pen: Pen, points: number[][]) => {
	pen.beginPath();
	for (const [x, y] of points) pen.lineTo(x, y);
	pen.closePath();
	pen.fill();
};
const line = (pen: Pen, wide: number, points: number[][]) => {
	pen.lineWidth = wide;
	pen.beginPath();
	for (const [x, y] of points) pen.lineTo(x, y);
	pen.stroke();
};
const dot = (pen: Pen, x: number, y: number, r: number) => {
	pen.beginPath();
	pen.arc(x, y, r, 0, 7);
	pen.fill();
};
/** A board with round corners and an edge in another color. */
function board(pen: Pen, w: number, h: number, inside: string, edge: string, rim = 6) {
	pen.fillStyle = edge;
	pen.beginPath();
	pen.roundRect(1, 1, w - 2, h - 2, 14);
	pen.fill();
	pen.fillStyle = inside;
	pen.beginPath();
	pen.roundRect(rim, rim, w - 2 * rim, h - 2 * rim, 10);
	pen.fill();
}
function write(pen: Pen, text: string, x: number, y: number, size: number, color = WHITE) {
	pen.fillStyle = color;
	pen.font = `700 ${size}px "Hanken Grotesk", sans-serif`;
	pen.letterSpacing = `${size * 0.09}px`;
	pen.textBaseline = 'middle';
	pen.textAlign = 'left';
	pen.fillText(text, x, y);
}
/** An arrow of a guide sign, up or to a side. */
function arrow(
	pen: Pen,
	x: number,
	y: number,
	way: 'left' | 'right' | 'up' | 'slant',
	color = WHITE
) {
	pen.save();
	pen.translate(x, y);
	pen.rotate({ up: 0, right: Math.PI / 2, left: -Math.PI / 2, slant: 0.65 }[way]);
	pen.strokeStyle = color;
	pen.lineCap = 'butt';
	pen.lineJoin = 'miter';
	line(pen, 11, [
		[0, 34],
		[0, -28]
	]);
	line(pen, 11, [
		[-21, -6],
		[0, -29],
		[21, -6]
	]);
	pen.restore();
}
const triangle = (pen: Pen, size: number, color: string, down = false) => {
	const y = down ? 110 : 146;
	pen.fillStyle = pen.strokeStyle = color;
	pen.lineJoin = 'round';
	pen.lineWidth = 18;
	pen.beginPath();
	for (let k = 0; k < 3; k++) {
		const angle = (down ? 1 : -1) * (Math.PI / 2) + (k * Math.PI * 2) / 3;
		pen.lineTo(128 + Math.cos(angle) * size, y + Math.sin(angle) * size);
	}
	pen.closePath();
	pen.fill();
	pen.stroke();
};
const warning = (symbol: (pen: Pen) => void): Plate => ({
	wide: 0.95,
	high: 0.95,
	up: 2.35,
	draw: () =>
		picture(256, 256, (pen) => {
			triangle(pen, 122, YELLOW);
			triangle(pen, 116, RED);
			triangle(pen, 82, YELLOW);
			pen.fillStyle = pen.strokeStyle = BLACK;
			pen.lineCap = pen.lineJoin = 'round';
			symbol(pen);
		})
});
/** Roofs, a church, and a tower. */
const town = (over: boolean): Plate => ({
	wide: 1.5,
	high: 0.75,
	up: 2.3,
	draw: () =>
		picture(512, 256, (pen) => {
			board(pen, 512, 256, '#ffffff', WHITE, 5);
			pen.strokeStyle = BLACK;
			pen.lineWidth = 6;
			pen.beginPath();
			pen.roundRect(12, 12, 488, 232, 12);
			pen.stroke();
			pen.fillStyle = BLACK;
			shape(pen, [
				[16, 238],
				[16, 150],
				[62, 118],
				[108, 150],
				[118, 150],
				[164, 30],
				[208, 150],
				[208, 172],
				[232, 172],
				[232, 146],
				[250, 132],
				[290, 132],
				[306, 146],
				[306, 172],
				[326, 172],
				[326, 138],
				[362, 110],
				[400, 138],
				[416, 138],
				[416, 84],
				[482, 84],
				[482, 168],
				[496, 168],
				[496, 238]
			]);
			if (!over) return;
			pen.strokeStyle = RED;
			pen.lineCap = 'butt';
			line(pen, 22, [
				[14, 240],
				[498, 16]
			]);
		})
});
const motorway = (over: boolean): Plate => ({
	wide: 1.15,
	high: 1.5,
	up: 2.6,
	draw: () =>
		picture(384, 512, (pen) => {
			board(pen, 384, 512, GREEN, WHITE, 8);
			pen.fillStyle = WHITE;
			// Two lanes that run under a bridge.
			for (const side of [-1, 1]) {
				const at = (x: number) => 192 + side * x;
				shape(pen, [
					[at(8), 244],
					[at(46), 244],
					[at(82), 476],
					[at(8), 476]
				]);
				shape(pen, [
					[at(8), 44],
					[at(20), 44],
					[at(36), 188],
					[at(8), 188]
				]);
			}
			pen.fillRect(38, 200, 308, 18);
			pen.fillRect(84, 200, 14, 40);
			pen.fillRect(286, 200, 14, 40);
			if (!over) return;
			pen.strokeStyle = RED;
			pen.lineCap = 'butt';
			line(pen, 46, [
				[24, 492],
				[360, 20]
			]);
		})
});
const guide = (
	rows: [text: string, way: 'left' | 'right' | 'up'][],
	{ wide = 2.7, color = BLUE, ink = WHITE } = {}
): Plate => {
	const [w, h] = [Math.round(wide * 230), rows.length * 104 + 24];
	return {
		wide,
		high: (wide * h) / w,
		up: 1.75 + (wide * h) / w / 2,
		draw: () =>
			picture(w, h, (pen) => {
				board(pen, w, h, color, ink === WHITE ? WHITE : BLACK, 7);
				rows.forEach(([text, way], k) => {
					const y = 64 + k * 104;
					const left = way !== 'right';
					arrow(pen, left ? 62 : w - 62, y, way, ink);
					write(pen, text, left ? 122 : 34, y + 3, 58, ink);
				});
			})
	};
};
const person = (pen: Pen, x: number, y: number, k: number, skirt = false) => {
	dot(pen, x, y - 62 * k, 11 * k);
	line(pen, 19 * k, [
		[x, y - 40 * k],
		[x, y - 14 * k]
	]);
	if (skirt)
		shape(pen, [
			[x - 8 * k, y - 30 * k],
			[x + 8 * k, y - 30 * k],
			[x + 19 * k, y + 8 * k],
			[x - 19 * k, y + 8 * k]
		]);
	line(pen, 10 * k, [
		[x, y - 10 * k],
		[x - 9 * k, y + 14 * k],
		[x - 22 * k, y + 36 * k]
	]);
	line(pen, 10 * k, [
		[x, y - 10 * k],
		[x + 13 * k, y + 12 * k],
		[x + 17 * k, y + 37 * k]
	]);
	line(pen, 7 * k, [
		[x - 5 * k, y - 42 * k],
		[x - 20 * k, y - 16 * k]
	]);
	line(pen, 7 * k, [
		[x + 5 * k, y - 42 * k],
		[x + 20 * k, y - 18 * k]
	]);
};

const SAME = {
	children: warning((pen) => {
		person(pen, 112, 150, 0.95, true);
		person(pen, 154, 162, 0.7);
	}),
	wind: warning((pen) => {
		line(pen, 7, [
			[176, 196],
			[176, 112]
		]);
		// A windsock with its rings.
		shape(pen, [
			[172, 112],
			[172, 146],
			[84, 172],
			[80, 154]
		]);
		pen.strokeStyle = YELLOW;
		pen.lineCap = 'butt';
		for (const [x, a, b] of [
			[150, 119, 154],
			[126, 130, 160],
			[102, 142, 168]
		])
			line(pen, 9, [
				[x, a - 4],
				[x + 3, b + 4]
			]);
	}),
	'give-way': {
		wide: 0.95,
		high: 0.95,
		up: 2.3,
		draw: () =>
			picture(256, 256, (pen) => {
				triangle(pen, 122, YELLOW, true);
				triangle(pen, 116, RED, true);
				triangle(pen, 78, YELLOW, true);
			})
	},
	crossing: {
		wide: 0.8,
		high: 0.8,
		up: 2.3,
		draw: () =>
			picture(256, 256, (pen) => {
				board(pen, 256, 256, BLUE, WHITE, 7);
				pen.fillStyle = WHITE;
				shape(pen, [
					[128, 12],
					[244, 218],
					[12, 218]
				]);
				pen.fillStyle = pen.strokeStyle = BLACK;
				pen.lineCap = pen.lineJoin = 'round';
				person(pen, 128, 134, 1.12);
				for (let k = 0; k < 4; k++)
					shape(pen, [
						[52 + k * 42, 184],
						[74 + k * 42, 184],
						[68 + k * 43, 208],
						[42 + k * 43, 208]
					]);
			})
	},
	bus: {
		wide: 0.9,
		high: 0.45,
		up: 2.35,
		draw: () =>
			picture(384, 192, (pen) => {
				board(pen, 384, 192, BLUE, WHITE, 7);
				pen.fillStyle = WHITE;
				pen.beginPath();
				pen.roundRect(56, 44, 272, 92, 14);
				pen.fill();
				pen.fillStyle = BLUE;
				for (let k = 0; k < 6; k++) pen.fillRect(68 + k * 42, 58, 34, 30);
				for (const x of [112, 270]) {
					dot(pen, x, 136, 24);
					pen.fillStyle = WHITE;
					dot(pen, x, 136, 17);
					pen.fillStyle = BLUE;
				}
			})
	},
	motorway: motorway(false),
	'motorway-end': motorway(true),
	town: town(false),
	'town-end': town(true)
};
/** The motorway goes on to one place, and our lane leaves it for another. */
const ahead = (on: string, off: string): Plate => ({
	wide: 3.9,
	high: 2.1,
	up: 3.3,
	draw: () =>
		picture(780, 420, (pen) => {
			board(pen, 780, 420, BLUE, WHITE, 8);
			pen.strokeStyle = WHITE;
			pen.lineCap = 'butt';
			pen.lineJoin = 'miter';
			line(pen, 26, [
				[150, 390],
				[150, 70]
			]);
			line(pen, 26, [
				[106, 122],
				[150, 72],
				[194, 122]
			]);
			line(pen, 18, [
				[158, 330],
				[262, 236],
				[262, 200]
			]);
			line(pen, 18, [
				[230, 238],
				[262, 200],
				[294, 238]
			]);
			write(pen, on, 224, 84, 62);
			write(pen, off, 330, 218, 62);
			write(pen, '400 m', 330, 322, 56);
		})
});
const exit = (off: string): Plate => ({
	wide: 2.9,
	high: 1.05,
	up: 2.6,
	draw: () =>
		picture(696, 252, (pen) => {
			// Its end leans the way one goes.
			for (const [rim, color] of [
				[0, WHITE],
				[8, BLUE]
			] as const) {
				pen.fillStyle = color;
				shape(pen, [
					[2 + rim, 2 + rim],
					[692 - rim * 1.9, 2 + rim],
					[560 - rim * 0.6, 250 - rim],
					[2 + rim, 250 - rim]
				]);
			}
			write(pen, off, 34, 130, 66);
			arrow(pen, 552, 124, 'slant');
		})
});
const white = { color: '#ffffff', ink: BLACK };
/** Where one goes depends on the leg. */
const WAYS: Record<Leg, Partial<Record<RouteSign, Plate>>> = {
	there: {
		'guide-village': guide([
			['KANELSTA', 'left'],
			['VANTKÖPING', 'left']
		]),
		'guide-motorway': guide([['VANTKÖPING', 'up']], { wide: 2.9, color: GREEN }),
		'guide-exit': ahead('VANTKÖPING', 'SNÖSLUNDA'),
		exit: exit('SNÖSLUNDA'),
		'guide-school': guide([['Förskola', 'right']], { wide: 2.3, ...white })
	},
	back: {
		'guide-village': guide([
			['KANELSTA', 'left'],
			['SNÖSLUNDA', 'right']
		]),
		'guide-motorway': guide([['MÖSSTAD', 'up']], { wide: 2.4, color: GREEN }),
		'guide-exit': ahead('MÖSSTAD', 'KANELSTA'),
		exit: exit('KANELSTA'),
		'guide-home': guide([['Tumvantevägen', 'right']], { wide: 3.1, ...white })
	}
};
export const plateOf = (kind: string, leg: Leg): Plate | undefined =>
	WAYS[leg][kind as RouteSign] ?? SAME[kind as keyof typeof SAME];
