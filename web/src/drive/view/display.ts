/**
 * The color display in the middle of the instruments, as cars from 2015 on have it (4.2 inches): four pages and a line below them. Drawn by us, in the
 * millimeters of its glass, 84 x 48.
 *
 * Sources: the owner's manual (toyota-us-prius-v-my18, pages 90 to 101) for every page, its layout, and which arrow shows when. A Japanese dealer's
 * picture of the Prius α (private/photos/displays/prius-alpha-feature-35.jpg) and a photo (cabin/forum-d1527781.jpg) for the colors of the first
 * page and the line. **Guessed: the energy monitor's colors**, since the manual prints it in gray. Orange for the engine's power and yellow for
 * electricity are those of Toyota's Noah from 2014, which has the same display.
 */
import { ARROWS, type Arrow, type EnergyState } from '../energy';
import { clamp } from '../random';
import { REAL } from '../real';
import { LEAF, per100, type Minute } from '../trip';

export const PAGES = ['indicator', 'energy', 'minutes', 'range'] as const;
export interface Shown {
	/** Which of `PAGES`. */
	page: number;
	state: EnergyState;
	/** Whether petrol burns. */
	engine: boolean;
	/** kW that the driver asks for, negative while braking charges. */
	power: number;
	/** 0 to 1. */
	charge: number;
	average?: number;
	now?: number;
	/** The line below: the car's km, or this drive's. */
	line: 'odo' | 'trip';
	odometer: number;
	/** km */
	trip: number;
	minutes: readonly Minute[];
	/** Of this drive, km/h. */
	speed: number;
	/** km */
	range: number;
}
export const [WIDE, HIGH] = [84, 48];

const WHITE = '#f3f6f4';
const QUIET = '#b9c4c8';
const BLUE = '#38a9e8';
const TEAL = '#1cb5a6';
const GREEN = '#16a06c';
const FONT = "'Hanken Grotesk', sans-serif";
type Pen = CanvasRenderingContext2D;

function say(
	pen: Pen,
	words: string,
	x: number,
	y: number,
	size: number,
	{ color = WHITE, align = 'left' as CanvasTextAlign, weight = 600 } = {}
) {
	pen.font = `${weight} ${size}px ${FONT}`;
	pen.textAlign = align;
	pen.fillStyle = color;
	pen.fillText(words, x, y);
}
const down = (pen: Pen, from: number, to: number, ...colors: string[]) => {
	const fill = pen.createLinearGradient(0, from, 0, to);
	colors.forEach((color, k) => fill.addColorStop(k / (colors.length - 1), color));
	return fill;
};

// ---------------------------------------------------------------- What stands still

