/**
 * What the car's own displays show while driving: speed, READY, shift position, and fuel on the left, the color display in the middle (`display.ts`),
 * the clock and some lamps on the right, and the temperature outside on the climate panel. They're painted over the pictures of the car's labels
 * (labels/screen-*.svg), which stand still. **Another size or place there needs other numbers here.**
 *
 * The left and the right are drawn after David's photos of his own car (private/photos/dash-display/), laid flat, at 12 to a millimeter: places are
 * within about 1 mm on the left and 3 mm on the right, which the photos show at a slant.
 */
import {
	BufferGeometry,
	CanvasTexture,
	Color,
	Float32BufferAttribute,
	Matrix3,
	Vector3,
	type Mesh,
	type MeshStandardMaterial
} from 'three';
import type { Car } from '../../car/car';
import { REAL } from '../real';
import { Display, type Shown } from './display';

/** Pixels per mm. */
const FINE = 12;
/** The left one's light is a bit green, and the clock's is a bit violet. */
const LIT = '#d9f0e2';
const CLOCK = '#fbf6ff';
const UNLIT = '#121316';
const GROUND = '#08080a';
const GREEN = '#7fe011';
const ORANGE = '#ff8414';
const RED = '#ff2a1c';
/** The bars of the clock's and the climate panel's digits, by their 8, clockwise from the top, then the middle. In mm. */
const BARS = [
	'M6.67 26L18.83 26L15.71 29.25L9.21 29.25Z',
	'M19.21 26.42L15.67 29.67L15.06 36.45L18.16 38.08Z',
	'M17.04 50.58L14.08 47.33L14.69 40.55L18.09 38.92Z',
	'M4.42 51L16.58 51L14.04 47.75L7.54 47.75Z',
	'M4.04 50.58L7.58 47.33L8.19 40.55L5.09 38.92Z',
	'M6.21 26.42L9.17 29.67L8.56 36.45L5.16 38.08Z',
	'M6.75 38.5L8.52 36.88L15.02 36.88L16.5 38.5L14.73 40.12L8.23 40.12Z'
];
/** Which bars each digit has: the first bar is the lowest bit. */
const DIGITS = [0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f];
/** The speed's digits, from the photo: how wide and high, from one to the next, and how much they lean. */
const SPEED = { left: 44, top: 273, wide: 190, high: 290, step: 199, leans: 0.125 };
/** The fuel gauge's bars, from below. */
const FUEL = Array.from({ length: 9 }, (_, k) => [1113 + 34 * (k / 8) ** 1.5, 538 - k * 28.5]);

/** Which bars are lit, from the hundreds to the ones. None for a leading zero. */
export function bars(kmh: number): number[] {
	const whole = String(Math.min(Math.max(Math.round(kmh), 0), 199)).padStart(3);
	return [...whole].map((digit) => (digit === ' ' ? 0 : DIGITS[+digit]));
}
/** How many of the fuel gauge's bars are lit. Drives add up over all visits, and with 5 l left it gets filled up. */
export const fuelBars = (burnt: number) =>
	Math.max(1, Math.ceil(((REAL.tank - (burnt % (REAL.tank - 5))) / REAL.tank) * FUEL.length));

/** A label's picture that can be painted on. */
class Screen {
	readonly canvas = document.createElement('canvas');
	readonly pen: CanvasRenderingContext2D;
	readonly #texture: CanvasTexture;
	#shown = '';

