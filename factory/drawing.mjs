/**
 * Lengths off an exploded drawing in private/drawings: where a part's holes are to each other.
 *
 *   node factory/drawing.mjs                    # all of drawings.json, and how far off they are where we know better
 *   node factory/drawing.mjs front-knuckle
 *
 * The drawings are seen from one far-away point, the same for all, with up drawn upright. So one circle of a known size, seen as an ellipse, gives
 * its scale, and then any two points on a plane across the same axis have a length. **Only within one part**: parts in one
 * drawing have scales of their own, up to 9% apart, and are moved along bent dashed lines.
 *
 * To add one: cut and enlarge the drawing (`corner` and `zoom` say how), and read off the ellipse's extremes and the points. Numbers go in git, the picture never.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

/** How all these drawings look at a car's side, from the biggest circle that we know, the front disc: its width by its height, and how far its top is off the middle. */
const NARROW = 0.842;
const LEAN = 0.34;

/** How a plane is drawn: right by `a` and down by `b` per mm to the side, and up by `c` per mm of height. In enlarged pixels. */
export function view({ diameter, top, bottom }) {
	const scale = (bottom - top) / diameter;
	return { a: NARROW * scale, b: -LEAN * scale, c: scale * Math.sqrt(1 - LEAN * LEAN) };
}

/** Millimeters to the side and up, from the circle's middle. */
export function toPlane(circle, [x, y]) {
	const { a, b, c } = view(circle);
	const side = (x - (circle.left + circle.right) / 2) / a;
	return [side, (b * side - (y - (circle.top + circle.bottom) / 2)) / c];
}

export const DRAWINGS = JSON.parse(readFileSync(join(import.meta.dirname, 'drawings.json'), 'utf8'));

export function lengths(id) {
	const { circle, points, lengths: pairs } = DRAWINGS[id];
	return pairs.map(([p, q, known, why]) => {
		const [one, two] = [toPlane(circle, points[p]), toPlane(circle, points[q])];
		const length = Math.hypot(one[0] - two[0], one[1] - two[1]);
		return { p, q, length, known, why, off: known && (length / known - 1) * 100 };
	});
}

if (import.meta.filename === process.argv[1]) {
	const wanted = process.argv.slice(2);
	const all = [];
	for (const id of wanted.length ? wanted : Object.keys(DRAWINGS)) {
		const { figure, circle, points } = DRAWINGS[id];
		console.log(`${id} (${figure}), by ${circle.what}, ${circle.diameter} mm`);
		console.log('  ' + Object.entries(points).map(([name, at]) => `${name} ${toPlane(circle, at).map((v) => v.toFixed(0)).join(', ')}`).join('   '));
		for (const { p, q, length, known, why, off } of lengths(id)) {
			console.log(`  ${p} to ${q}: ${length.toFixed(1)} mm${known ? `, known ${known} (${why}): ${off > 0 ? '+' : ''}${off.toFixed(1)}%` : ''}`);
			if (known) all.push(off);
		}
	}
	if (all.length) console.log(`${all.length} known lengths: off by ${Math.sqrt(all.reduce((sum, v) => sum + v * v, 0) / all.length).toFixed(1)}% on average, ${Math.max(...all.map(Math.abs)).toFixed(1)}% at worst`);
}