/** The room that all pages stand in: a grid above and below that runs into the dark. */
function room(pen: Pen) {
	pen.fillStyle = '#010507';
	pen.fillRect(0, 0, WIDE, HIGH);
	for (const [edge, end] of [
		[0, 13],
		[39, 27]
	]) {
		pen.strokeStyle = down(pen, edge, end, 'rgba(24,128,146,0.62)', 'rgba(24,128,146,0)');
		pen.lineWidth = 0.14;
		pen.beginPath();
		for (let k = -26; k <= 26; k++) {
			pen.moveTo(42 + k * 2.6, edge);
			pen.lineTo(42 + k * 1.3, end);
		}
		for (let k = 0; k < 9; k++) {
			const y = edge + (end - edge) * (1 - (1 - k / 9) ** 1.5);
			pen.moveTo(0, y);
			pen.lineTo(WIDE, y);
		}
		pen.stroke();
	}
	const line = pen.createLinearGradient(0, 0, WIDE, 0);
	for (const [at, color] of [
		[0, 'rgba(56,169,232,0)'],
		[0.15, BLUE],
		[0.85, BLUE],
		[1, 'rgba(56,169,232,0)']
	] as const)
		line.addColorStop(at, color);
	pen.fillStyle = line;
	pen.fillRect(1, 39.3, WIDE - 2, 0.45);
}
/** The menu's signs at the top right: settings, this one, and the clock. */
function menu(pen: Pen) {
	pen.strokeStyle = BLUE;
	pen.lineWidth = 0.6;
	pen.strokeRect(65, 1.4, 6.6, 6.6);
	pen.font = `italic 700 6.4px Georgia, serif`;
	pen.textAlign = 'center';
	pen.fillStyle = WHITE;
	pen.fillText('i', 68.2, 6.9);
	pen.strokeStyle = QUIET;
	pen.lineWidth = 0.9;
	pen.setLineDash([0.72, 0.54]);
	pen.beginPath();
	pen.arc(60.6, 4.7, 1.6, 0, 7);
	pen.stroke();
	pen.setLineDash([]);
	pen.lineWidth = 0.45;
	pen.beginPath();
	pen.arc(60.6, 4.7, 1.2, 0, 7);
	pen.moveTo(77.8, 4.7);
	pen.arc(76, 4.7, 1.8, 0, 7);
	pen.moveTo(76, 3.5);
	pen.lineTo(76, 4.8);
	pen.lineTo(77, 4.8);
	pen.stroke();
	pen.strokeStyle = BLUE;
	pen.beginPath();
	pen.moveTo(57.4, 3.7);
	pen.lineTo(56.4, 4.7);
	pen.lineTo(57.4, 5.7);
	pen.moveTo(79.4, 3.7);
	pen.lineTo(80.4, 4.7);
	pen.lineTo(79.4, 5.7);
	pen.stroke();
}
/** Which page of how many, at the right edge. */
function rail(pen: Pen, page: number) {
	const [top, tall] = [13, 22];
	pen.fillStyle = '#07303f';
	pen.fillRect(80.4, top, 1.5, tall);
	pen.fillStyle = '#46c3f5';
	pen.fillRect(80.4, top + (tall / PAGES.length) * page, 1.5, tall / PAGES.length);
	pen.strokeStyle = BLUE;
	pen.lineWidth = 0.4;
	pen.beginPath();
	for (const [y, way] of [
		[top - 1.2, -1],
		[top + tall + 1.2, 1]
	]) {
		pen.moveTo(80.3, y);
		pen.lineTo(81.15, y + way * 0.8);
		pen.lineTo(82, y);
	}
	pen.stroke();
}

/** The car from its left side, in the places of the manual's picture. */
const BODY =
	'M7.4 28.6C7.2 25 8.2 21.6 9.8 19.6C12.6 16.6 17 15 21.4 14.4C26 12.6 30.4 11.4 34.4 11C41 10.2 51 10.2 58.4 10.9C64 11.3 67.6 12 69 13C70.2 15 70.8 17.4 70.9 19.6C72.2 21.4 73 24 73 26.6C73 30 72.6 32.6 71.6 34H65.2A5.1 5.1 0 0 0 55.2 34H24.2A5.1 5.1 0 0 0 13.8 34H12.6C9.2 33.6 7.6 31.4 7.4 28.6Z';
const GLASS =
	'M22.4 15.2C26.6 13.2 31 12.2 34.6 12C41 11.3 50 11.3 57.4 12C62 12.4 65.6 12.8 67.4 13.6C68.8 15.6 69.6 17.4 69.9 19.4C64 20 60 20 55 19.8C46 19.4 38 19.9 33 21.4C29 22.7 26 24 23 25.2C21 22 20.8 18 22.4 15.2Z';