	/** Takes over the label's material. */
	constructor(
		readonly material: MeshStandardMaterial,
		readonly wide: number,
		readonly high: number,
		readonly light = 0.8
	) {
		[this.canvas.width, this.canvas.height] = [wide * FINE, high * FINE];
		this.pen = this.canvas.getContext('2d')!;
		const from = material.map!;
		this.pen.scale(FINE, FINE);
		this.pen.drawImage(from.image as CanvasImageSource, 0, 0, wide, high);
		const texture = new CanvasTexture(this.canvas);
		// Lies on the shape just as the label did.
		texture.flipY = from.flipY;
		texture.colorSpace = from.colorSpace;
		texture.channel = from.channel;
		texture.offset.copy(from.offset);
		texture.repeat.copy(from.repeat);
		texture.anisotropy = 8;
		this.#texture = texture;
		material.map = texture;
		// It shines by itself, or one couldn't read it at dusk.
		material.emissiveMap = texture;
		material.emissive = new Color('#ffffff');
		material.emissiveIntensity = light;
		material.needsUpdate = true;
	}
	/** Draws only when something on it changes. */
	show(what: string, draw: (pen: CanvasRenderingContext2D) => void) {
		if (what === this.#shown) return;
		this.#shown = what;
		draw(this.pen);
		this.touch();
	}
	touch() {
		this.#texture.needsUpdate = true;
	}
	dispose() {
		this.#texture.dispose();
	}
}
let segments: Path2D[] | undefined;
/** One digit, `size` times as large as the speed's. */
function digit(
	pen: CanvasRenderingContext2D,
	on: number,
	[x, y]: number[],
	size: number,
	lit: string,
	unlit?: string
) {
	pen.save();
	pen.translate(x, y);
	pen.scale(size, size);
	(segments ??= BARS.map((one) => new Path2D(one))).forEach((bar, bit) => {
		const color = (on >> bit) & 1 ? lit : unlit;
		if (!color) return;
		pen.fillStyle = color;
		pen.fill(bar);
	});
	pen.restore();
}

/** One digit of the speed. Its bars have round corners outside, and are cut where they meet. */
function large(pen: CanvasRenderingContext2D, on: number, x: number, lit: string) {
	const { top, wide, high, leans } = SPEED;
	const [thick, round, middle] = [41, 36, high / 2];
	pen.save();
	pen.transform(1, 0, -leans, 1, x + leans * (top + high), 0);
	pen.translate(0, top);
	const bar = (bit: number, [u, v, w, h]: number[], corners: number[]) => {
		if (!((on >> bit) & 1)) return;
		pen.fillStyle = lit;
		pen.beginPath();
		pen.roundRect(u, v, w, h, corners);
		pen.fill();
	};
	bar(0, [0, 0, wide, thick], [round, round, 0, 0]);
	bar(1, [wide - thick, 0, thick, middle], [0, round, 16, 0]);
	bar(2, [wide - thick, middle, thick, middle], [0, 16, round, 0]);
	bar(3, [0, high - thick, wide, thick], [0, 0, round, round]);
	bar(4, [0, middle, thick, middle], [16, 0, 0, round]);
	bar(5, [0, 0, thick, middle], [round, 0, 0, 16]);
	bar(6, [6, middle - thick / 2, wide - 12, thick], [20, 20, 20, 20]);
	pen.strokeStyle = GROUND;
	pen.lineWidth = 3;
	pen.beginPath();
	for (const v of [0, middle - thick / 2, high - thick])
		for (const u of [thick + 3, wide - thick - 3]) {
			pen.moveTo(u, v - 1);
			pen.lineTo(u, v + thick + 1);
		}
	for (const v of [thick + 2, middle, high - thick - 2])
		for (const u of [0, wide - thick]) {
			pen.moveTo(u, v);
			pen.lineTo(u + thick, v);
		}
	pen.stroke();
	pen.restore();
}
/** Letters between two edges, on their foot, and leaning if they do. */
function write(
	pen: CanvasRenderingContext2D,
	words: string,
	[from, to]: number[],
	y: number,
	tall: number,
	color: string,
	{ leans = 0, bold = 0.05 } = {}
) {
	const size = tall / 0.714;
	pen.font = `${size}px 'Open Sans', sans-serif`;
	pen.textAlign = 'left';
	const box = pen.measureText(words);
	const wide = box.actualBoundingBoxRight + box.actualBoundingBoxLeft;
	pen.save();
	pen.translate(from, y);
	pen.transform((to - from) / wide, 0, -leans, 1, 0, 0);
	pen.fillStyle = pen.strokeStyle = color;
	pen.lineWidth = size * bold;
	pen.fillText(words, box.actualBoundingBoxLeft, 0);
	pen.strokeText(words, box.actualBoundingBoxLeft, 0);
	pen.restore();
}
/** A line whose end has a head. */
function pointer(pen: CanvasRenderingContext2D, points: number[][]) {
	const [[a, b], [x, y]] = points.slice(-2);
	const far = Math.hypot(x - a, y - b);
	const [u, v] = [(x - a) / far, (y - b) / far];
	pen.beginPath();
	for (const [k, [p, q]] of [...points.slice(0, -1), [x - u * 15, y - v * 15]].entries())
		if (k) pen.lineTo(p, q);
		else pen.moveTo(p, q);
	pen.stroke();
	pen.beginPath();
	pen.moveTo(x, y);
	pen.lineTo(x - u * 22 - v * 9, y - v * 22 + u * 9);
	pen.lineTo(x - u * 22 + v * 9, y - v * 22 - u * 9);
	pen.fill();
}
/** Signs that always look the same: a lane's edges, the lamps, and a tire. */
const LANE = 'M252 130V150M252 157V173M252 180V196M252 203V215M252 222V234M322 130V146M322 206V234';
const LAMPS =
	'M833 142C815 142 813 195 833 195ZM845 142C863 142 865 195 845 195ZM812 150L795 142M808 163H792M808 176H792M812 188L795 196M866 150L883 142M870 163H886M870 176H886M866 188L883 196';
const TIRE =
	'M1072 370C1050 392 1052 422 1074 438H1118C1140 422 1142 392 1120 370M1070 446H1122M1096 376V410M1096 420V427';
/** Someone in a seat behind a bag, as ISO 2575 has it. That it's a red lamp is known, its place among the others is a guess. */
const AIRBAG = 'M944 398L958 436H984L996 456M944 398L936 412M1020 408A17 17 0 1 1 1019.9 407.9';
const HEAD = 'M958 378A11 11 0 1 1 957.9 377.9';
/** What the right side covers of the instruments, in the clock label's own mm from its top left, and how large that label is. */
const SIDE = { left: 0, top: 0, wide: 110, high: 62, label: [110, 62] };
/** Makes the clock's label larger, in its own plane: the real clock stands higher, with lamps beside it. */
function widen(sheet: Mesh) {
	const { position, uv, normal } = sheet.geometry.attributes;
	const at = (k: number) => new Vector3().fromBufferAttribute(position, k);
	// Three corners that aren't in a line say where any other place of the picture is.
	for (let k = 2; k < position.count; k++) {
		const [a, b, c] = [0, 1, k].map((one) => [uv.getX(one), uv.getY(one)]);
		const from = new Matrix3(a[0], b[0], c[0], a[1], b[1], c[1], 1, 1, 1);
		if (Math.abs(from.determinant()) < 1e-3) continue;
		const [p, q, r] = [0, 1, k].map(at);
		const place = new Matrix3(p.x, q.x, r.x, p.y, q.y, r.y, p.z, q.z, r.z).multiply(from.invert());
		const { left, top, wide, high, label } = SIDE;
		const corners = [
			[0, 0],
			[0, 1],
			[1, 1],
			[1, 0]
		];
		const spots = corners.flatMap(([u, v]) =>
			new Vector3((left + u * wide) / label[0], (top + v * high) / label[1], 1)
				.applyMatrix3(place)
				.toArray()
		);
		const made = new BufferGeometry();
		made.setAttribute('position', new Float32BufferAttribute(spots, 3));
		made.setAttribute('uv', new Float32BufferAttribute(corners.flat(), 2));
		made.setIndex([0, 1, 2, 0, 2, 3]);
		made.computeVertexNormals();
		// It has to face the same way.
		const was = new Vector3().fromBufferAttribute(normal, 0);
		if (was.dot(new Vector3().fromBufferAttribute(made.attributes.normal, 0)) < 0) {
			made.setIndex([0, 2, 1, 0, 3, 2]);
			made.computeVertexNormals();
		}
		sheet.geometry.dispose();
		sheet.geometry = made;
		return true;
	}
	return false;
}

export interface Looks extends Shown {
	backward: boolean;
	/** Whether it's in B. */
	low: boolean;
	/** Whether its lamps are on, at least the small ones. */
	lights: boolean;
	/** Liters that all drives so far took. */
	burnt: number;
	/** Whether a tire has too little air. */
	flat: boolean;
	/** Whether an airbag has opened: its lamp stays on until all is replaced (owner's manual, p128). */
	airbags: boolean;
}
/** Seconds between two pictures of the arrows, and between any two when nobody looks. */
const [OFTEN, RARELY] = [1 / 20, 1];

export class Screens {
	readonly #speed?: Screen;
	readonly #clock?: Screen;
	readonly #middle?: Screen;
	readonly #display?: Display;
	readonly #all: Screen[] = [];
	#drawn = -Infinity;
	#mirror?: HTMLCanvasElement;

