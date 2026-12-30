/**
 * What moves along with what, by parts/couplings.json (docs/format.md, "Couplings"). The only place with the rules: pictures, tests, and
 * clash.py all ask here, and an app can too, since it needs nothing but the lists.
 *
 *   node blender/couplings.mjs '{ "crankshaft-turn": 90 }'          where everything stands
 *   node blender/couplings.mjs --rpm '{ "front-hub-turn": 420 }'    the same for speeds
 *   node blender/couplings.mjs --poses < list.json                  a list of such objects, as poses of nodes (for clash.py)
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { motions, nodesOf } from './motions.mjs';

const deg = 180 / Math.PI;

/** Every coupling. A table that says `like` gets the other one's points. */
export function couplings() {
	const all = JSON.parse(readFileSync(join(import.meta.dirname, '../parts/couplings.json'), 'utf8'));
	return all.map((one) => (one.like ? { ...one, points: all.find(({ id }) => id === one.like).points } : one));
}

/**
 * The same coupling on the car's right side, whose joints end in `@right`. `mirror` names the inputs that both sides share, with -1 when
 * the right side sees them mirrored: a rack that slides to the left turns the left wheel in and the right one out.
 */
function onRight({ mirror }, know) {
	const side = (id) => (mirror[id] !== undefined ? id : `${id}@right`);
	return {
		get last() { return know.last; },
		// As long as nobody says anything else, the right side does what the left one does.
		get: (id) => (mirror[id] === undefined ? (know.get(side(id)) ?? know.get(id)) : know.get(id) === undefined ? undefined : know.get(id) * mirror[id]),
		set: (id, value) => know.set(side(id), value)
	};
}

/** The table's output for an input, straight between its points. With `every`, it starts over after that much. */
export function lookUp({ points: { value: points }, every, phase }, input) {
	const by = every ? (((input + (phase?.value ?? 0)) % every.value) + every.value) % every.value : input + (phase?.value ?? 0);
	const k = points.findIndex(([x]) => x >= by);
	if (k === 0) return points[0][1];
	if (k < 0) return points.at(-1)[1];
	const [[a, p], [b, q]] = [points[k - 1], points[k]];
	return p + ((q - p) * (by - a)) / (b - a);
}

/** A grid's output for two inputs, `a` (one row each) and `b` (one column each): straight between its four neighbors, and flat outside. */
export function onGrid({ a: rows, b: columns, out }, x, y) {
	const spot = (marks, value) => {
		const k = Math.min(Math.max(marks.findIndex((mark) => mark >= value), 0) || (value > marks.at(-1) ? marks.length - 1 : 1), marks.length - 1);
		return [k - 1, Math.min(Math.max((value - marks[k - 1]) / (marks[k] - marks[k - 1]), 0), 1)];
	};
	const [[i, s], [j, t]] = [spot(rows, x), spot(columns, y)];
	const row = (k) => out[k][j] + (out[k][j + 1] - out[k][j]) * t;
	return row(i) + (row(i + 1) - row(i)) * s;
}

/** Piston and rod for a crank angle: `{ slide, rod }`, both 0 at rest. The rod turns around the piston's pin. */
export function crankSlider({ crank_radius: { value: r }, rod_length: { value: l }, crank_offset, phase }, input) {
	const e = crank_offset?.value ?? 0;
	const at = (degrees) => {
		const a = (degrees + (phase?.value ?? 0)) / deg;
		const aside = r * Math.sin(a) - e;
		return { up: r * Math.cos(a) + Math.sqrt(l * l - aside * aside), lean: -Math.asin(aside / l) * deg };
	};
	const [now, rest] = [at(input), at(0)];
	return { slide: now.up - rest.up, rod: now.lean - rest.lean };
}

/** The third of three things on one line, `a × x + b × y = (a + b) × z`, once two are known. */
function third(x, y, z, a, b, know) {
	const [p, q, m] = [x, y, z].map(know.get);
	if (p !== undefined && q !== undefined && m === undefined) know.set(z, (a * p + b * q) / (a + b));
	if (p !== undefined && m !== undefined && q === undefined) know.set(y, ((a + b) * m - a * p) / b);
	if (q !== undefined && m !== undefined && p === undefined) know.set(x, ((a + b) * m - b * q) / a);
}

