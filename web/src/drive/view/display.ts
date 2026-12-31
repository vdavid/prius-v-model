/**
 * The color display in the middle of the instruments, as cars from 2015 on have it (4.2 inches): five pages and a line below them. Drawn by us,
 * on a grid of 1680 x 960, which is 20 to a millimeter of its glass.
 *
 * **From David's own car**: the energy monitor, the eco score, the line below, the road sign, and all colors of these. His photos are in
 * private/photos/dash-display/, laid flat onto this grid, so numbers here are read off them. The rest is from the owner's manual
 * (toyota-us-prius-v-my18, pages 96 to 101), which prints the same pictures in gray, and a Japanese dealer's picture of the indicator
 * (private/photos/displays/prius-alpha-feature-35.jpg).
 *
 * **Guessed**: the color of the energy monitor's arrows and how they move, since none is in any photo or film (their shapes and places are the
 * manual's); how a road sign looks while one keeps to it, and that the indicator's page has it too; and the colors of `minutes` and `range`.
 */
import { speeding } from '../limit';
import { ARROWS, type Arrow, type EnergyState } from '../energy';
import { AREAS, reach } from '../eco';
import { clamp } from '../random';
import { LEAF, per100, type Minute } from '../trip';

/** In the car's order. It has room for a sixth, by the length of its scrollbar: the lane warning's sway, or an empty one. */
export const PAGES = ['energy', 'indicator', 'score', 'minutes', 'range'] as const;
const PLACES = 6;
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
	/** Bars of accelerating, cruising, and decelerating, 0 to 5. */
	eco: readonly number[];
	/** Out of 100. */
	score?: number;
	/** What the last sign allows, or 0 for none, and how fast the car is, in km/h. */
	limit: number;
	kmh: number;
}
/** The glass in mm, and the grid's lines per mm. */
export const [WIDE, HIGH] = [84, 48];
const GRID = 20;
const [RIGHT, FOOT] = [WIDE * GRID, HIGH * GRID];

const WHITE = '#f6f5e9';
const LINE = '#58b4f2';
/** What outlines have in the energy monitor. */
const PALE = '#d9f3f8';
const FONT = "'Open Sans', sans-serif";
/** How high its capitals and digits are, for a size of 1. */
const TALL = 0.714;
type Pen = CanvasRenderingContext2D;
type Point = [number, number];

/** Words between two edges and as high as in the photo, whatever the font would do. */
function fit(pen: Pen, words: string, [from, to]: Point, y: number, tall: number, color = WHITE) {
	const size = tall / TALL;
	pen.font = `${size}px ${FONT}`;
	pen.textAlign = 'left';
	const box = pen.measureText(words);
	const [left, right] = [-box.actualBoundingBoxLeft, box.actualBoundingBoxRight];
	pen.save();
	pen.translate(from, y);
	pen.scale((to - from) / (right - left), 1);
	pen.fillStyle = pen.strokeStyle = color;
	pen.lineWidth = size * 0.022;
	pen.lineJoin = 'round';
	pen.fillText(words, -left, 0);
	pen.strokeText(words, -left, 0);
	pen.restore();
}
/** A number that ends at `right`. Its digits all have the same room, so that none jumps. */
function count(pen: Pen, value: string, right: number, y: number, tall: number, color = WHITE) {
	const size = tall / TALL;
	const pitch = tall * 0.862;
	pen.font = `${size}px ${FONT}`;
	pen.textAlign = 'center';
	pen.fillStyle = pen.strokeStyle = color;
	pen.lineWidth = size * 0.03;
	pen.lineJoin = 'round';
	let x = right + pitch * 0.09;
	for (const one of [...value].reverse()) {
		const wide = one === '.' ? pitch * 0.42 : pitch;
		pen.fillText(one, x - wide / 2, y);
		pen.strokeText(one, x - wide / 2, y);
		x -= wide;
	}
}
/** Colors from one end to the other, each with its place from 0 to 1, or evenly. */
function blend(pen: Pen, [x, y, u, v]: number[], ...colors: (string | [number, string])[]) {
	const fill = pen.createLinearGradient(x, y, u, v);
	colors.forEach((color, k) =>
		typeof color === 'string'
			? fill.addColorStop(k / (colors.length - 1), color)
			: fill.addColorStop(...color)
	);
	return fill;
}
const down = (pen: Pen, from: number, to: number, ...colors: (string | [number, string])[]) =>
	blend(pen, [0, from, 0, to], ...colors);
const across = (pen: Pen, from: number, to: number, ...colors: (string | [number, string])[]) =>
	blend(pen, [from, 0, to, 0], ...colors);
function trace(pen: Pen, points: readonly Point[], close = true) {
	pen.beginPath();
	points.forEach(([x, y], k) => (k ? pen.lineTo(x, y) : pen.moveTo(x, y)));
	if (close) pen.closePath();
}

// ---------------------------------------------------------------- What stands still