	constructor(car: Car) {
		// Without a label, the car just has nothing new to say there.
		const screen = (name: string, wide: number, high: number, light?: number) => {
			const material = car.labelOf(name);
			if (!material?.map) return;
			const made = new Screen(material, wide, high, light);
			this.#all.push(made);
			return made;
		};
		this.#speed = screen('screen-speed', 122, 62);
		const sheet = car.sheetOf('screen-clock');
		if (sheet && widen(sheet)) this.#clock = screen('screen-clock', SIDE.wide, SIDE.high);
		this.#middle = screen('screen-display', 92, 56, 1.04);
		if (this.#middle) {
			this.#middle.pen.fillStyle = '#0b0b0d';
			this.#middle.pen.fillRect(0, 0, 92, 56);
			this.#display = new Display(this.#middle.canvas, FINE, 4, 4);
		}
		screen('screen-climate', 134, 17)?.show('outside', (pen) => {
			const color = '#efe6ff';
			pen.fillStyle = '#0c0a12';
			pen.fillRect(4, 6.4, 13, 9);
			const said = String(Math.abs(REAL.outside)).padStart(2);
			[...said].forEach((one, k) => {
				if (one !== ' ') digit(pen, DIGITS[+one], [5.6 + k * 5.04, 0.12], 0.28, color);
			});
			if (REAL.outside < 0)
				digit(pen, 0x40, [5.6 - (said[0] === ' ' ? 0 : 4.4), 0.12], 0.28, color);
		});
	}
	/** Another canvas that shows the color display large, or none. */
	mirror(canvas?: HTMLCanvasElement) {
		this.#mirror = canvas;
		if (!canvas) return;
		[canvas.width, canvas.height] = [84 * FINE, 48 * FINE];
		this.#copy();
	}
	#copy() {
		const from = this.#middle?.canvas;
		const [x, y, wide, high] = [4, 4, 84, 48].map((mm) => mm * FINE);
		if (from) this.#mirror?.getContext('2d')!.drawImage(from, x, y, wide, high, 0, 0, wide, high);
	}
	/** Called before each picture. `looked` is whether anyone sees them. */
	show(looks: () => Looks, time: number, looked: boolean, still: boolean) {
		const since = Math.abs(time - this.#drawn);
		if (since < (looked || this.#mirror ? OFTEN : RARELY)) return;
		this.#drawn = time;
		const now = looks();
		// With its lamps on in the dark, the car dims them a bit (owner's manual, p93).
		for (const { material, light } of this.#all)
			material.emissiveIntensity = light * (now.lights ? 0.86 : 1);
		this.#dial(now);
		this.#right(now, still || time % 1 < 0.5);
		if (!this.#display?.show(now, still ? 0 : time)) return;
		this.#middle!.touch();
		this.#copy();
	}
	/** The clock, as the car has it: of twelve hours, with a colon that blinks each second. And its lamps. */
	#right({ lights, flat, airbags }: Looks, colon: boolean) {
		const at = new Date();
		const hour = at.getHours() % 12 || 12;
		const clock = `${hour}${String(at.getMinutes()).padStart(2, '0')}`.padStart(4);
		this.#clock?.show(`${clock}|${colon}|${lights}|${flat}|${airbags}`, (pen) => {
			pen.fillStyle = GROUND;
			pen.fillRect(0, 0, SIDE.wide, SIDE.high);
			[368, 450, 548, 628].forEach((x, k) => {
				if (clock[k] !== ' ')
					digit(pen, DIGITS[+clock[k]], [x / FINE - 1.6, -3.9], 0.4, CLOCK, k ? UNLIT : undefined);
			});
			pen.scale(1 / FINE, 1 / FINE);
			pen.fillStyle = colon ? CLOCK : UNLIT;
			for (const [x, y] of [
				[541, 108],
				[533, 164]
			])
				pen.fillRect(x - 8, y - 8, 16, 16);
			// Lane warning and eco mode are on in David's photos, and here they always are. The lamps' sign follows the lamps. Tire pressure is on
			// in his photos too, but here it waits for a puncture. Then it's on without blinking, since blinking means that the system itself is
			// broken (owner's manual, toyota-us-prius-v-my18 p481).
			pen.lineCap = pen.lineJoin = 'round';
			pen.strokeStyle = pen.fillStyle = GREEN;
			pen.lineWidth = 11;
			pen.lineCap = 'butt';
			pen.stroke(new Path2D(LANE));
			pen.lineCap = 'round';
			pen.save();
			pen.translate(301, 183);
			pen.rotate(0.42);
			pen.lineWidth = 7;
			pen.beginPath();
			pen.roundRect(-20, -46, 40, 92, 10);
			pen.stroke();
			pen.fillRect(-12, -28, 24, 14);
			pen.fillRect(-11, 24, 22, 10);
			pen.restore();
			write(pen, 'ECO', [90, 190], 297, 38, GREEN, { bold: 0.09 });
			write(pen, 'MODE', [90, 190], 342, 32, GREEN, { bold: 0.08 });
			pen.lineWidth = 6;
			if (lights) pen.stroke(new Path2D(LAMPS));
			pen.strokeStyle = ORANGE;
			pen.lineWidth = 8;
			if (flat) pen.stroke(new Path2D(TIRE));
			pen.strokeStyle = pen.fillStyle = RED;
			if (airbags) {
				pen.stroke(new Path2D(AIRBAG));
				pen.fill(new Path2D(HEAD));
			}
			pen.scale(FINE, FINE);
		});
	}
	/** Speed, shift position, and fuel. */
	#dial({ kmh, backward, low, burnt }: Looks) {
		const lit = bars(kmh);
		const fuel = fuelBars(burnt);
		this.#speed?.show(`${lit.join()}|${backward}|${low}|${fuel}`, (pen) => {
			pen.fillStyle = GROUND;
			pen.fillRect(0, 0, 122, 62);
			pen.scale(1 / FINE, 1 / FINE);
			pen.lineCap = 'butt';
			pen.lineJoin = 'round';
			pen.strokeStyle = GREEN;
			pen.lineWidth = 5;
			pen.beginPath();
			pen.roundRect(606, 42, 201, 53, 10);
			pen.stroke();
			write(pen, 'READY', [619, 793], 88, 39, GREEN);

			// The hundreds have only room for a 1.
			lit.forEach((on, k) => large(pen, on, SPEED.left + (k - 1) * SPEED.step + (k ? 0 : 12), LIT));
			write(pen, 'km/h', [441, 618], 563, 56, LIT, { leans: 0.2 });
			this.#shift(pen, backward, low);

			// Fuel, from R as in reserve to 1/1.
			FUEL.forEach(([x, y], k) => {
				pen.fillStyle = k < fuel ? LIT : '#15161a';
				const lean = k * 0.9;
				pen.beginPath();
				pen.moveTo(x, y + 24);
				pen.lineTo(x + lean, y);
				pen.lineTo(x + lean + 69, y);
				pen.lineTo(x + 69, y + 24);
				pen.fill();
			});
			pen.strokeStyle = pen.fillStyle = LIT;
			pen.lineWidth = 4;
			pen.stroke(new Path2D('M1146 285H1131C1108 370 1092 460 1091 560H1103M1101 423H1114'));
			const small = { leans: 0.12, bold: 0.12 };
			for (const [x, y, below] of [
				[1062, 283, '1'],
				[1039, 389, '2']
			] as const) {
				write(pen, '1', [x, x + 13], y + 30, 29, LIT, small);
				write(pen, below, [x + 27, x + (below === '1' ? 39 : 47)], y + 65, 29, LIT, small);
				pen.beginPath();
				pen.moveTo(x + 36, y);
				pen.lineTo(x + 2, y + 66);
				pen.stroke();
			}
			write(pen, 'R', [1040, 1074], 562, 47, LIT, small);
			pen.fill(new Path2D('M1238 325L1268 308V342Z'));
			pen.fill(
				new Path2D('M1280 296H1309V348H1314V356H1275V348H1280ZM1286 303V320H1303V303Z'),
				'evenodd'
			);
			pen.lineWidth = 5;
			pen.stroke(new Path2D('M1312 330H1317V340C1317 350 1330 350 1330 340V316L1314 296'));
			pen.scale(FINE, FINE);
		});
	}
	/** The one that's on stands in a thick frame, which is orange for R. B only shows once it goes forward. How B looks when it's on is a guess. */
	#shift(pen: CanvasRenderingContext2D, backward: boolean, low: boolean) {
		const high = backward ? 289 : 470;
		pen.fillStyle = backward ? ORANGE : LIT;
		const from = low && !backward ? 843 : 702;
		pen.fillRect(from, high, 112, 86);
		pen.fillStyle = GROUND;
		pen.fillRect(from + 21, high + 14, 68, 59);
		for (const [one, x, y] of [
			['R', 730, 360],
			['N', 731, 450],
			['D', 733, 541],
			['P', 882, 353],
			['B', 874, 541]
		] as const)
			if (one !== 'B' || !backward)
				write(pen, one, [x, x + 49], y, 55, LIT, { leans: 0.1, bold: 0.08 });
		pen.strokeStyle = LIT;
		pen.lineWidth = 8;
		// Where an arrow ends in the lit frame, it's cut out of it.
		const [way, tip] = backward ? [-1, 354] : [1, 496];
		pen.fillStyle = GROUND;
		pen.beginPath();
		pen.moveTo(802, tip + way * 10);
		pen.lineTo(786, tip - way * 30);
		pen.lineTo(818, tip - way * 30);
		pen.fill();
		pen.fillStyle = LIT;
		pen.beginPath();
		pen.arc(857, 424, 17, 0, 7);
		pen.fill();
		const ways = [
			['830 423', '791 423'],
			['834 402', '802 402', '802 354'],
			['834 445', '802 445', '802 496'],
			['856 449', '856 495']
		].map((one) => one.map((point) => point.split(' ').map(Number)));
		for (const one of backward ? ways.slice(0, 3) : ways) pointer(pen, one);
	}
	dispose() {
		for (const one of this.#all) one.dispose();
	}
}