/** One rule per type: it sets what it can from what's known. `speeds` leaves offsets out. */
const RULES = {
	linear({ input, output, ratio, offset }, know, speeds) {
		if (ratio.value === null) return;
		const more = speeds ? 0 : (offset?.value ?? 0);
		if (know.get(input) !== undefined) know.set(output, ratio.value * know.get(input) + more);
		else if (ratio.value && know.get(output) !== undefined) know.set(input, (know.get(output) - more) / ratio.value);
	},
	table(one, know, speeds) {
		if (speeds || !one.points?.value || know.get(one.input) === undefined) return;
		// `plus` waits for its joint, which counts as 0 when nothing sets it.
		if (one.plus && know.get(one.plus) === undefined && !know.last) return;
		know.set(one.output, lookUp(one, know.get(one.input) + (one.plus ? (know.get(one.plus) ?? 0) : 0)));
	},
	grid({ inputs: [a, b], output, points }, know, speeds) {
		// One input that nobody sets counts as 0: steering without a bump.
		if (speeds || !points?.value || (know.get(a) ?? know.get(b)) === undefined || ((know.get(a) === undefined || know.get(b) === undefined) && !know.last)) return;
		know.set(output, onGrid(points.value, know.get(a) ?? 0, know.get(b) ?? 0));
	},
	mean({ inputs, output }, know) {
		// The right side, when nobody mentions it, does what the left one does.
		const values = inputs.map((id) => know.get(id) ?? (know.last ? know.get(id.replace('@right', '')) : undefined));
		if (values.every((value) => value !== undefined)) know.set(output, values.reduce((sum, value) => sum + value, 0) / values.length);
	},
	'crank-slider'(one, know, speeds) {
		if (speeds || one.rod_length.value === null || know.get(one.input) === undefined) return;
		const { slide, rod } = crankSlider(one, know.get(one.input));
		know.set(one.output, slide);
		if (one.rod) know.set(one.rod, rod);
	},
	planetary({ sun, ring, carrier, planet, sun_teeth: { value: s }, ring_teeth: { value: r }, planet_teeth: teeth }, know) {
		third(sun, ring, carrier, s, r, know);
		// Seen from the carrier, which carries it.
		if (planet && teeth && know.get(sun) !== undefined && know.get(carrier) !== undefined) know.set(planet, (-(know.get(sun) - know.get(carrier)) * s) / teeth.value);
	},
	differential({ left, right, carrier, planet, side_teeth: side, planet_teeth: teeth }, know) {
		third(left, right, carrier, 1, 1, know);
		if (planet && side && teeth && know.get(left) !== undefined && know.get(carrier) !== undefined) know.set(planet, ((know.get(left) - know.get(carrier)) * side.value) / teeth.value);
	}
};

/** What to take for granted when nobody says, in this order: straight ahead, then a car that stands, then an engine that's off. */
const GIVEN = [
	// One wheel alone says how fast the car goes, so the other one keeps up.
	(one, know) => one.type === 'differential' && know.get(one.carrier) === undefined && know.get(one.left) !== undefined && know.set(one.right, know.get(one.left)),
	(one, know) => one.type === 'differential' && know.get(one.carrier) === undefined && know.get(one.right) !== undefined && know.set(one.left, know.get(one.right)),
	(one, know) => one.type === 'differential' && know.get(one.carrier) !== undefined && know.get(one.left) === undefined && know.get(one.right) === undefined && know.set(one.left, know.get(one.carrier)),
	(one, know) => one.type === 'planetary' && [one.sun, one.carrier].some((id) => know.get(id) !== undefined) && know.get(one.ring) === undefined && know.set(one.ring, 0),
	(one, know) => one.type === 'planetary' && know.get(one.ring) !== undefined && know.get(one.carrier) === undefined && know.set(one.carrier, 0)
];