function car(pen: Pen) {
	pen.save();
	pen.fillStyle = down(pen, 10, 35, '#1d4a5c', '#0a2430', '#103545', '#05141b');
	pen.fill(new Path2D(BODY));
	pen.fillStyle = 'rgba(1,6,9,0.78)';
	pen.fill(new Path2D(GLASS));
	pen.lineWidth = 0.4;
	pen.strokeStyle = down(pen, 10, 35, '#d9f2f7', '#3d7c8f', '#a9d3dd');
	pen.stroke(new Path2D(BODY));
	pen.lineWidth = 0.3;
	pen.strokeStyle = 'rgba(166,212,224,0.75)';
	pen.beginPath();
	// The belt line, the front door's edge, and the crease below the handles.
	pen.moveTo(22.8, 24.7);
	pen.bezierCurveTo(27, 23, 31, 20.8, 38, 20.2);
	pen.moveTo(34.2, 12);
	pen.lineTo(34, 16);
	pen.moveTo(26, 26.4);
	pen.bezierCurveTo(36, 26.6, 48, 26, 57, 24.8);
	pen.stroke();
	pen.fillStyle = 'rgba(214,240,246,0.9)';
	pen.fill(
		new Path2D('M13 17.4C15.6 15.8 18.8 14.9 21.6 14.5L20.4 16.1C18 16.2 15.4 16.7 13 17.4Z')
	);
	pen.fillStyle = 'rgba(178,220,232,0.5)';
	pen.fill(new Path2D('M8 26.6L14 27.6L11.4 28.6L8 28Z'));
	for (const x of [18.8, 60.2]) {
		pen.fillStyle = '#020608';
		pen.beginPath();
		pen.arc(x, 33, 4.2, 0, 7);
		pen.fill();
		pen.strokeStyle = '#d7e4e8';
		pen.lineWidth = 0.6;
		pen.beginPath();
		pen.arc(x, 33, 3.1, 0, 7);
		pen.stroke();
		pen.lineWidth = 0.75;
		pen.beginPath();
		for (let k = 0; k < 7; k++) {
			const turn = (k / 7) * Math.PI * 2 - Math.PI / 2;
			pen.moveTo(x + Math.cos(turn) * 0.5, 33 + Math.sin(turn) * 0.5);
			pen.lineTo(x + Math.cos(turn) * 3, 33 + Math.sin(turn) * 3);
		}
		pen.stroke();
	}
	// The engine: its cover with ribs, and the pulley below.
	pen.lineJoin = 'round';
	pen.lineWidth = 0.35;
	pen.fillStyle = down(pen, 20, 25, '#a7b2b8', '#59656c');
	pen.fill(new Path2D('M17.8 21.2L23.8 21.2L23.2 24A2.4 2.4 0 0 1 19 24Z'));
	pen.fillStyle = down(pen, 16, 22, '#e8edef', '#8a969d');
	pen.fill(new Path2D('M19.4 16.5H26.2L23.8 21.9H17Z'));
	pen.strokeStyle = '#4b575e';
	pen.beginPath();
	for (let k = 1; k < 6; k++) {
		pen.moveTo(19.4 + k * 1.13, 17.5);
		pen.lineTo(17.3 + k * 1.13, 21.2);
	}
	pen.stroke();
	pen.fillStyle = '#f2f5f6';
	pen.beginPath();
	pen.arc(21, 23.6, 1.05, 0, 7);
	pen.fill();
	pen.fillStyle = '#46525a';
	pen.beginPath();
	pen.arc(21, 23.6, 0.5, 0, 7);
	pen.fill();
	// The motor: two drums on top of each other, with a bolt of lightning.
	for (const [top, foot] of [
		[16.6, 20],
		[20.4, 24]
	]) {
		const drum = pen.createLinearGradient(37.8, 0, 44.4, 0);
		for (const [at, color] of [
			[0, '#6d7a81'],
			[0.3, '#f4f7f8'],
			[0.65, '#a9b5bb'],
			[1, '#4c585f']
		] as const)
			drum.addColorStop(at, color);
		pen.fillStyle = drum;
		pen.beginPath();
		pen.ellipse(41.1, top, 3.2, 0.9, 0, Math.PI, 0);
		pen.lineTo(44.3, foot);
		pen.ellipse(41.1, foot, 3.2, 0.9, 0, 0, Math.PI);
		pen.closePath();
		pen.fill();
		pen.strokeStyle = 'rgba(40,52,59,0.8)';
		pen.lineWidth = 0.25;
		pen.beginPath();
		pen.ellipse(41.1, top, 3.2, 0.9, 0, 0, Math.PI);
		pen.stroke();
	}
	pen.fillStyle = '#17232a';
	pen.fill(new Path2D('M41.9 20.9L39.8 23.1H41L40.3 24.9L42.5 22.6H41.3Z'));
	// The battery's case. Its bars are drawn with the charge.
	pen.fillStyle = down(pen, 16, 25.4, '#c9d3d8', '#7b888f');
	pen.fill(new Path2D('M56 16.6H62L65.2 24.6L64.8 25.4H59.4L58.8 24.6Z'));
	pen.fill(new Path2D('M57.2 15.9H58.6V16.7H57.2ZM59.6 15.9H61V16.7H59.6Z'));
	pen.fillStyle = '#04090c';
	pen.fill(new Path2D('M56.8 17.2H61.6L64.2 24H59.4Z'));
	pen.restore();
}

