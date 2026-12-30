/**
 * The battery's power as light on a line, from David's phone app (car-logger, `ui/powerPicture.ts` and `logic/trace.ts`, MIT): into the battery to the
 * left, out of it to the right, with the last half minute sinking away below. There it shows what the car measures, here what the game works out.
 */
export interface Moment {
	/** Seconds of driving. */
	at: number;
	/** How far from the middle, -1 to 1. Positive leaves the battery. */
	share: number;
	engine: boolean;
}
export interface PowerFrame {
	width: number;
	height: number;
	now: number;
	trace: readonly Moment[];
	/** Where the bar ends right now, on its way to the last value. */
	share: number;
	/** How much of the engine's light is there, 0 to 1. */
	warm: number;
	/** How far the light has run, in pixels. Undefined without any. */
	run?: number;
}
type Rgb = [number, number, number];
export type Colors = Record<'out' | 'in' | 'fuel' | 'ink', Rgb>;

/** Seconds that the trace goes back. */
export const TRACE = 30;
/** The ends of the bar, in kW. */
const FULL = 30;
/** By the root, since most driving takes a few kilowatts only: a quarter of full power is half the way. */
export const barShare = (kw: number) => Math.sign(kw) * Math.min(1, Math.sqrt(Math.abs(kw) / FULL));

/** The trace with one more moment, and without what sank away. The one from before the edge stays, for the line that comes in from there. */
export function remember(trace: readonly Moment[], moment: Moment): Moment[] {
	const inside = trace.findIndex(({ at }) => at > moment.at - TRACE);
	return [...trace.slice(inside < 0 ? trace.length : Math.max(0, inside - 1)), moment];
}
/** The highest of late on one side, 0 to 1. It stays for a moment, then sinks. */
export function peak(trace: readonly Moment[], sign: 1 | -1, now: number): number {
	return trace.reduce(
		(highest, { at, share }) => Math.max(highest, share * sign - Math.max(0, now - at - 3) * 0.025),
		0
	);
}

/** The page's own colors. */
export function colorsOf(element: Element): Colors {
	const style = getComputedStyle(element);
	const rgb = (name: string): Rgb => {
		const hex = parseInt(style.getPropertyValue(name).trim().slice(1), 16);
		return [hex >> 16, (hex >> 8) & 255, hex & 255];
	};
	return { out: rgb('--use'), in: rgb('--charge'), fuel: rgb('--fuel'), ink: rgb('--ink') };
}
const rgba = ([r, g, b]: Rgb, alpha: number) => `rgba(${r},${g},${b},${alpha})`;
const pale = (color: Rgb): Rgb => color.map((c) => c + (255 - c) * 0.65) as Rgb;

/** Between two lights, and how long each is behind its front. */
export const GAP = 92;
const TAIL = 54;
const TICKS = [5, 10, 20].map(barShare);
const SOFT = [0, 0.25, 0.5, 0.75, 1];