/** The room that all pages stand in: a grid for a ceiling and one for a floor, which run into the dark. */
function room(pen: Pen) {
	pen.fillStyle = '#05080b';
	pen.fillRect(0, 0, RIGHT, FOOT);
	pen.fillStyle = down(
		pen,
		0,
		FOOT,
		[0, 'rgba(18,62,78,0.1)'],
		[0.1, 'rgba(18,62,78,0.62)'],
		[0.2, 'rgba(18,62,78,0.42)'],
		[0.33, 'rgba(18,62,78,0)'],
		[0.5, 'rgba(18,62,78,0)'],
		[0.7, 'rgba(18,66,82,0.5)'],
		[0.82, 'rgba(18,66,82,0.66)'],
		[0.84, 'rgba(18,62,78,0.16)'],
		[1, 'rgba(18,62,78,0)']
	);
	pen.fillRect(0, 0, RIGHT, FOOT);
	const color = (alpha: number) => `rgba(84,160,180,${alpha})`;
	for (const { edge, far, wide, rows, ink } of [
		{
			edge: 14,
			far: 720,
			wide: 43,
			rows: 13,
			ink: down(pen, 0, 330, color(0), [0.13, color(0.62)], [0.5, color(0.5)], [1, color(0)])
		},
		{
			edge: FOOT,
			far: 180,
			wide: 52,
			rows: 15,
			ink: down(
				pen,
				480,
				FOOT,
				[0, color(0)],
				[0.4, color(0.42)],
				[0.64, color(0.72)],
				[0.66, color(0.24)],
				[1, color(0.04)]
			)
		}
	]) {
		const way = Math.sign(far - edge);
		pen.strokeStyle = ink;
		pen.lineWidth = 3;
		pen.beginPath();
		for (let y = edge, k = 0; k < rows; k++) {
			pen.moveTo(0, y);
			pen.lineTo(RIGHT, y);
			y += (way * (far - y) ** 2) / 12600;
		}
		const end = way > 0 ? 340 : 470;
		const narrower = (far - end) / (far - edge);
		for (let k = -46; k <= 46; k++) {
			const out = (k + 0.5) * wide;
			pen.moveTo(RIGHT / 2 + out, edge);
			pen.lineTo(RIGHT / 2 + out * narrower, end);
		}
		pen.stroke();
	}
	// It all gets darker toward both sides.
	pen.fillStyle = across(
		pen,
		0,
		RIGHT,
		[0, 'rgba(5,8,11,1)'],
		[0.07, 'rgba(5,8,11,0.25)'],
		[0.16, 'rgba(5,8,11,0)'],
		[0.84, 'rgba(5,8,11,0)'],
		[0.93, 'rgba(5,8,11,0.25)'],
		[1, 'rgba(5,8,11,1)']
	);
	pen.fillRect(0, 0, RIGHT, FOOT);
	pen.fillStyle = across(
		pen,
		120,
		1560,
		'rgba(88,180,242,0)',
		[0.09, LINE],
		[0.5, '#8ed2fb'],
		[0.91, LINE],
		'rgba(88,180,242,0)'
	);
	pen.fillRect(120, 791, 1440, 8);
}
/** Which page it is, at the right edge. */
function rail(pen: Pen, page: number) {
	const [x, y, wide, tall] = [1609, 303, 46, 362];
	pen.fillStyle = across(
		pen,
		x,
		x + wide,
		'#7ba6d8',
		[0.12, '#4577ad'],
		[0.88, '#4577ad'],
		'#7ba6d8'
	);
	pen.fillRect(x, y, wide, tall);
	pen.fillStyle = '#6cc4fb';
	pen.fillRect(x + 4, y + (tall / PLACES) * page, wide - 8, tall / PLACES);
	pen.strokeStyle = '#6cc4fb';
	pen.lineWidth = 7;
	pen.lineJoin = 'miter';
	for (const [foot, top] of [
		[293, 271],
		[676, 698]
	]) {
		trace(
			pen,
			[
				[x + 5, foot],
				[x + wide / 2, top],
				[x + wide - 5, foot]
			],
			false
		);
		pen.stroke();
	}
}

/** Without its wheel arches' upper halves. Toyota squeezed the picture a little: its wheels are wider than high. */
const BODY =
	'M264 690C236 686 212 678 192 664C160 640 136 616 131 594C126 574 128 552 132 530C140 500 144 474 152 446C162 414 180 390 206 370C234 346 258 324 286 306C322 290 370 280 402 270L440 260C500 234 560 214 620 206C680 198 720 190 780 186C860 182 960 183 1060 186C1140 189 1240 194 1320 200C1354 203 1376 206 1386 214C1404 246 1430 330 1440 366L1443 392C1456 414 1470 450 1478 496C1482 540 1482 580 1476 622C1470 654 1458 676 1440 683C1410 688 1360 690 1325 690C1324 640 1306 598 1272 578C1240 562 1196 562 1166 580C1132 602 1116 644 1112 690H478C472 640 452 602 420 580C388 562 340 562 312 580C280 602 268 642 264 690Z';
/** All the glass on its side, with the dark roof around it. */
const GLASS =
	'M436 302C446 286 456 272 470 262C540 232 620 212 690 204C780 192 900 190 1000 191C1150 193 1290 200 1378 212C1396 246 1420 320 1432 362C1434 376 1428 384 1414 386L1290 390C1310 412 1330 424 1350 436C1340 448 1322 452 1310 450L1180 492C1040 500 900 506 830 510C740 516 640 524 582 530L512 544C480 536 440 528 424 518C430 508 440 500 456 494L330 440C340 400 380 340 436 302Z';