// ---------------------------------------------------------------- What moves

const PATHS: Record<Arrow, { points: [number, number][]; electric: boolean }> = {
	'battery-motor': {
		points: [
			[55.6, 20.6],
			[45.2, 20.6]
		],
		electric: true
	},
	'motor-battery': {
		points: [
			[45.4, 20.6],
			[56, 20.6]
		],
		electric: true
	},
	'motor-wheels': {
		points: [
			[41.1, 26],
			[41.1, 29.6],
			[24.9, 29.6]
		],
		electric: true
	},
	'wheels-motor': {
		points: [
			[25.2, 29.6],
			[41.1, 29.6],
			[41.1, 25.4]
		],
		electric: true
	},
	'engine-wheels': {
		points: [
			[20.7, 24.4],
			[19.5, 28.6]
		],
		electric: false
	},
	'engine-motor': {
		points: [
			[26.6, 20.6],
			[37.4, 20.6]
		],
		electric: false
	}
};
/** From one bright piece to the next, in mm, and how many mm they move a second. The manual shows the pieces, and that they move is a guess. */
const [PIECE, RUNS] = [4.2, 9];

function arrow(pen: Pen, which: Arrow, time: number) {
	const { points, electric } = PATHS[which];
	const [body, light, edge] = electric
		? ['#d8c81e', '#fffbd0', '#5a5208']
		: ['#ec7a24', '#ffe2c4', '#5e2a06'];
	const [tip, before] = [points.at(-1)!, points.at(-2)!];
	const far = Math.hypot(tip[0] - before[0], tip[1] - before[1]);
	const [u, v] = [(tip[0] - before[0]) / far, (tip[1] - before[1]) / far];
	const head = Math.min(2.8, far * 0.55);
	const neck: [number, number] = [tip[0] - u * head, tip[1] - v * head];
	const line = new Path2D();
	line.moveTo(...points[0]);
	for (const point of points.slice(1, -1)) line.lineTo(...point);
	line.lineTo(...neck);
	pen.lineJoin = 'miter';
	for (const [color, wide] of [
		[edge, 1.75],
		[body, 1.25]
	] as const) {
		pen.strokeStyle = color;
		pen.lineWidth = wide;
		pen.stroke(line);
	}
	pen.strokeStyle = light;
	pen.lineWidth = 0.95;
	pen.setLineDash([PIECE * 0.45, PIECE * 0.55]);
	pen.lineDashOffset = -((time * RUNS) % PIECE);
	pen.stroke(line);
	pen.setLineDash([]);
	const half = 1.65;
	pen.beginPath();
	pen.moveTo(...tip);
	pen.lineTo(neck[0] - v * half, neck[1] + u * half);
	pen.lineTo(neck[0] + v * half, neck[1] - u * half);
	pen.closePath();
	pen.fillStyle = body;
	pen.fill();
	pen.strokeStyle = edge;
	pen.lineWidth = 0.25;
	pen.stroke();
}

/** Of eight. The car keeps its battery between about 40 and 80%, and shows that as nearly empty to full. A guess. */
export const barsOf = (charge: number) => clamp(Math.round(((charge - 0.35) / 0.45) * 8), 1, 8);

function energy(pen: Pen, { state, charge }: Shown, time: number) {
	const lit = barsOf(charge);
	for (let k = 0; k < lit; k++) {
		const [low, high] = [24 - k * 0.85, 24 - k * 0.85 - 0.62];
		const left = (y: number) => 56.8 + ((y - 17.2) / 6.8) * 2.6;
		pen.fillStyle = '#35c98c';
		pen.beginPath();
		pen.moveTo(left(low) + 0.15, low);
		pen.lineTo(left(low) + 4.65, low);
		pen.lineTo(left(high) + 4.65, high);
		pen.lineTo(left(high) + 0.15, high);
		pen.fill();
	}
	for (const one of ARROWS[state]) arrow(pen, one, time);
}

