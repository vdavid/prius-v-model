/**
 * What the car's own displays show while driving: speed, READY, shift position, and fuel on the left, the color display in the middle (`display.ts`),
 * the clock, and the temperature outside on the climate panel, where this car has it. The car's labels (labels/screen-*.svg) have all of them
 * standing still. This paints over those spots of their pictures and leaves the rest. **Another drawing there needs other places here.**
 */
import { CanvasTexture, Color, type MeshStandardMaterial } from 'three';
import type { Car } from '../../car/car';
import { REAL } from '../real';
import { Display, type Shown } from './display';

/** Pixels per mm. */
const FINE = 12;
const LIT = '#f6f8f2';
const UNLIT = '#141416';
const GROUND = '#08080a';
/** The bars of a digit as the label draws its 8, clockwise from the top, then the middle. In mm. */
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
/** From one digit to the next, and how much farther right they stand than on the label, so that a 1 fits before them. */
const [STEP, SHIFT] = [18, 4];
/** How high the frame around the shift position that's on begins. */
const FRAMES = { D: 41.6, R: 24.8 };
type Gear = keyof typeof FRAMES;
/** The fuel gauge's bars from below. */
const FUEL = Array.from({ length: 9 }, (_, k) => [98 + k * 0.275, 47 - k * 2.9]);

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
		material: MeshStandardMaterial,
		readonly wide: number,
		readonly high: number,
		light = 0.6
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

export interface Looks extends Shown {
	kmh: number;
	backward: boolean;
	/** Liters that all drives so far took. */
	burnt: number;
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
		this.#clock = screen('screen-clock', 46, 26);
		this.#middle = screen('screen-display', 92, 56, 0.9);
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
		this.#dial(now);
		const at = new Date();
		const clock = `${String(at.getHours()).padStart(2)}${String(at.getMinutes()).padStart(2, '0')}`;
		this.#clock?.show(clock, (pen) => {
			pen.fillStyle = GROUND;
			pen.fillRect(0, 0, 46, 26);
			[0.75, 8.23, 17.47, 24.95].forEach((x, k) => {
				if (clock[k] !== ' ') digit(pen, DIGITS[+clock[k]], [x, -3.94], 0.44, LIT);
			});
			pen.fillStyle = LIT;
			pen.fillRect(16.48, 14.65, 1.1, 1.1);
			pen.fillRect(16.78, 10.8, 1.1, 1.1);
		});
		if (!this.#display?.show(now, still ? 0 : time)) return;
		this.#middle!.touch();
		this.#copy();
	}
	#dial({ kmh, backward, burnt }: Looks) {
		const lit = bars(kmh);
		const gear: Gear = backward ? 'R' : 'D';
		const fuel = fuelBars(burnt);
		this.#speed?.show(`${lit.join()}|${gear}|${fuel}`, (pen) => {
			pen.fillStyle = GROUND;
			pen.fillRect(2, 24, 42.5, 28.5);
			// The frames around P, and around the other one of D and R, go. The letters stay.
			pen.strokeStyle = GROUND;
			pen.lineWidth = 1.3;
			pen.strokeRect(64.5, 23.5, 9, 7.6);
			pen.lineWidth = 1.1;
			for (const high of Object.values(FRAMES)) pen.strokeRect(77.6, high, 9, 7.4);
			pen.strokeStyle = LIT;
			pen.lineWidth = 0.7;
			pen.strokeRect(77.6, FRAMES[gear], 9, 7.4);
			// The place of the hundreds has only room for a 1, so its dark bars stay out.
			lit.forEach((on, k) =>
				digit(pen, on, [(k - 1) * STEP + SHIFT, 0], 1, LIT, k ? UNLIT : undefined)
			);
			FUEL.forEach(([x, y], k) => {
				pen.fillStyle = k < fuel ? LIT : '#1c1c1f';
				pen.fillRect(x, y, 8, 2.3);
			});
		});
	}
	dispose() {
		for (const one of this.#all) one.dispose();
	}
}