function car(pen: Pen) {
	const body = new Path2D(BODY);
	pen.save();
	pen.fillStyle = '#0b0f13';
	pen.fill(body);
	pen.save();
	pen.clip(body);
	// Soft light is a shadow whose shape lies outside the picture, since Safari has no blur here. Shadows count in pixels.
	const fine = pen.getTransform().a;
	const light = (path: string, blur: number, color: string) => {
		const shape = new Path2D();
		shape.addPath(new Path2D(path), new DOMMatrix([1, 0, 0, 1, -2 * RIGHT, 0]));
		pen.save();
		pen.shadowColor = color;
		pen.shadowBlur = blur * 2 * fine;
		pen.shadowOffsetX = 2 * RIGHT * fine;
		pen.fill(shape);
		pen.restore();
	};
	// Along the nose and the hood, below the roof's edge, on the doors' shoulder, at the sill, and on the hip.
	light(
		'M120 560L140 440L280 300L440 255L404 306C330 326 270 366 236 420C206 466 196 520 206 548Z',
		9,
		'#6f9fae'
	);
	light('M200 560C280 556 380 540 440 516L470 560C380 580 330 560 262 620Z', 16, '#36586a');
	light('M700 196H1230C1150 230 1010 252 900 250C800 248 730 236 690 214Z', 13, '#7fa9b7');
	light('M430 534C620 524 900 512 1190 494V548C1000 566 700 580 470 580Z', 11, '#7ba4b2');
	light('M480 640H1110V700H480Z', 14, '#3f7082');
	light(
		'M1180 480C1240 460 1320 440 1440 400L1482 500L1400 520C1330 520 1240 540 1190 560Z',
		13,
		'#7ba2ae'
	);
	light('M1330 660L1480 600V690H1330Z', 14, '#1d3944');
	light('M150 610L260 690H200Z', 10, '#1c3742');
	pen.fillStyle = '#0a0b0e';
	pen.fill(new Path2D(GLASS));
	light('M700 200H1220C1140 226 1010 244 900 242C800 240 740 230 700 214Z', 11, '#4f7887');
	pen.restore();

	pen.lineCap = pen.lineJoin = 'round';
	const line = (path: string, wide: number, color: string | CanvasGradient = PALE) => {
		pen.strokeStyle = color;
		pen.lineWidth = wide;
		pen.stroke(new Path2D(path));
	};
	// The arches and the sill, the roof, and the tailgate's glass.
	line('M210 674C230 684 246 688 264 690C268 642 280 602 312 580', 5);
	line(
		'M330 578C392 560 432 590 448 614C466 640 474 664 478 690H1112C1116 652 1126 622 1144 600',
		5
	);
	line(
		'M1296 598C1312 622 1322 654 1325 690C1370 690 1410 687 1440 682C1454 676 1462 664 1468 648',
		5
	);
	line('M404 270C470 246 550 218 620 206C690 197 740 188 800 185', 9, '#a8d4e0');
	line(
		'M690 198C740 188 850 183 930 183C1060 184 1180 190 1270 197',
		7,
		across(pen, 690, 1270, '#f4ffff', [0.3, '#ffffff'], [0.75, PALE], 'rgba(217,243,248,0)')
	);
	line('M1300 199C1350 202 1378 206 1386 214', 4, 'rgba(150,180,190,0.6)');
	line('M1386 214C1404 246 1430 330 1440 366C1440 380 1430 385 1414 386H1300', 6);
	// The windshield's edge, the pillar behind it, and the doors' belt.
	line('M436 302C446 286 456 272 470 262', 5);
	line('M683 206C684 240 680 290 674 340', 5, down(pen, 206, 340, PALE, 'rgba(217,243,248,0)'));
	line('M452 496C520 462 600 420 700 396C730 390 750 388 770 387', 8, '#b8dde6');
	line('M888 383C980 380 1060 379 1140 379', 5);
	line('M424 518C440 510 446 502 456 496M512 530L430 534', 4, '#8fbcc9');
	// The mirror, the doors' gaps, and their handles.
	pen.fillStyle = '#15262e';
	pen.fill(new Path2D('M430 516C450 520 490 524 512 530L512 540H440C430 534 426 526 430 516Z'));
	line('M834 512C840 550 836 610 826 684', 3, 'rgba(10,20,26,0.75)');
	line('M1190 494C1196 530 1180 556 1160 574', 3, 'rgba(10,20,26,0.75)');
	for (const [x, y] of [
		[786, 552],
		[1133, 537]
	]) {
		pen.fillStyle = '#10181d';
		pen.beginPath();
		pen.ellipse(x, y, 34, 13, -0.05, 0, 7);
		pen.fill();
		line(
			`M${x - 30} ${y - 2}C${x - 10} ${y - 9} ${x + 14} ${y - 9} ${x + 32} ${y - 4}`,
			5,
			'#35525e'
		);
	}
	// The lamps, and the little window behind the battery.
	pen.fillStyle = '#0b1216';
	pen.fill(
		new Path2D(
			'M136 544C170 552 210 546 244 542L240 556L281 552C262 572 232 586 206 594C182 582 156 566 136 544Z'
		)
	);
	line('M136 543C170 552 210 546 244 542L240 556L281 552C262 572 232 586 206 594', 4, PALE);
	line('M150 556C168 572 186 582 206 590M176 558L214 582', 3, '#6d9aa8');
	pen.fillStyle = '#0a0b0e';
	pen.fill(new Path2D('M1296 420C1320 418 1342 424 1352 434C1344 444 1322 450 1300 446Z'));
	pen.fillStyle = 'rgba(20,38,46,0.9)';
	pen.fill(
		new Path2D('M1412 406L1446 404C1460 430 1470 462 1476 494L1398 506C1420 486 1440 470 1450 462Z')
	);
	line('M1476 496L1430 486L1398 507C1418 514 1434 526 1442 548', 4, PALE);
	line('M1412 406C1436 420 1456 440 1466 466', 3, '#8fbcc9');

	for (const x of [366.5, 1220]) wheel(pen, x, 673);
	engine(pen);
	motor(pen);
	battery(pen);
	pen.restore();
}
function wheel(pen: Pen, x: number, y: number) {
	// The arch's inside catches light above the tire.
	pen.fillStyle = blend(pen, [x - 80, 600, x + 60, 570], '#2a3238', '#8f989f', '#4b555c');
	pen.beginPath();
	pen.ellipse(x, y - 4, 92, 103, 0, Math.PI * 1.06, Math.PI * 1.94);
	pen.ellipse(x, y, 90, 78, 0, Math.PI * 1.94, Math.PI * 1.06, true);
	pen.fill();
	pen.fillStyle = '#14161a';
	pen.beginPath();
	pen.ellipse(x, y, 88, 72, 0, 0, 7);
	pen.fill();
	pen.save();
	pen.translate(x, y);
	pen.scale(1, 0.83);
	pen.fillStyle = '#1b1719';
	pen.beginPath();
	pen.arc(0, 0, 66, 0, 7);
	pen.fill();
	pen.strokeStyle = '#eef2f2';
	pen.lineWidth = 5;
	pen.stroke();
	// Six broad spokes, white, with the dark between them.
	for (let k = 0; k < 6; k++) {
		pen.save();
		pen.rotate((k * Math.PI) / 3);
		pen.fillStyle = blend(pen, [-14, 0, 14, 0], '#ffffff', [0.6, '#f1f4ee'], '#aab5b8');
		pen.fill(new Path2D('M-6 -8C-8 -28 -12 -46 -17 -64H17C12 -46 8 -28 6 -8Z'));
		pen.restore();
	}
	pen.fillStyle = '#e8ecec';
	pen.beginPath();
	pen.arc(0, 0, 13, 0, 7);
	pen.fill();
	pen.fillStyle = '#9aa5a8';
	pen.beginPath();
	pen.ellipse(0, 0, 9, 6, 0, 0, 7);
	pen.fill();
	pen.restore();
}
/** Its cover with ribs, and a pulley below. */
function engine(pen: Pen) {
	const bright = '#f4f7f5';
	pen.fillStyle = blend(pen, [350, 440, 480, 490], '#c9ced0', '#f2f4f2', '#a9b0b3');
	pen.fill(new Path2D('M352 436C362 474 390 497 420 497C450 497 472 470 474 436Z'));
	pen.fillStyle = blend(pen, [392, 440, 440, 476], '#e6e9e9', [0.3, '#8f989c'], '#23292d');
	pen.beginPath();
	pen.ellipse(416, 455, 30, 29, 0, 0, 7);
	pen.fill();
	pen.strokeStyle = '#d5dbdb';
	pen.lineWidth = 5;
	pen.beginPath();
	pen.ellipse(411, 463, 10, 8, 0, 0, 7);
	pen.stroke();
	pen.fillStyle = blend(pen, [340, 0, 515, 0], '#8b9296', '#a3a9ac', '#6d757a');
	pen.fill(new Path2D('M376 326C410 306 480 302 518 320L516 338L478 428L334 420Z'));
	pen.fillStyle = '#7d8589';
	pen.fill(new Path2D('M378 326C410 304 480 301 519 319L515 332C470 322 420 322 376 331Z'));
	pen.strokeStyle = bright;
	pen.lineWidth = 6;
	pen.stroke(new Path2D('M378 330C410 324 480 324 514 333'));
	pen.lineWidth = 3;
	pen.strokeStyle = '#dfe4e4';
	pen.setLineDash([5, 3]);
	pen.stroke(new Path2D('M410 334L387 396M466 334L444 398'));
	pen.setLineDash([]);
	pen.fillStyle = '#ffffff';
	pen.beginPath();
	pen.ellipse(439, 329, 27, 8, 0, 0, 7);
	pen.fill();
	pen.fillStyle = '#b4babc';
	pen.fill(
		new Path2D(
			'M334 418C380 410 440 412 480 420L482 436C440 428 372 428 330 438C326 432 328 424 334 418Z'
		)
	);
	pen.strokeStyle = bright;
	pen.lineWidth = 7;
	pen.stroke(new Path2D('M334 421C370 413 410 412 446 418L478 424'));
}
/** Two drums, and the face of the lower one with its shaft. */
function motor(pen: Pen) {
	const bright = '#f8faf6';
	const steel = (from: number, to: number) =>
		across(
			pen,
			from,
			to,
			'#8c9499',
			[0.25, '#5e666c'],
			[0.6, '#aeb5b9'],
			[0.8, '#747c82'],
			'#4a5258'
		);
	pen.fillStyle = steel(757, 895);
	pen.fill(new Path2D('M758 352C760 322 790 306 824 306C862 306 892 326 895 356V400H757Z'));
	pen.strokeStyle = bright;
	pen.lineWidth = 11;
	pen.stroke(new Path2D('M763 356C768 326 794 312 824 312C858 312 886 330 890 358'));
	pen.lineWidth = 7;
	pen.stroke(new Path2D('M768 374C790 358 850 356 880 374'));
	pen.fillStyle = steel(755, 891);
	pen.fill(
		new Path2D(
			'M756 402C770 384 800 378 824 378C856 378 884 388 890 406V446C884 480 856 497 823 497C788 497 758 474 756 444Z'
		)
	);
	pen.fillStyle = '#ffffff';
	pen.fill(
		new Path2D(
			'M757 420C764 396 794 386 824 386C856 386 880 400 888 426C872 410 850 402 824 403C794 404 772 414 757 434Z'
		)
	);
	pen.fillStyle = blend(pen, [780, 420, 860, 490], '#aab1b5', '#c4cacc', '#959da1');
	pen.beginPath();
	pen.ellipse(823, 450, 63, 46, 0, 0, 7);
	pen.fill();
	pen.strokeStyle = '#eef1ef';
	pen.lineWidth = 4;
	pen.stroke();
	pen.fillStyle = '#6f777c';
	pen.fill(new Path2D('M826 432L843 440L840 480L828 478Z'));
	pen.fillStyle = '#ffffff';
	pen.fill(new Path2D('M806 436C808 426 832 424 838 434V452L832 456V470L805 473Z'));
}
/** The case. Its bars are drawn with the charge. */
function battery(pen: Pen) {
	pen.fillStyle = '#f2f4f2';
	for (const x of [1166, 1210]) {
		pen.beginPath();
		pen.ellipse(x, 319, 11, 8, 0, 0, 7);
		pen.fill();
	}
	pen.fillStyle = blend(pen, [1130, 380, 1200, 400], '#4a5157', '#9aa1a5');
	pen.fill(new Path2D('M1131 326L1190 484V508C1184 504 1180 498 1178 490L1134 352Z'));
	pen.fillStyle = across(
		pen,
		1186,
		1318,
		'#7f868a',
		[0.3, '#c6cbcc'],
		[0.6, '#9ca3a6'],
		[0.8, '#c0c6c8'],
		'#646c71'
	);
	pen.fill(
		new Path2D('M1186 480H1317V500C1317 507 1312 510 1306 510H1198C1190 510 1186 506 1186 500Z')
	);
	pen.fillStyle = '#0b0d10';
	pen.strokeStyle = '#eef1ef';
	pen.lineWidth = 7;
	pen.lineJoin = 'round';
	trace(pen, [
		[1137, 326],
		[1252, 326],
		[1313, 479],
		[1191, 479]
	]);
	pen.fill();
	pen.stroke();
}