/** Along the bar from CHG over ECO to PWR, 0 to 1. Its middle is where the engine has to join, as the manual says. Toyota gives no kW. */
export function reach(kw: number) {
	if (kw < 0) return 0.17 * (1 - clamp(-kw / 25, 0, 1) ** 0.6);
	const steps = [
		[0, 0.17],
		[20, 0.5],
		[60, 0.83],
		[REAL.system, 1]
	];
	const k = Math.max(1, steps.findIndex(([at]) => kw <= at) || 1);
	const [[a, x], [b, y]] = [steps[k - 1], steps[k]];
	return x + ((y - x) * (kw - a)) / (b - a);
}

/** One bar on a scale from 0 to 15 l/100 km. */
function gauge(pen: Pen, now: number | undefined, x: number, wide: number, [top, foot]: number[]) {
	const tall = (clamp(now ?? 0, 0, 15) / 15) * (foot - top);
	const fill = pen.createLinearGradient(x, 0, x + wide, 0);
	for (const [at, color] of [
		[0, '#0c6d78'],
		[0.35, '#5fe0e6'],
		[1, '#0a7f8b']
	] as const)
		fill.addColorStop(at, color);
	pen.fillStyle = fill;
	pen.fillRect(x, foot - tall, wide, tall);
}
function scale(pen: Pen, from: number, to: number, numbers: number, [top, foot]: number[]) {
	for (const [k, mark] of [15, 10, 5, 0].entries()) {
		const y = top + ((foot - top) * k) / 3;
		pen.fillStyle = 'rgba(160,190,196,0.55)';
		pen.fillRect(from, y - 0.12, to - from, 0.24);
		say(pen, String(mark), numbers, y + 1.1, 3.2, { align: 'right', color: QUIET, weight: 500 });
	}
}

function indicator(pen: Pen, { power, charge, engine, now, state }: Shown) {
	const span = [15, 32.6];
	say(pen, 'l/100 km', 2.6, 11.6, 3.2, { color: QUIET, weight: 500 });
	scale(pen, 9, 24, 7.6, span);
	gauge(pen, now, 13.6, 5.8, span);
	say(pen, 'CURRENT', 16.4, 36.9, 3, { align: 'center', color: QUIET, weight: 500 });

	// The battery with its eight bars.
	pen.fillStyle = '#aeb9be';
	pen.fillRect(33, 13.5, 1.8, 0.8);
	pen.fillRect(37, 13.5, 1.8, 0.8);
	pen.strokeStyle = '#d4dde0';
	pen.lineWidth = 0.4;
	pen.fillStyle = '#0c1417';
	pen.beginPath();
	pen.roundRect(32, 14.2, 7.8, 7.6, 0.7);
	pen.fill();
	pen.stroke();
	const lit = barsOf(charge);
	for (let k = 0; k < 8; k++) {
		const y = 20.8 - k * 0.84;
		pen.fillStyle = k < lit ? down(pen, y - 0.1, y + 0.7, '#8fd0ff', '#2b7fd0') : '#343d42';
		pen.fillRect(32.8, y - 0.05, 6.2, 0.62);
	}
	// EV, while the engine rests.
	if (!engine && state !== 'standing') {
		pen.fillStyle = TEAL;
		pen.fill(
			new Path2D(
				'M42.2 19.2C42.4 17.8 43.6 17.4 44.4 17.2C45.2 15.6 47.8 15.4 49 16.6C50.2 16.8 51.4 17.8 51.2 19.2H50A1.1 1.1 0 0 1 47.9 19.2H45.6A1.1 1.1 0 0 1 43.5 19.2Z'
			)
		);
		pen.save();
		pen.transform(1, 0, -0.18, 1, 0, 0);
		say(pen, 'EV', 50, 18.9, 2.5, { align: 'center', color: '#02211f', weight: 800 });
		pen.restore();
	}

	// The bar.
	const [x, y, wide, tall] = [32, 23.6, 45, 6.4];
	const at = (share: number) => x + share * wide;
	pen.fillStyle = down(pen, y, y + tall, '#0c1113', '#20282b', '#0b0f11', '#050708');
	pen.fillRect(x, y, wide, tall);
	const end = reach(power);
	const [from, to] = [Math.min(end, 0.17), Math.max(end, 0.17)];
	const color = power < 0 ? BLUE : end > 0.83 ? '#d8433a' : GREEN;
	pen.fillStyle = down(pen, y, y + tall, color, '#d8fff0', color, color);
	pen.globalAlpha = 0.95;
	pen.fillRect(at(from), y, (to - from) * wide, tall);
	pen.globalAlpha = 1;
	pen.fillStyle = 'rgba(255,255,255,0.75)';
	pen.fillRect(x, y + 1.3, wide, 0.55);
	pen.fillStyle = '#e9eff0';
	for (const share of [0, 0.17, 1]) pen.fillRect(at(share) - 0.2, y - 0.4, 0.4, tall + 0.8);
	pen.fillStyle = 'rgba(233,239,240,0.5)';
	for (const share of [0.5, 0.83]) pen.fillRect(at(share) - 0.12, y, 0.24, tall);
	for (const [a, b, line] of [
		[0, 0.165, BLUE],
		[0.175, 0.825, TEAL],
		[0.835, 1, '#e0473d']
	] as const) {
		pen.fillStyle = line;
		pen.fillRect(at(a), y + tall + 0.9, (b - a) * wide, 0.6);
	}
	say(pen, 'CHG', at(0.07), 36.2, 3.7, { align: 'center' });
	say(pen, 'ECO', at(0.5), 36.2, 3.7, { align: 'center' });
	say(pen, 'PWR', at(0.93), 36.2, 3.7, { align: 'center' });
}

