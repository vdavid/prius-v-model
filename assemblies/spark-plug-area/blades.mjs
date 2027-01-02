/**
 * How the front wipers' blades follow the glass: for every angle of a spindle, how far the arm's spring lets it down, how the blade rocks on its hook,
 * and how its two halves bend. Measured on the windshield of assemblies/glass, so run it again when that changed:
 *
 *   node assemblies/spark-plug-area/blades.mjs      # writes blades.json for build.py, and the tables in parts/couplings.json
 *
 * In the wiper link's own axes, as linkage.mjs has them: `u` from the right spindle to the left one, `v` up along the glass, `w` out along the spindles.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { scene } from '../../blender/scene.mjs';
import { angles, span } from './linkage.mjs';

const LAYOUT = JSON.parse(readFileSync(join(import.meta.dirname, 'layout.json'), 'utf8'));
const L = LAYOUT.link, deg = 180 / Math.PI;
const minus = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a.reduce((sum, v, i) => sum + v * b[i], 0);
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => a.map((v) => v / Math.hypot(...a));
const spin = ([x, y], by) => [x * Math.cos(by / deg) - y * Math.sin(by / deg), x * Math.sin(by / deg) + y * Math.cos(by / deg)];
const U = unit(minus(L.left, L.right));
const W = unit(cross(U, cross([0, Math.cos(L.tilt / deg), Math.sin(L.tilt / deg)], U)));
const V = cross(W, U);
const ORIGIN = [L.right[0], L.right[1] + LAYOUT.lift, L.right[2] - LAYOUT.axle - LAYOUT.back];

/**
 * The arms, from the spindle: the hinge, the hook that holds the blade, and which way the blade lies, by photos of used ones. `turn`: how they sit on
 * the spindle's teeth. The glass decides that, since a blade has to stay on it all the way. `halves`: how much of the blade is toward the spindle, and beyond the hook.
 */
export const ARMS = {
	right: { u: 0, hinge: [-95, 11], hook: [-510, 135], slope: [-1, 0.2], turn: -3.6, halves: [200, 200] },
	left: { u: span, hinge: [-115, 27], hook: [-552, 149], slope: [-1, 0.15], turn: 1, halves: [385, 315] }
};

/** How high the glass's outer face stands over the plane of the spindles' ends, or null beside it. `axes` leads into another wiper's own. */
export async function surface(pane = 'windshield', axes = own) {
	// The pane and its black print count together: the highest is what the lip touches.
	const pieces = (await scene(['glass'])).parts({}, (name) => name === pane).map(({ points, index }) => ({ index, corners: Array.from({ length: points.length / 3 }, (_, i) => axes([points[i * 3], points[i * 3 + 1], points[i * 3 + 2]])) }));
	return (a, b) => {
		let best = null;
		for (const { index, corners } of pieces) for (let i = 0; i < index.length; i += 3) {
			const [p, q, r] = [0, 1, 2].map((k) => corners[index[i + k]]);
			const size = (q[1] - r[1]) * (p[0] - r[0]) + (r[0] - q[0]) * (p[1] - r[1]);
			if (Math.abs(size) < 1e-9) continue;
			const l = ((q[1] - r[1]) * (a - r[0]) + (r[0] - q[0]) * (b - r[1])) / size, m = ((r[1] - p[1]) * (a - r[0]) + (p[0] - r[0]) * (b - r[1])) / size;
			if (l < -1e-6 || m < -1e-6 || l + m > 1 + 1e-6) continue;
			const high = l * p[2] + m * q[2] + (1 - l - m) * r[2];
			if (best === null || high > best) best = high;
		}
		return best;
	};
}

/** A place of the car, in mm, in the link's axes. */
export const own = (p) => { const d = minus(p, ORIGIN); return [dot(d, U), dot(d, V), dot(d, W)]; };

/** Least squares by Gauss, for the few numbers below. */
export function solve(rows, values) {
	const n = rows[0].length, m = Array.from({ length: n }, (_, i) => [...Array.from({ length: n }, (_, j) => rows.reduce((sum, row) => sum + row[i] * row[j], 0)), rows.reduce((sum, row, k) => sum + row[i] * values[k], 0)]);
	for (let i = 0; i < n; i++) { const pivot = m.slice(i).reduce((best, row, k) => (Math.abs(row[i]) > Math.abs(m[best][i]) ? i + k : best), i); [m[i], m[pivot]] = [m[pivot], m[i]]; for (let k = 0; k < n; k++) if (k !== i) { const by = m[k][i] / m[i][i]; for (let j = i; j <= n; j++) m[k][j] -= by * m[i][j]; } }
	return m.map((row, i) => row[n] / row[i]);
}