export function drawPower(pen: CanvasRenderingContext2D, colors: Colors, frame: PowerFrame) {
	const { width, height, now, trace, share, warm, run } = frame;
	const middle = width / 2;
	const reach = middle - 8;
	/** Without room for the trace, the bar is all there is. */
	const barOnly = height < 38;
	const line = barOnly ? Math.min(17, height / 2) : Math.min(17, height * 0.28);
	const depth = height - line;
	const y = (at: number) => line + ((now - at) / TRACE) * depth;
	const x = (to: number) => middle + to * reach;
	const down = (color: Rgb, top: number) => {
		const fill = pen.createLinearGradient(0, line, 0, height);
		fill.addColorStop(0, rgba(color, top));
		fill.addColorStop(0.45, rgba(color, top * 0.42));
		fill.addColorStop(1, rgba(color, 0));
		return fill;
	};
	const glow = (cx: number, rx: number, ry: number, color: Rgb, alpha: number) => {
		pen.save();
		pen.translate(cx, line);
		pen.scale(rx, ry);
		const fill = pen.createRadialGradient(0, 0, 0, 0, 0, 1);
		for (const at of SOFT) fill.addColorStop(at, rgba(color, alpha * (1 - at) ** 2));
		pen.fillStyle = fill;
		pen.fillRect(-1, -1, 2, 2);
		pen.restore();
	};
	pen.clearRect(0, 0, width, height);

	// The scale: 5, 10, and 20 kW each way.
	pen.fillStyle = rgba(colors.ink, 0.1);
	pen.fillRect(middle - reach, line - 1, reach * 2, 2);
	pen.fillStyle = rgba(colors.ink, 0.2);
	for (const tick of TICKS)
		for (const at of [-tick, tick]) pen.fillRect(x(at) - 0.5, line - 4, 1, 8);

	// The engine: a warm light around the middle.
	if (warm > 0) glow(middle, Math.min(170, reach), line, colors.fuel, 0.5 * warm);

	// What was, in its colors, one side at a time.
	const points = trace.map(({ at, share: to }): [number, number] => [x(to), y(at)]);
	points.push([x(share), line]);
	if (!barOnly && points.length > 2) {
		const curve = new Path2D();
		curve.moveTo(...points[0]);
		for (let k = 1; k < points.length - 1; k++) {
			const [[px, py], [nx, ny]] = [points[k], points[k + 1]];
			curve.quadraticCurveTo(px, py, (px + nx) / 2, (py + ny) / 2);
		}
		curve.lineTo(...points.at(-1)!);
		const area = new Path2D(curve);
		area.lineTo(middle, line);
		area.lineTo(middle, points[0][1]);
		pen.lineJoin = 'round';
		for (const [side, left] of [
			['in', 0],
			['out', middle]
		] as const) {
			pen.save();
			pen.beginPath();
			pen.rect(left, line, middle, depth);
			pen.clip();
			pen.fillStyle = down(colors[side], 0.5);
			pen.fill(area);
			pen.strokeStyle = down(colors[side], 0.28);
			pen.lineWidth = 6;
			pen.stroke(curve);
			pen.strokeStyle = down(colors[side], 1);
			pen.lineWidth = 1.5;
			pen.stroke(curve);
			pen.restore();
		}
	}
	// When the engine ran: a warm thread down the middle.
	if (!barOnly) {
		pen.fillStyle = down(colors.ink, 0.22);
		pen.fillRect(middle - 0.5, line, 1, depth);
		pen.fillStyle = down(colors.fuel, 0.95);
		trace.forEach(({ at, engine }, k) => {
			if (!engine) return;
			const top = trace[k + 1] ? y(trace[k + 1].at) : line;
			pen.fillRect(middle - 1.5, top, 3, Math.max(0, Math.min(height, y(at)) - top));
		});
	}

	// Now.
	const way = share < 0 ? -1 : 1;
	const color = colors[share < 0 ? 'in' : 'out'];
	const length = Math.abs(share) * reach;
	if (length > 0.5) {
		const strength = 0.45 + 0.55 * Math.abs(share);
		const end = middle + way * length;
		const from = Math.min(middle, end);
		// The haze around it, as on the floor under the car.
		const haze = pen.createLinearGradient(0, 0, 0, line * 2);
		for (const at of SOFT)
			haze.addColorStop(at, rgba(color, 0.8 * strength * (1 - Math.abs(at - 0.5) * 2) ** 2));
		pen.fillStyle = haze;
		pen.fillRect(from, 0, length, line * 2);
		pen.save();
		pen.beginPath();
		if (way > 0) pen.rect(end, 0, width - end, line * 2);
		else pen.rect(0, 0, end, line * 2);
		pen.clip();
		glow(end, line, line, color, 0.8 * strength);
		pen.restore();

		const body = pen.createLinearGradient(middle, 0, end, 0);
		body.addColorStop(0, rgba(color, 0.35));
		body.addColorStop(1, rgba(color, 0.75 + 0.25 * Math.abs(share)));
		pen.fillStyle = body;
		pen.fillRect(from, line - 3, length, 6);

		if (run !== undefined) {
			// Out of the middle, or into it. Bright in front, so a still shows the way too.
			pen.save();
			pen.beginPath();
			pen.rect(from, 0, length, line * 2);
			pen.clip();
			const bright = pale(color);
			for (let head = run % GAP; head < length + TAIL; head += GAP) {
				const at = way > 0 ? middle + head : end + head;
				const light = pen.createLinearGradient(at - TAIL, 0, at, 0);
				light.addColorStop(0, rgba(bright, 0));
				light.addColorStop(0.92, rgba(bright, 0.8 * Math.min(1, head / 24)));
				light.addColorStop(1, rgba(bright, 0));
				pen.fillStyle = light;
				pen.fillRect(at - TAIL, line - 3, TAIL, 6);
			}
			pen.restore();
		}
		pen.fillStyle = rgba(pale(color), 0.95);
		pen.fillRect(end - 1.25, line - 7, 2.5, 14);
	}

	// The highest of late, once it's clear of the bar.
	for (const sign of [1, -1] as const) {
		const high = peak(trace, sign, now);
		const clear = (high - Math.max(0, share * sign)) * reach;
		if (clear <= 4) continue;
		pen.fillStyle = rgba(colors[sign > 0 ? 'out' : 'in'], 0.8 * Math.min(1, (clear - 4) / 10));
		pen.fillRect(x(high * sign) - 1, line - 5, 2, 10);
	}

	// The middle: the battery's place, warm while the engine runs.
	pen.fillStyle = rgba(colors.ink, 0.55);
	pen.fillRect(middle - 1, line - 7, 2, 14);
	if (warm > 0) {
		pen.fillStyle = rgba(colors.fuel, warm);
		pen.beginPath();
		pen.arc(middle, line, 5 * warm, 0, Math.PI * 2);
		pen.fill();
	}
}