// ---------------------------------------------------------------- What moves

/** Where they are and how, from the manual's pictures on pages 97 and 98. */
const PATHS: Record<Arrow, { points: Point[]; electric: boolean }> = {
	'battery-motor': {
		points: [
			[1133, 412],
			[916, 412]
		],
		electric: true
	},
	'motor-battery': {
		points: [
			[922, 412],
			[1133, 412]
		],
		electric: true
	},
	'motor-wheels': {
		points: [
			[823, 525],
			[823, 601],
			[504, 601]
		],
		electric: true
	},
	'wheels-motor': {
		points: [
			[498, 601],
			[823, 601],
			[823, 500]
		],
		electric: true
	},
	'engine-wheels': {
		points: [
			[411, 482],
			[388, 566]
		],
		electric: false
	},
	'engine-motor': {
		points: [
			[525, 412],
			[738, 412]
		],
		electric: false
	}
};
/**
 * From one bright piece to the next, and how far they move a second. The manual shows the pieces. **Guessed: that they move, and both colors.**
 * Orange for the engine's power and yellow for electricity are those of Toyota's Noah from 2014, which has the same display.
 */
const [PIECE, RUNS] = [84, 180];

function arrow(pen: Pen, which: Arrow, time: number) {
	const { points, electric } = PATHS[which];
	const [body, light, edge] = electric
		? ['#d8c81e', '#fffbd0', '#5a5208']
		: ['#ec7a24', '#ffe2c4', '#5e2a06'];
	const [tip, before] = [points.at(-1)!, points.at(-2)!];
	const far = Math.hypot(tip[0] - before[0], tip[1] - before[1]);
	const [u, v] = [(tip[0] - before[0]) / far, (tip[1] - before[1]) / far];
	const head = Math.min(60, far * 0.55);
	const neck: Point = [tip[0] - u * head, tip[1] - v * head];
	const line = new Path2D();
	line.moveTo(...points[0]);
	for (const point of points.slice(1, -1)) line.lineTo(...point);
	line.lineTo(...neck);
	pen.lineJoin = 'miter';
	pen.lineCap = 'butt';
	for (const [color, wide] of [
		[edge, 32],
		[body, 23]
	] as const) {
		pen.strokeStyle = color;
		pen.lineWidth = wide;
		pen.stroke(line);
	}
	pen.strokeStyle = light;
	pen.lineWidth = 17;
	pen.setLineDash([PIECE * 0.45, PIECE * 0.55]);
	pen.lineDashOffset = -((time * RUNS) % PIECE);
	pen.stroke(line);
	pen.setLineDash([]);
	const half = 31;
	trace(pen, [
		tip,
		[neck[0] - v * half, neck[1] + u * half],
		[neck[0] + v * half, neck[1] - u * half]
	]);
	pen.fillStyle = body;
	pen.fill();
	pen.strokeStyle = edge;
	pen.lineWidth = 5;
	pen.stroke();
}