/**
 * `{ joint id: deg or mm }` with every joint that follows from it. What's given stays as given. `speeds`: the numbers are per time,
 * such as rpm, so only what's in proportion follows. A joint for one of several nodes (`'nut/nut-3'`) moves nothing else, unless its name
 * says left or right and there's one on each side: `'front-door-turn/front-door-left'` moves the strap and the latch of that door only.
 * An app gives its own lists, `all` and `joints`, since it can't read files.
 */
export function follow(given, { speeds = false, all = couplings(), joints } = {}) {
	const known = new Map(Object.entries(given));
	let changed = true;
	const know = { get: (id) => known.get(id), set: (id, value) => !known.has(id) && (known.set(id, value), (changed = true)), last: false };
	const settle = () => {
		while (changed) {
			changed = false;
			for (const one of all) {
				RULES[one.type](one, know, speeds);
				if (one.mirror) RULES[one.type](one, onRight(one, know), speeds);
			}
		}
	};
	settle();
	for (let guess = true; guess; settle()) guess = GIVEN.some((rule) => all.some((one) => rule(one, know)));
	[know.last, changed] = [true, true];
	settle();
	for (const hand of ['left', 'right']) oneSide(hand, given, known, { speeds, all, joints });
	return Object.fromEntries(known);
}

/** What follows on one side of the car, for joints that have a node on each. */
function oneSide(hand, given, known, options) {
	const ofHand = (node) => node.split('-').includes(hand);
	const mine = Object.entries(given).filter(([id]) => id.includes('/') && ofHand(id.split('/')[1]));
	if (!mine.length) return;
	const joints = options.joints ?? motions();
	const alone = (id) => nodesOf(joints.get(id) ?? {}).filter(ofHand);
	const single = mine.map(([id, value]) => [id.split('/')[0], value]).filter(([id]) => alone(id).length === 1);
	const rest = Object.entries(given).filter(([id]) => !id.includes('/'));
	for (const [id, value] of Object.entries(follow(Object.fromEntries([...rest, ...single]), options))) {
		const nodes = alone(id);
		if (known.get(id) === value || nodes.length !== 1 || nodesOf(joints.get(id)).length !== 2) continue;
		if (!(`${id}/${nodes[0]}` in given)) known.set(`${id}/${nodes[0]}`, value);
	}
}

/** How far each coupling is from being kept by these values: for tests. Tables and pistons in deg or mm, gears in deg. */
export function broken(values, { speeds = false, most = 1e-6, all = couplings() } = {}) {
	return all.flatMap((one) => {
		const ids = ['input', 'output', 'rod', 'sun', 'ring', 'carrier', 'planet', 'left', 'right'].map((key) => one[key]).concat(one.inputs ?? []).filter((id) => id in values);
		return ids.flatMap((id) => {
			const { [id]: value, ...rest } = values;
			const again = new Map(Object.entries(rest));
			RULES[one.type](one, { get: (key) => again.get(key), set: (key, next) => again.has(key) || again.set(key, next), last: true }, speeds);
			return again.has(id) && Math.abs(again.get(id) - value) > most ? [`${one.id}: ${id} is ${value}, and should be ${again.get(id)}`] : [];
		});
	});
}

if (import.meta.filename === process.argv[1]) {
	const [first, second] = process.argv.slice(2);
	if (first === '--poses') {
		const { motions, poseOf, readId } = await import('./motions.mjs');
		const known = motions();
		const list = JSON.parse(readFileSync(0, 'utf8'));
		const all = couplings();
		const placed = (values) => Object.fromEntries(Object.entries(values).filter(([id]) => ((one) => one?.node || one?.nodes?.length)(known.get(readId(id).name)) && !readId(id).right));
		console.log(JSON.stringify(list.map((given) => poseOf(placed(follow(given, { all })), known))));
	} else if (first) {
		const values = follow(JSON.parse(second ?? first), { speeds: first === '--rpm' });
		for (const [id, value] of Object.entries(values).sort()) console.log(`${id.padEnd(36)} ${value.toFixed(2)}`);
	}
}
