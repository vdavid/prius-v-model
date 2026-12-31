/** Where the names of parts stand in a picture: beside their part, inside the picture, and never on each other. */
import type { Tag } from '../types';

export interface Spot {
	/** The part, in pixels. */
	at: [number, number];
	side: Tag['side'];
	/** The name's own size. */
	w: number;
	h: number;
}
export interface Placed {
	at: [number, number];
	/** Its upper left corner. */
	x: number;
	y: number;
	/** Where the line from the part meets it. */
	edge: [number, number];
}
const clamp = (v: number, low: number, high: number) => Math.min(Math.max(v, low), high);
const GAP = 5;
/** How much of the lower left corner the map takes. */
const MAP = [80, 112];
const BUTTONS = 56;

export function settle(spots: Spot[], { wide, high }: { wide: number; high: number }): Placed[] {
	const far = wide < 500 ? 24 : 42;
	const inside = (one: { x: number; y: number; w: number; h: number }) => {
		one.x = clamp(one.x, one.w / 2 + GAP, Math.max(wide - one.w / 2 - GAP, one.w / 2 + GAP));
		// The little map and the buttons stand in the lower corners.
		const low = one.y + one.h / 2;
		if (low > high - MAP[1]) one.x = Math.max(one.x, MAP[0] + one.w / 2);
		one.y = clamp(one.y, one.h / 2 + GAP, Math.max(high - one.h / 2 - BUTTONS, one.h / 2 + GAP));
	};
	const all = spots.map(({ at, side, w, h }) => {
		const across = side === 'left' ? -1 : side === 'right' ? 1 : 0;
		const up = side === 'up' ? -1 : side === 'down' ? 1 : -0.35;
		const one = {
			at,
			w,
			h,
			x: at[0] + across * (far + w / 2),
			y: at[1] + (across ? up * far : up * (far + h / 2))
		};
		inside(one);
		return one;
	});
	// From top to bottom as they'd like to stand, and they keep that order while they make room for each other.
	const line = all.toSorted((a, b) => a.y - b.y || a.at[1] - b.at[1]);
	for (let round = 0; round < 12; round++)
		for (const [k, a] of line.entries())
			for (const b of line.slice(k + 1)) {
				if (Math.abs(a.x - b.x) >= (a.w + b.w) / 2 + GAP) continue;
				const over = (a.h + b.h) / 2 + GAP - (b.y - a.y);
				if (over <= 0) continue;
				a.y -= over / 2;
				b.y += over / 2;
				inside(a);
				inside(b);
			}
	return all.map(({ at, w, h, x, y }) => {
		const [vx, vy] = [at[0] - x, at[1] - y];
		const by = Math.min(w / 2 / Math.max(Math.abs(vx), 1), h / 2 / Math.max(Math.abs(vy), 1), 1);
		return { at, x: x - w / 2, y: y - h / 2, edge: [x + vx * by, y + vy * by] };
	});
}
