/**
 * The way of the exhaust gas back into the engine as a line through the model, and a simple picture of when it flows. The film (egr-film.mjs) and
 * the site's lesson (web/src/course/egr/) both draw from here, so they can't disagree. No Node in here, since browsers load it.
 *
 * Places are the car's, in meters, along the middle of what assemblies/exhaust and assemblies/intake have as ways: `exhaust-gas-back` in leaks.mjs
 * tests those. How much flows is no measurement: only its limits are published (see `gasOf`).
 */
const bay = (x, y, z) => [x / 1000, (y + 25) / 1000, (z + 1370) / 1000];

/** From where the four exhaust pipes meet to where the manifold's way parts. */
export const TRUNK = [
	[0.022, 0.508, 1.316], [0.08, 0.565, 1.29], [0.114, 0.625, 1.248], [0.122, 0.674, 1.212], [0.1242, 0.702, 1.2457],
	bay(127.6, 700, -48), bay(130.8, 721, 22), bay(134, 742, 92), bay(131, 746, 118), bay(132, 738, 134), bay(142, 700, 141), bay(152, 652, 150), bay(154, 647, 188),
	bay(152, 648, 214), bay(145, 656, 244), bay(124, 677, 274), bay(104, 699, 296), bay(80, 707, 305), bay(56, 706, 306), bay(54.5, 676, 300), bay(46, 660, 295), bay(-137, 660, 295)
];
const xs = [0, 1, 2, 3].map((k) => -268.2 + 87.5 * k);
/** And from there into each cylinder, 1 to 4, through halves that part again. */
export const TWIGS = xs.map((x, k) => {
	const half = (xs[k < 2 ? 0 : 2] + xs[k < 2 ? 1 : 3]) / 2;
	return [bay(-137, 660, 295), bay(-137, 662, 307.5), bay(half, 662, 307.5), bay(half, 676, 300), bay(x, 676, 300), bay(x, 699, 306), bay(x, 716, 285), bay(x, 700, 246), bay(x, 684, 222)];
});
const away = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** A line one can walk: `at(meters)` gives a place, and `long` is how far it goes. */
export function walk(points) {
	const marks = [0];
	for (let k = 1; k < points.length; k++) marks.push(marks[k - 1] + away(points[k - 1], points[k]));
	const long = marks.at(-1);
	return {
		long,
		marks,
		at(far) {
			const by = Math.min(Math.max(far, 0), long);
			let k = 1;
			while (k < marks.length - 1 && marks[k] < by) k++;
			const t = (by - marks[k - 1]) / (marks[k] - marks[k - 1] || 1);
			return points[k - 1].map((v, a) => v + (points[k][a] - v) * t);
		}
	};
}
export const WAYS = TWIGS.map((twig) => walk([...TRUNK, ...twig.slice(1)]));
/** How far along the cooler starts, where it ends, and where the valve's disc sits, in meters. The same on all four. */
export const [HOT, COLD, DISC] = [4, 7, 8].map((k) => WAYS[0].marks[k]);

const ramp = (from, to, x) => { const t = Math.min(Math.max((x - from) / (to - from), 0), 1); return t * t * (3 - 2 * t); };
/** The most that Toyota's paper has in its figures: 15 of 100 parts in the cylinder. */
export const MOST = 15;
/**
 * What the valve does and what follows, for how hard the engine works (`load`, 0 to 100), its coolant (`temp`, °C), and how clogged the way is
 * (`soot`, 0 to 100). `open`: 0 to 1. `share`: exhaust gas in the cylinder, in percent. `heat` of the burn and `pull` against the throttle, 0 to 1,
 * are only for a picture. Published: shut when idling, tests only above 70 to 75 °C, open up to full power, and 15%. The curve between is ours.
 */
export function gasOf({ load, temp, soot = 0 }) {
	const wanted = ramp(6, 45, load) * ramp(60, 75, temp);
	const free = 1 - 0.96 * (soot / 100) ** 1.4;
	// It opens farther against dirt, as long as it can.
	const open = wanted ? Math.min(1, (0.75 * wanted) / Math.max(free, 0.2)) : 0;
	const share = MOST * Math.min(wanted, (open / 0.75) * free);
	const l = load / 100;
	return { open, share, wanted, heat: Math.min(1, 0.22 + 0.86 * l - 0.021 * share), pull: Math.max(0, 0.95 - 0.85 * l - 0.02 * share) };
}