/** The glass below a blade as height, slope, and how it curves away on each side of the hook. */
export function below(height, one, by) {
	const hook = spin(one.hook, one.turn), way = unit(spin(one.slope, one.turn));
	const rows = [], values = [];
	for (let x = -one.halves[0]; x <= one.halves[1]; x += (one.halves[0] + one.halves[1]) / 40) {
		const [a, b] = spin([hook[0] + way[0] * x, hook[1] + way[1] * x], by);
		const high = height(one.u + a, b);
		if (high === null) continue;
		rows.push([1, x, x < 0 ? x * x : 0, x > 0 ? x * x : 0]);
		values.push(high);
	}
	const fit = solve(rows, values);
	return { fit, on: rows.length / 41, off: Math.max(...rows.map((row, k) => Math.abs(dot(row, fit) - values[k]))) };
}

if (import.meta.filename === process.argv[1]) {
	const height = await surface();
	const file = join(import.meta.dirname, '../../parts/couplings.json');
	const list = JSON.parse(readFileSync(file, 'utf8'));
	const out = {};
	for (const [side, one] of Object.entries(ARMS)) {
		const hinge = spin(one.hinge, one.turn), hook = spin(one.hook, one.turn), slope = unit(spin(one.slope, one.turn));
		const rest = below(height, one, 0), long = Math.hypot(...minus(hook, hinge));
		const round = (v) => Math.round(v * 1000) / 1000;
		out[side] = { hinge: hinge.map(round), hook: hook.map(round), slope: slope.map(round), halves: one.halves, rest: rest.fit.map((v) => Number(v.toPrecision(6))) };
		const tables = { 'wiper-arm-SIDE-press': [], 'wiper-blade-SIDE-rock': [], 'wiper-blade-SIDE-heel-bend': [], 'wiper-blade-SIDE-tip-bend': [] };
		let worst = 0, least = 1;
		for (let crank = 0; crank <= 180; crank += 10) {
			const by = angles(crank)[`wiper-spindle-${side}-turn`];
			const { fit, off, on } = below(height, one, by);
			worst = Math.max(worst, off); least = Math.min(least, on);
			const press = Math.asin((fit[0] - rest.fit[0]) / long);
			const values = [press, Math.atan(fit[1]) - Math.atan(rest.fit[1]) - press, -(fit[2] - rest.fit[2]) * one.halves[0], (fit[3] - rest.fit[3]) * one.halves[1]];
			Object.values(tables).forEach((points, k) => points.push([Math.round(by * 100) / 100, Math.round(values[k] * deg * 100) / 100]));
		}
		console.log(`${side}: within ${worst.toFixed(1)} mm of the glass, and ${Math.round(least * 100)}% on it at least`);
		for (const [name, points] of Object.entries(tables)) {
			const joint = name.replace('SIDE', side), all = points.map((p) => p[1]);
			points.sort((a, b) => a[0] - b[0]);
			console.log(`  ${joint}: ${Math.min(...all)} to ${Math.max(...all)}`);
			const entry = {
				id: `${joint}-by-glass`, type: 'table', input: `wiper-spindle-${side}-turn`, output: joint,
				points: { value: points.filter((p, k) => !k || p[0] - points[k - 1][0] > 0.05), unit: 'deg', source: 'reasoning', basis: 'fitted' },
				why: 'The arm’s spring keeps the blade on the glass. Measured on the model’s windshield by assemblies/spark-plug-area/blades.mjs.'
			};
			const at = list.findIndex((other) => other.id === entry.id);
			at < 0 ? list.push(entry) : (list[at] = entry);
		}
	}
	writeFileSync(join(import.meta.dirname, 'blades.json'), JSON.stringify(out, null, '\t') + '\n');
	if (!process.argv.includes('--dry')) {
		writeFileSync(file, JSON.stringify(list, null, 2) + '\n');
		// Laid out as the list always is, so that others' changes stay readable.
		execFileSync('go', ['run', './cmd/parts', 'fmt', file], { cwd: join(import.meta.dirname, '../..') });
	}
}
