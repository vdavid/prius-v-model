/**
 * How the third row's cushion sinks when its back folds: four bars. The cushion hangs with its ear on the back, and with its knee on an arm
 * whose foot is on the floor. `node assemblies/rear-row/linkage.mjs` writes the couplings from the pins in blender/seats.json.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = join(import.meta.dirname, '../..');
const { hinge, ear, knee, foot, fold, recline } = JSON.parse(readFileSync(join(root, 'blender/seats.json'), 'utf8')).third;
const rad = Math.PI / 180;
/** Around the car's +x: what points up goes to the front. Places are [up, front]. */
export const turned = ([y, z], by) => [y * Math.cos(by * rad) - z * Math.sin(by * rad), y * Math.sin(by * rad) + z * Math.cos(by * rad)];
const minus = (a, b) => a.map((value, k) => value - b[k]);
const plus = (a, b) => a.map((value, k) => value + b[k]);
const angle = (a, b) => Math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]) / rad;
const way0 = minus(ear, foot);

/** `{ arm, cushion }` in degrees, as the car sees them, when the back has turned by `by`. */
export function solve(by) {
	const at = plus(hinge, turned(minus(ear, hinge), by));
	const [rod, arm] = [Math.hypot(...minus(knee, ear)), Math.hypot(...minus(knee, foot))];
	// Where two circles meet, on the side where it is at rest.
	const way = minus(at, foot);
	const far = Math.hypot(...way);
	const along = (arm * arm - rod * rod + far * far) / (2 * far);
	const off = Math.sqrt(arm * arm - along * along);
	const [u, side] = [way.map((value) => value / far), Math.sign(way0[0] * (knee[1] - foot[1]) - way0[1] * (knee[0] - foot[0]))];
	const k = [foot[0] + u[0] * along - u[1] * off * side, foot[1] + u[1] * along + u[0] * off * side];
	return { arm: angle(minus(knee, foot), minus(k, foot)), cushion: angle(minus(knee, ear), minus(k, at)), knee: k };
}


if (import.meta.filename === process.argv[1]) {
	const file = join(root, 'parts/couplings.json');
	const all = JSON.parse(readFileSync(file, 'utf8'));
	const steps = Array.from({ length: 42 }, (_, k) => -recline + ((fold + recline) * k) / 41);
	const round = (value) => +value.toFixed(3);
	const fact = (points) => ({ value: points.map((one) => one.map(round)), unit: 'deg', source: 'linkage', basis: 'estimated', why: 'The pins are guesses, set so that the cushion clears the folded back' });
	const mine = [
		{ id: 'third-seat-left-arm-by-fold', type: 'table', why: 'Folding the back lets the cushion down on its front arm. Worked out from the pins by assemblies/rear-row/linkage.mjs. The pins are guesses', input: 'third-seat-left-fold', output: 'third-seat-left-arm-turn', points: fact(steps.map((by) => [by, solve(by).arm])) },
		{ id: 'third-seat-left-cushion-by-fold', type: 'table', why: 'The cushion hangs on the back, and stays nearly level', input: 'third-seat-left-fold', output: 'third-seat-left-cushion-sink', points: fact(steps.map((by) => [by, solve(by).cushion - by])) },
		...['arm', 'cushion'].map((one) => ({ id: `third-seat-right-${one}-by-fold`, type: 'table', why: 'As on the left', input: 'third-seat-right-fold', output: `third-seat-right-${one === 'arm' ? 'arm-turn' : 'cushion-sink'}`, like: `third-seat-left-${one}-by-fold` }))
	];
	const ids = new Set(mine.map(({ id }) => id));
	writeFileSync(file, JSON.stringify([...all.filter(({ id }) => !ids.has(id)), ...mine]));
	for (const by of [-recline, 0, 40, 80, fold]) console.log(by, solve(by));
}