/** Of eight. The car keeps its battery between about 40 and 80%, and shows that as nearly empty to full. A guess. */
export const barsOf = (charge: number) => clamp(Math.round(((charge - 0.3) / 0.4) * 8), 1, 8);

function energy(pen: Pen, { state, charge }: Shown, time: number) {
	const lit = barsOf(charge);
	// The case leans, and so do its bars' ends.
	const left = (y: number) => 1141 + ((y - 326) / 153) * 53;
	const right = (y: number) => 1249 + ((y - 326) / 153) * 59;
	for (let k = 0; k < lit; k++) {
		const [foot, top] = [474 - k * 17.7, 459 - k * 17.7];
		pen.fillStyle = across(pen, left(foot), right(foot), '#3f86cf', [0.4, '#b9ddfb'], '#3a7fc9');
		trace(pen, [
			[left(foot) + 4, foot],
			[right(foot) - 4, foot],
			[right(top) - 4, top],
			[left(top) + 4, top]
		]);
		pen.fill();
	}
	for (const one of ARROWS[state]) arrow(pen, one, time);
}

/** The battery, EV, and the bar from CHG over ECO to PWR, as two pages have them. */
function indicator(pen: Pen, { power, charge, engine }: Shown) {
	pen.fillStyle = '#c3c8cd';
	pen.fillRect(764, 349, 24, 9);
	pen.fillRect(842, 349, 24, 9);
	pen.fillStyle = '#23262b';
	pen.strokeStyle = blend(pen, [732, 356, 895, 497], '#e9ecef', '#9ba1a9', '#e1e5e8');
	pen.lineWidth = 8;
	pen.beginPath();
	pen.roundRect(735, 359, 157, 134, 5);
	pen.fill();
	pen.stroke();
	const lit = barsOf(charge);
	for (let k = 0; k < 8; k++) {
		const y = 473 - k * 15.4;
		pen.fillStyle =
			k < lit
				? across(pen, 743, 884, '#3f8ad8', [0.36, '#c4e2fc'], [0.7, '#4a94de'], '#3f8ad8')
				: across(pen, 743, 884, '#565a62', [0.36, '#b3b7bd'], [0.7, '#5d6169'], '#4d5159');
		pen.fillRect(743, y, 141, 12.4);
	}
	// The engine rests, also while the car stands.
	if (!engine) {
		pen.fillStyle = '#41b3a0';
		pen.fill(
			new Path2D(
				'M944 427C946 410 966 404 976 402C988 384 1034 380 1050 402C1066 404 1078 416 1078 430C1078 440 1070 446 1060 448C1056 466 1032 468 1026 450H996C990 468 966 466 962 448C950 446 944 438 944 427Z'
			)
		);
		pen.save();
		pen.transform(1, 0, -0.2, 1, 88, 0);
		pen.lineWidth = 3;
		fit(pen, 'EV', [972, 1040], 443, 31, '#06211e');
		pen.restore();
	}

	const [x, wide, top, foot] = [745, 822, 527, 660];
	const at = (share: number) => x + share * wide;
	const zero = at(AREAS.charge);
	pen.fillStyle = '#0a0b0e';
	pen.fillRect(x, top, wide, foot - top);
	pen.fillStyle = down(
		pen,
		top,
		595,
		'#2c2d33',
		[0.25, '#77787f'],
		[0.5, '#f1f1f3'],
		[0.68, '#b5b6bb'],
		'#4c4d53'
	);
	pen.fillRect(x, top, wide, 595 - top);
	const end = at(reach(power));
	const [from, to] = [Math.min(end, zero), Math.max(end, zero)];
	// It shines through: the tube stays to be seen behind it.
	const [strong, weak] =
		power < 0
			? ['rgba(40,120,220,0.72)', 'rgba(40,120,220,0.5)']
			: ['rgba(24,150,116,0.7)', 'rgba(52,120,100,0.45)'];
	pen.fillStyle = down(pen, top, foot, strong, [0.5, strong], [0.52, weak], weak);
	pen.fillRect(from, top, to - from, foot - top);
	pen.fillStyle = down(pen, top, foot, '#d9dcdf', '#8d9298');
	for (const edge of [x, zero, x + wide - 6]) pen.fillRect(edge, top - 4, 6, foot - top + 8);
	for (const [a, b, ...colors] of [
		[0, AREAS.charge, '#4aa0ee', '#4aa0ee'],
		[AREAS.charge, AREAS.eco, '#25a57e', '#35a888', '#7d948f', '#87938f'],
		[AREAS.eco, 1, '#e0473f', '#e0473f']
	] as const) {
		pen.fillStyle = across(pen, at(a), at(b), ...colors);
		trace(pen, [
			[at(a) + 12, 670],
			[at(b) + 4, 670],
			[at(b) - 6, 684],
			[at(a) + 2, 684]
		]);
		pen.fill();
	}
	fit(pen, 'CHG', [724, 867], 756, 50);
	fit(pen, 'ECO', [1097, 1234], 758, 50);
	fit(pen, 'PWR', [1449, 1590], 760, 50);
}

