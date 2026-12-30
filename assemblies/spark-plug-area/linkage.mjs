/**
 * The wiper's bars, worked out from layout.json: how far each one has turned for every place of the motor's crank. The tables in
 * parts/couplings.json come from here, and the test holds them to it:
 *
 *   node assemblies/spark-plug-area/linkage.mjs      # writes them, and prints the sweep
 *
 * Seen from outside, along the spindles: `u` from the right spindle to the left one, `v` up along the glass. Counterclockwise is positive.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import LAYOUT from './layout.json' with { type: 'json' };

const L = LAYOUT.link;
export const span = Math.hypot(...L.left.map((v, i) => v - L.right[i]));
const deg = 180 / Math.PI;
const gap = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
const way = (p, q) => Math.atan2(q[1] - p[1], q[0] - p[0]);
const turned = ([x, y], a) => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];

/** Where a bar of `r` from `p` meets one of `s` from `q`: the crossing on the side of the line that `side` says. */
function meet(p, r, q, s, side) {
	const d = gap(p, q);
	const along = (r * r - s * s + d * d) / (2 * d);
	const off = Math.sqrt(Math.max(0, r * r - along * along)) * side;
	const [x, y] = [(q[0] - p[0]) / d, (q[1] - p[1]) / d];
	return [p[0] + x * along - y * off, p[1] + y * along + x * off];
}

/** Places of all pins with the crank turned by `by` degrees. The bars' lengths are what they're at rest. */
export function pins(by) {
	const [right, left] = [[0, 0], [span, 0]];
	const rest = { tieRight: L.tieRight, tieLeft: [span + L.tieLeft[0], L.tieLeft[1]], rodPin: [span + L.rodPin[0], L.rodPin[1]], crank: L.crank };
	const crank = turned([L.crank[0] - L.shaft[0], L.crank[1] - L.shaft[1]], by / deg).map((v, i) => v + L.shaft[i]);
	const rodPin = meet(crank, gap(rest.crank, rest.rodPin), left, gap(left, rest.rodPin), 1);
	const turn = way(left, rodPin) - way(left, rest.rodPin);
	const tieLeft = turned(L.tieLeft, turn).map((v, i) => v + left[i]);
	const tieRight = meet(tieLeft, gap(rest.tieLeft, rest.tieRight), right, gap(right, rest.tieRight), -1);
	return { right, left, crank, rodPin, tieLeft, tieRight, rest };
}

/** Degrees from rest: both spindles, the crank's rod within the crank, and the tie rod within the left spindle. */
export function angles(by) {
	const { right, left, crank, rodPin, tieLeft, tieRight, rest } = pins(by);
	const near = (a) => ((((a * deg + 180) % 360) + 360) % 360) - 180;
	const leftTurn = near(way(left, rodPin) - way(left, rest.rodPin));
	return {
		'wiper-spindle-left-turn': leftTurn,
		'wiper-spindle-right-turn': near(way(right, tieRight) - way(right, rest.tieRight)),
		// The crank goes all the way around, so its rod turns back against it.
		'wiper-crank-rod-turn': near(way(crank, rodPin) - way(rest.crank, rest.rodPin)) - by,
		'wiper-tie-rod-turn': near(way(tieLeft, tieRight) - way(rest.tieLeft, rest.tieRight)) - leftTurn
	};
}

export const STEPS = Array.from({ length: 37 }, (_, k) => k * 10);

if (import.meta.filename === process.argv[1]) {
	const file = join(import.meta.dirname, '../../parts/couplings.json');
	const list = JSON.parse(readFileSync(file, 'utf8'));
	for (const joint of Object.keys(angles(0))) {
		const points = STEPS.map((by) => [by, Math.round(angles(by)[joint] * 100) / 100]);
		const all = points.map((p) => p[1]);
		console.log(`${joint}: ${Math.min(...all)} to ${Math.max(...all)}`);
		const entry = {
			id: `${joint}-by-motor`, type: 'table', input: 'wiper-crank-turn', output: joint,
			points: { value: points, unit: 'deg', source: 'photos', basis: 'fitted' },
			why: 'Worked out from the bars’ lengths by assemblies/spark-plug-area/linkage.mjs. Off by up to 0.2 degrees between the points.'
		};
		const at = list.findIndex((one) => one.id === entry.id);
		at < 0 ? list.push(entry) : (list[at] = entry);
	}
	writeFileSync(file, JSON.stringify(list, null, 2) + '\n');
}