function minutes(pen: Pen, { minutes: all, now }: Shown) {
	const span = [15, 33];
	leaf(pen, 3.2, 11.3, 1.15);
	say(pen, '30 Wh', 7.4, 11.6, 3.2, { color: QUIET, weight: 500 });
	say(pen, 'l/100 km', 59.4, 11.6, 3.2, { align: 'right', color: QUIET, weight: 500 });
	scale(pen, 2.6, 52, 58.4, span);
	scale(pen, 61, 76, 58.4, span);
	// Without the one that's still running.
	const past = all.slice(-11, -1);
	past.forEach(({ liters, meters, back }, k) => {
		const x = 47.6 - (past.length - 1 - k) * 4.9;
		gauge(pen, meters > 20 ? per100(liters, meters) : 15, x, 3.5, span);
		const cars = Math.min(Math.floor(back / LEAF), 10);
		for (let i = 0; i < cars; i++) leaf(pen, x + 0.35, span[1] - 0.4 - i * 1.7, 1.05, true);
	});
	gauge(pen, now, 65.6, 5.8, span);
	say(pen, '10 min.', 2.6, 37, 3, { color: QUIET, weight: 500 });
	say(pen, '5', 27, 37, 3, { color: QUIET, weight: 500 });
	say(pen, '0', 50, 37, 3, { color: QUIET, weight: 500 });
	say(pen, 'CURRENT', 68.5, 37, 3, { align: 'center', color: QUIET, weight: 500 });
}
/** The sign for 30 Wh that came back: a little car. `x` is its left end, and `y` its foot. */
function leaf(pen: Pen, x: number, y: number, size: number, dark = false) {
	pen.save();
	pen.translate(x, y);
	pen.scale(size, size);
	pen.fillStyle = dark ? '#eafffb' : '#5fe0c8';
	pen.fill(new Path2D('M0 0C0-.7 .3-.8 .7-.9C1-1.5 1.8-1.5 2.1-.9C2.5-.8 2.7-.6 2.7 0Z'));
	pen.restore();
}