/**
 * What the last sign allows. Driving faster turns it over: David's photo has it red with white numbers, at 35 where 30 was allowed. Before that
 * it's a plain sign, which is a guess. The car says nothing else about it, and neither does this.
 */
const over = ({ limit, kmh }: Shown) => speeding(kmh, limit);
function sign(pen: Pen, shown: Shown) {
	if (!shown.limit) return;
	const [x, y] = [1449, 179];
	const fast = over(shown);
	for (const [size, color] of fast
		? ([
				[141, '#f2ece2'],
				[133, '#c8323c']
			] as const)
		: ([
				[141, '#f2ece2'],
				[136, '#d0323a'],
				[104, '#f6f4ec']
			] as const)) {
		pen.fillStyle = color;
		pen.beginPath();
		pen.arc(x, y, size, 0, 7);
		pen.fill();
	}
	const words = String(shown.limit);
	const half = words.length > 2 ? 92 : fast ? 78 : 70;
	const color = fast ? '#f6f1e6' : '#15171a';
	for (const off of [-2.5, 2.5])
		fit(pen, words, [x - half + off, x + half + off], y + 58, fast ? 117 : 108, color);
}

/** A gauge from 0 to 15 l/100 km, and its lines. */
const [TOP, BASE] = [309, 660];
function gauge(pen: Pen, now: number | undefined, x: number, wide: number) {
	const tall = (clamp(now ?? 0, 0, 15) / 15) * (BASE - TOP);
	pen.fillStyle = across(
		pen,
		x,
		x + wide,
		'#0d6f79',
		[0.3, '#7fe3e4'],
		[0.55, '#1fa3ab'],
		'#0f8790'
	);
	pen.fillRect(x, BASE - tall, wide, tall);
}
function scale(pen: Pen, [from, to]: Point, numbers?: number) {
	for (const [k, mark] of [15, 10, 5, 0].entries()) {
		const y = TOP + ((BASE - TOP) * k) / 3;
		pen.fillStyle = 'rgba(160,190,196,0.6)';
		pen.fillRect(from, y - 2.5, to - from, 5);
		if (numbers) count(pen, String(mark), numbers, y + 21, 46, '#c3cdd0');
	}
}
const GRAY = '#c3cdd0';

