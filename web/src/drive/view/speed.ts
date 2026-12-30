/**
 * The instruments' left screen while driving: speed, READY, and the shift position. The car's own label (labels/screen-speed.svg, 122 x 62 mm)
 * has them standing still, as 0 km/h in P. This paints over those two spots of its picture and leaves the rest. **Another drawing there needs
 * other places here.**
 */
import { CanvasTexture, Color, type MeshStandardMaterial } from 'three';

const [WIDE, HIGH] = [122, 62];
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

/** Which bars are lit, from the hundreds to the ones. None for a leading zero. */
export function bars(kmh: number): number[] {
	const whole = String(Math.min(Math.max(Math.round(kmh), 0), 199)).padStart(3);
	return [...whole].map((digit) => (digit === ' ' ? 0 : DIGITS[+digit]));
}

export class SpeedScreen {
	readonly #context: CanvasRenderingContext2D;
	readonly #texture: CanvasTexture;
	readonly #label: CanvasImageSource;
	readonly #bars = BARS.map((bar) => new Path2D(bar));
	#shown = '';

	/** Takes over the label's material. */
	constructor(material: MeshStandardMaterial) {
		const canvas = document.createElement('canvas');
		[canvas.width, canvas.height] = [WIDE * FINE, HIGH * FINE];
		this.#context = canvas.getContext('2d')!;
		const from = material.map!;
		this.#label = from.image as CanvasImageSource;
		const texture = new CanvasTexture(canvas);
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
		material.emissiveIntensity = 0.6;
		material.needsUpdate = true;
		this.show(0, false);
	}

	/** Draws only when something on it changes. */
	show(kmh: number, backward: boolean) {
		const lit = bars(kmh);
		const gear: Gear = backward ? 'R' : 'D';
		const now = `${lit.join()}|${gear}`;
		if (now === this.#shown) return;
		this.#shown = now;
		const context = this.#context;
		context.setTransform(FINE, 0, 0, FINE, 0, 0);
		context.drawImage(this.#label, 0, 0, WIDE, HIGH);
		context.fillStyle = GROUND;
		context.fillRect(2, 24, 42.5, 28.5);
		// The frame around the P goes, and the P stays.
		context.strokeStyle = GROUND;
		context.lineWidth = 1.3;
		context.strokeRect(64.5, 23.5, 9, 7.6);
		context.strokeStyle = LIT;
		context.lineWidth = 0.7;
		context.strokeRect(77.6, FRAMES[gear], 9, 7.4);
		lit.forEach((on, k) => {
			context.setTransform(FINE, 0, 0, FINE, ((k - 1) * STEP + SHIFT) * FINE, 0);
			this.#bars.forEach((bar, bit) => {
				const shines = (on >> bit) & 1;
				// The place of the hundreds has only room for a 1, so its dark bars stay out.
				if (!shines && !k) return;
				context.fillStyle = shines ? LIT : UNLIT;
				context.fill(bar);
			});
		});
		this.#texture.needsUpdate = true;
	}
	dispose() {
		this.#texture.dispose();
	}
}