function range(pen: Pen, { range: far, speed, average }: Shown) {
	say(pen, 'RANGE', 5, 14.6, 4.8);
	say(pen, String(Math.round(far)), 58, 22.6, 8, { align: 'right' });
	say(pen, 'km', 59.4, 22.6, 4, { color: QUIET });
	pen.fillStyle = 'rgba(190,214,220,0.6)';
	pen.fillRect(4, 25.2, 73, 0.3);
	say(pen, 'AFTER START', 5, 31.6, 4.2);
	say(pen, String(Math.round(speed)), 60.4, 31.6, 6, { align: 'right' });
	say(pen, 'km/h', 61.8, 31.6, 3.4, { color: QUIET });
	say(pen, tenth(average), 60.4, 37.8, 6, { align: 'right' });
	say(pen, 'l/100 km', 61.8, 37.8, 3.4, { color: QUIET });
}
const tenth = (value: number | undefined) =>
	value === undefined ? '--.-' : Math.min(value, 99.9).toFixed(1);

const DRAWS = { indicator, energy, minutes, range };

/** Draws the display, and only if it looks different from before. */
export class Display {
	readonly canvas: HTMLCanvasElement | OffscreenCanvas;
	readonly #pen: Pen;
	readonly #fine: number;
	readonly #still: HTMLCanvasElement[] = [];
	#before = '';

	/** `canvas` may be larger than the glass: then the glass starts at `x` and `y`. All in mm. */
	constructor(canvas: HTMLCanvasElement, fine: number, x = 0, y = 0) {
		this.canvas = canvas;
		this.#fine = fine;
		this.#pen = canvas.getContext('2d')!;
		this.#pen.setTransform(fine, 0, 0, fine, x * fine, y * fine);
	}
	#ground(page: number) {
		const known = this.#still[page];
		if (known) return known;
		const canvas = document.createElement('canvas');
		[canvas.width, canvas.height] = [WIDE * this.#fine, HIGH * this.#fine];
		const pen = canvas.getContext('2d')!;
		pen.scale(this.#fine, this.#fine);
		room(pen);
		if (PAGES[page] === 'energy') car(pen);
		else menu(pen);
		rail(pen, page);
		return (this.#still[page] = canvas);
	}
	/** Whether it moves by itself, in its present state. */
	static moves = ({ page, state }: Shown) => PAGES[page] === 'energy' && ARROWS[state].length > 0;

	/** `time` in seconds moves the arrows. True if it drew. */
	show(shown: Shown, time: number): boolean {
		const { page, state, engine, power, charge, average, now, line, odometer, trip } = shown;
		const name = PAGES[page];
		const foot = `${line}|${line === 'odo' ? Math.floor(odometer) : trip.toFixed(1)}|${tenth(average)}`;
		const bars = barsOf(charge);
		const gone = shown.minutes.length + Math.floor(shown.minutes[0].liters * 1e7);
		const fine = (value: number | undefined) => Math.round(clamp(value ?? 0, 0, 15) * 8);
		const body = {
			indicator: `${engine}|${bars}|${Math.round(reach(power) * 200)}|${fine(now)}|${state === 'standing'}`,
			energy: `${state}|${bars}|${Display.moves(shown) ? Math.floor(((time * RUNS) % PIECE) * 12) : 0}`,
			minutes: `${gone}|${fine(now)}`,
			range: `${Math.round(shown.range)}|${Math.round(shown.speed)}`
		}[name];
		const looks = `${name}|${foot}|${body}`;
		if (looks === this.#before) return false;
		this.#before = looks;
		const pen = this.#pen;
		pen.drawImage(this.#ground(page), 0, 0, WIDE, HIGH);
		DRAWS[name](pen, shown, time);
		if (line === 'odo') {
			say(pen, 'ODO', 2.6, 45.6, 3.6);
			say(pen, String(Math.floor(odometer)), 31.6, 45.8, 6, { align: 'right' });
			say(pen, 'km', 32.4, 45.8, 3.6);
		} else {
			say(pen, 'TRIP A', 2.6, 45.6, 3.6);
			say(pen, trip.toFixed(1), 31.6, 45.8, 6, { align: 'right' });
			say(pen, 'km', 32.4, 45.8, 3.6);
		}
		say(pen, 'AVG.', 42.6, 45.6, 3.6);
		say(pen, tenth(average), 65.4, 45.8, 6, { align: 'right' });
		say(pen, 'l/100 km', 66.2, 45.8, 3.6);
		return true;
	}
}