function current(pen: Pen, shown: Shown) {
	fit(pen, 'L/100km', [96, 300], 262, 50, GRAY);
	scale(pen, [285, 549], 244);
	gauge(pen, shown.now, 362, 109);
	fit(pen, 'CURRENT', [276, 552], 750, 48, GRAY);
	indicator(pen, shown);
	sign(pen, shown);
}

const LIT = ['#d6f04a', '#b2dd12', '#8dbb00'] as const;
const DIM = ['#7d93ad', '#62758c', '#526379'] as const;
function score(pen: Pen, shown: Shown) {
	for (const [k, [name, from]] of (
		[
			['Accelerate', 382],
			['Cruise', 518],
			['Decelerate', 382]
		] as const
	).entries()) {
		const y = 122 + k * 88;
		fit(pen, name, [from, 710], y, 56);
		for (let i = 0; i < 5; i++) {
			const x = 735 + i * 95.5;
			pen.fillStyle = down(pen, y - 43, y + 2, ...(i < shown.eco[k] ? LIT : DIM));
			trace(pen, [
				[x, y + 2],
				[x + 28, y - 43],
				[x + 111, y - 43],
				[x + 83, y + 2]
			]);
			pen.fill();
		}
	}
	fit(pen, 'SCORE', [272, 563], 473, 70);
	if (shown.score !== undefined) count(pen, String(shown.score), 380, 657, 130);
	fit(pen, '/100', [402, 650], 657, 96);
	indicator(pen, shown);
	sign(pen, shown);
}

