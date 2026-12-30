/**
 * How the rear blade follows the rear window: for every angle of the shaft, how far the arm's spring lets it down, how the blade rocks, and how both
 * halves of its rubber bend. Changed the glass? Run it, then build:
 *
 *   node assemblies/rear-wiper/glass.mjs      # writes glass.json for build.py, and the tables in parts/couplings.json
 *
 * Its axes, seen from behind the car: `u` to the car's right, `v` up along the glass, `w` out along the shaft, from where that comes through the glass.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { below, surface } from '../spark-plug-area/blades.mjs';

const deg = 180 / Math.PI;
const dot = (a, b) => a.reduce((sum, v, i) => sum + v * b[i], 0);
/** Where the shaft comes through, and which way it looks: square to the glass there, by assemblies/body. */
export const HOLE = [-12, 1118, -2230.56], W = [0, 0.58865, -0.80839];
const U = [-1, 0, 0], V = [0, 0.80839, 0.58865];
export const own = (p) => { const d = p.map((v, i) => v - HOLE[i]); return [dot(d, U), dot(d, V), dot(d, W)]; };
export const ARM = { u: 0, hinge: [-52, 2], hook: [-250, 12], slope: [-1, 0.03], turn: 0, halves: [165, 140] };
export const SWEEP = 140;

if (import.meta.filename === process.argv[1]) {
	const height = await surface('rear-window', own);
	const rest = below(height, ARM, 0), long = Math.hypot(ARM.hook[0] - ARM.hinge[0], ARM.hook[1] - ARM.hinge[1]);
	const tables = { 'rear-wiper-arm-press': [], 'rear-wiper-blade-rock': [], 'rear-wiper-heel-bend': [], 'rear-wiper-tip-bend': [] };
	let worst = 0, least = 1;
	for (let by = 0; by <= SWEEP; by += 7) {
		const { fit, off, on } = below(height, ARM, -by);
		worst = Math.max(worst, off); least = Math.min(least, on);
		const press = Math.asin((fit[0] - rest.fit[0]) / long);
		const values = [press, Math.atan(fit[1]) - Math.atan(rest.fit[1]) - press, -(fit[2] - rest.fit[2]) * ARM.halves[0], (fit[3] - rest.fit[3]) * ARM.halves[1]];
		Object.values(tables).forEach((points, k) => points.push([by, Math.round(values[k] * deg * 100) / 100]));
	}
	console.log(`within ${worst.toFixed(1)} mm of the glass, and ${Math.round(least * 100)}% on it at least`, rest.fit);
	const file = join(import.meta.dirname, '../../parts/couplings.json'), list = JSON.parse(readFileSync(file, 'utf8'));
	for (const [joint, points] of Object.entries(tables)) {
		const all = points.map((p) => p[1]);
		console.log(`  ${joint}: ${Math.min(...all)} to ${Math.max(...all)}`);
		const entry = { id: `${joint}-by-glass`, type: 'table', input: 'rear-wiper-turn', output: joint, points: { value: points, unit: 'deg', source: 'reasoning', basis: 'fitted' }, why: 'The arm’s spring keeps the blade on the glass. Measured on the model’s rear window by assemblies/rear-wiper/glass.mjs.' };
		const at = list.findIndex((one) => one.id === entry.id);
		at < 0 ? list.push(entry) : (list[at] = entry);
	}
	writeFileSync(join(import.meta.dirname, 'glass.json'), JSON.stringify({ hole: HOLE, out: W, ...ARM, rest: rest.fit.map((v) => Number(v.toPrecision(6))) }, null, '\t') + '\n');
	if (!process.argv.includes('--dry')) writeFileSync(file, JSON.stringify(list, null, 2) + '\n');
}