function minutes(pen: Pen, { minutes: all, now }: Shown) {
	leaf(pen, 106, 268, 22);
	fit(pen, '30wh', [190, 348], 270, 50, GRAY);
	fit(pen, 'L/100km', [1046, 1268], 265, 50, GRAY);
	scale(pen, [59, 1077], 1196);
	scale(pen, [1243, 1506]);
	// Without the one that's still running.
	const past = all.slice(-11, -1);
	past.forEach(({ liters, meters, back }, k) => {
		const x = 960 - (past.length - 1 - k) * 94.5;
		gauge(pen, meters > 20 ? per100(liters, meters) : 15, x, 69);
		const cars = Math.min(Math.floor(back / LEAF), 10);
		for (let i = 0; i < cars; i++) leaf(pen, x + 6, BASE - 6 - i * 34, 21, true);
	});
	gauge(pen, now, 1319, 109);
	fit(pen, '10 min.', [65, 272], 750, 50, GRAY);
	fit(pen, '5', [555, 587], 750, 50, GRAY);
	fit(pen, '0', [1028, 1062], 750, 50, GRAY);
	fit(pen, 'CURRENT', [1228, 1506], 750, 50, GRAY);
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
	fit(pen, 'RANGE', [136, 451], 202, 84);
	count(pen, String(Math.round(far)), 955, 370, 115);
	fit(pen, 'km', [1004, 1096], 370, 60);
	pen.fillStyle = 'rgba(190,214,220,0.6)';
	pen.fillRect(76, 417, 1457, 6);
	fit(pen, 'AFTER START', [136, 640], 548, 75);
	count(pen, String(Math.round(speed)), 1266, 569, 100);
	fit(pen, 'km/h', [1310, 1474], 569, 60);
	count(pen, tenth(average), 1266, 699, 100);
	fit(pen, 'L/100km', [1310, 1529], 699, 54);
}
/** The car also begins with 0.0, before there's anything to say. */
const tenth = (value = 0) => Math.min(value, 99.9).toFixed(1);

/** The line below. */
function foot(pen: Pen, { line, odometer, trip, average }: Shown) {
	if (line === 'odo') {
		fit(pen, 'ODO', [34, 209], 928, 54);
		count(pen, String(Math.floor(odometer)), 709, 928, 97);
	} else {
		fit(pen, 'TRIP A', [34, 264], 928, 54);
		count(pen, trip.toFixed(1), 709, 928, 97);
	}
	fit(pen, 'km', [742, 836], 927, 54);
	fit(pen, 'AVG.', [957, 1137], 928, 55);
	count(pen, tenth(average), 1420, 928, 97);
	fit(pen, 'L/100km', [1438, 1658], 926, 55);
}

const DRAWS = { energy, indicator: current, score, minutes, range };

/** Draws the display, and only if it looks different from before. */
export class Display {
	readonly canvas: HTMLCanvasElement | OffscreenCanvas;
	readonly #pen: Pen;
	readonly #fine: number;
	readonly #still: HTMLCanvasElement[] = [];
	#before = '';

	/** `canvas` may be larger than the glass: then the glass starts at `x` and `y`. `fine` is pixels per mm, and all others are mm. */
	constructor(canvas: HTMLCanvasElement, fine: number, x = 0, y = 0) {
		this.canvas = canvas;
		this.#fine = fine;
		this.#pen = canvas.getContext('2d')!;
		this.#pen.setTransform(fine / GRID, 0, 0, fine / GRID, x * fine, y * fine);
	}
	#ground(page: number) {
		const known = this.#still[page];
		if (known) return known;
		const canvas = document.createElement('canvas');
		[canvas.width, canvas.height] = [WIDE * this.#fine, HIGH * this.#fine];
		const pen = canvas.getContext('2d')!;
		pen.scale(this.#fine / GRID, this.#fine / GRID);
		room(pen);
		if (PAGES[page] === 'energy') car(pen);
		rail(pen, page);
		return (this.#still[page] = canvas);
	}
	/** Whether it moves by itself, in its present state. */
	static moves = ({ page, state }: Shown) => PAGES[page] === 'energy' && ARROWS[state].length > 0;

	/** `time` in seconds moves the arrows. True if it drew. */
	show(shown: Shown, time: number): boolean {
		const { page, state, engine, power, charge, average, now, line, odometer, trip } = shown;
		const name = PAGES[page];
		const below = `${line}|${line === 'odo' ? Math.floor(odometer) : trip.toFixed(1)}|${tenth(average)}`;
		const bars = barsOf(charge);
		const gone = shown.minutes.length + Math.floor(shown.minutes[0].liters * 1e7);
		const fine = (value: number | undefined) => Math.round(clamp(value ?? 0, 0, 15) * 8);
		const bar = `${engine}|${bars}|${Math.round(reach(power) * 200)}|${shown.limit}|${over(shown)}`;
		const body = {
			indicator: `${bar}|${fine(now)}`,
			score: `${bar}|${shown.eco.join()}|${shown.score}`,
			energy: `${state}|${bars}|${Display.moves(shown) ? Math.floor(((time * RUNS) % PIECE) * 0.6) : 0}`,
			minutes: `${gone}|${fine(now)}`,
			range: `${Math.round(shown.range)}|${Math.round(shown.speed)}`
		}[name];
		const looks = `${name}|${below}|${body}`;
		if (looks === this.#before) return false;
		this.#before = looks;
		const pen = this.#pen;
		pen.drawImage(this.#ground(page), 0, 0, RIGHT, FOOT);
		DRAWS[name](pen, shown, time);
		foot(pen, shown);
		return true;
	}
}
