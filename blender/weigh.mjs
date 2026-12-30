/**
 * What the model weighs, part by part and as a whole, against what's published. Finds solid parts that should be hollow, walls that are too
 * thick or thin, and wrong materials.
 *
 *   node blender/weigh.mjs                  # the whole car, ten seconds, and docs/weights.md with all that's off
 *   node blender/weigh.mjs --part front-hub # one part and its bodies. `*` at the end takes all that start so, and commas separate several
 *   node blender/weigh.mjs --last --part front-hub   # the same from the last run, at once
 *
 * A closed body counts with its volume. An open sheet has none, so it counts with its area times the wall that weights.json gives its
 * material. How sure that is: docs/modeling.md, "Does it weigh what it should?".
 */
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { solids } from './cross.mjs';
import { masses, writeMasses } from './masses.mjs';
import { implausible } from './sane.mjs';
import { DATA, report, ruleFor } from './weigh-report.mjs';

const root = join(import.meta.dirname, '..');
const PAIRS = [[0, 0], [1, 1], [2, 2], [0, 1], [0, 2], [1, 2]];
const like = (pattern) => (pattern.endsWith('*') ? (name) => name.startsWith(pattern.slice(0, -1)) : (name) => name === pattern);

/**
 * The bodies of one piece: `[{ closed, volume (mm³), area (mm²), at (its middle), low, high, by: Map(material → area) }]`. What's connected is one body.
 * A body with one small opening counts as closed, such as a bolt without its end. One with two is a tube or a sheet.
 */
export function bodies({ points, faces, materials = [{ name: '', from: 0 }] }) {
	const ids = new Map(), id = new Int32Array(points.length / 3);
	for (let k = 0; k < id.length; k++) {
		const key = `${Math.round(points[k * 3] * 50)},${Math.round(points[k * 3 + 1] * 50)},${Math.round(points[k * 3 + 2] * 50)}`;
		if (!ids.has(key)) ids.set(key, k);
		id[k] = ids.get(key);
	}
	const up = Int32Array.from(id, (_, k) => k);
	const find = (k) => { while (up[k] !== k) k = up[k] = up[up[k]]; return k; };
	for (let k = 0; k < faces.length; k += 3) { const a = find(id[faces[k]]); up[find(id[faces[k + 1]])] = a; up[find(id[faces[k + 2]])] = a; }
	const found = new Map(), n = points.length / 3;
	let which = 0;
	for (let k = 0; k < faces.length; k += 3) {
		while (which + 1 < materials.length && materials[which + 1].from <= k) which++;
		const [a, b, c] = [id[faces[k]], id[faces[k + 1]], id[faces[k + 2]]];
		if (a === b || b === c || a === c) continue;
		const home = find(a);
		let one = found.get(home);
		if (!one) found.set(home, (one = { o: [0, 1, 2].map((j) => points[home * 3 + j]), volume: 0, area: 0, moment: [0, 0, 0], flat: [0, 0, 0], thick: [0, 0, 0, 0, 0, 0], thin: [0, 0, 0, 0, 0, 0], low: [1e9, 1e9, 1e9], high: [-1e9, -1e9, -1e9], by: new Map(), edges: new Map(), list: [] }));
		one.list.push(k);
		add(one, a, b, c, materials[which].name);
		for (const [s, t] of [[a, b], [b, c], [c, a]]) { const key = Math.min(s, t) * n + Math.max(s, t); const sum = (one.edges.get(key) ?? 0) + (s < t ? 1 : -1); sum ? one.edges.set(key, sum) : one.edges.delete(key); }
	}
	function add(one, a, b, c, material) {
		const [p, q, r] = [a, b, c].map((i) => [0, 1, 2].map((j) => points[i * 3 + j] - one.o[j]));
		const six = p[0] * (q[1] * r[2] - q[2] * r[1]) - p[1] * (q[0] * r[2] - q[2] * r[0]) + p[2] * (q[0] * r[1] - q[1] * r[0]);
		const u = q.map((v, j) => v - p[j]), w = r.map((v, j) => v - p[j]);
		const area = Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2;
		one.volume += six / 6;
		const sum = [p[0] + q[0] + r[0], p[1] + q[1] + r[1], p[2] + q[2] + r[2]];
		for (let k = 0; k < 6; k++) {
			const [i, j] = PAIRS[k], v = p[i] * p[j] + q[i] * q[j] + r[i] * r[j] + sum[i] * sum[j];
			one.thick[k] += (six / 120) * v;
			if (material !== null) one.thin[k] += (area / 12) * v;
		}
		for (let j = 0; j < 3; j++) {
			one.moment[j] += (six / 24) * (p[j] + q[j] + r[j]);
			if (material === null) continue;
			one.flat[j] += (area / 3) * (p[j] + q[j] + r[j]);
			for (const v of [p, q, r]) { const at = v[j] + one.o[j]; if (at < one.low[j]) one.low[j] = at; if (at > one.high[j]) one.high[j] = at; }
		}
		if (material !== null) (one.area += area), one.by.set(material, (one.by.get(material) ?? 0) + area);
		return area;
	}
	const all = [...found.values()].map((one) => {
		// Every open rim, as a loop, closed with a fan.
		const next = new Map();
		for (const [key, sum] of one.edges) { const a = Math.floor(key / n), b = key % n; const [s, t] = sum > 0 ? [b, a] : [a, b]; for (let k = 0; k < Math.abs(sum); k++) (next.get(s) ?? next.set(s, []).get(s)).push(t); }
		let loops = 0, lids = 0;
		while (next.size) {
			const first = next.keys().next().value, loop = [];
			for (let at = first; next.has(at); ) { loop.push(at); const ways = next.get(at), to = ways.pop(); if (!ways.length) next.delete(at); at = to; }
			loops++;
			for (let k = 2; k < loop.length; k++) lids += add(one, loop[0], loop[k - 1], loop[k], null);
		}
		// A few triangles that are missing make many tiny loops, and no opening.
		const closed = !loops || lids < 0.004 * one.area || (loops === 1 && lids < 0.15 * one.area);
		const at = closed && Math.abs(one.volume) > 1e-6 ? one.moment.map((v, j) => one.o[j] + v / one.volume) : one.flat.map((v, j) => one.o[j] + v / one.area);
		const solid = closed && Math.abs(one.volume) > 1e-6;
		const spread = shifted(solid ? one.thick : one.thin, solid ? -one.volume : -one.area, at.map((v, j) => v - one.o[j]));
		return { closed, volume: one.volume, area: one.area, at, spread, low: one.low, high: one.high, by: one.by, loops, list: one.list };
	});
	// An inner wall belongs to what it lies in (2 mm of play, since a sharp corner of a room may stick out further than the round one around it), so that a shell counts as one body with two skins.
	for (const one of all.filter(({ closed, volume }) => closed && volume < 0)) {
		const home = all.filter((other) => other.closed && other.volume > -one.volume && [0, 1, 2].every((j) => other.low[j] - 2 <= one.low[j] && other.high[j] + 2 >= one.high[j])).toSorted((a, b) => a.volume - b.volume)[0];
		if (!home) continue;
		const volume = home.volume + one.volume;
		if (volume > 1e-6) {
			const at = home.at.map((v, j) => (v * home.volume + one.at[j] * one.volume) / volume);
			home.spread = plus(shifted(home.spread, home.volume, less(home.at, at)), shifted(one.spread, one.volume, less(one.at, at)));
			home.at = at;
		}
		home.volume = volume;
		home.area += one.area;
		for (const [name, area] of one.by) home.by.set(name, (home.by.get(name) ?? 0) + area);
		one.gone = true;
	}
	// Drawn inside out.
	for (const one of all) if (one.closed && one.volume < 0 && !one.gone) (one.turned = true), (one.volume *= -1), (one.spread = one.spread.map((v) => -v));
	return all.filter(({ gone }) => !gone);
}

/**
 * Whether an open body has a second skin right behind the first, as a sheet with drawn thickness and an open edge does: `{ share (of its area), wall (mm) }`.
 * The back may be a body of its own among `others`, such as a pane's inner face, but only within `apart` mm: a hood's inner panel is no back of its skin.
 * Looks backward from up to `most` of its faces, spread over its area, for one that faces the other way within `deep` mm.
 */
export function backed({ points, faces }, body, { most = 90, deep = 6, others = [], apart = 0 } = {}) {
	const own = body.list.length, tri = others.length ? body.list.concat(...others.map(({ list }) => list)) : body.list, n = tri.length, p = (k, j) => points[faces[k] * 3 + j];
	const at = new Float64Array(n * 9), sums = new Float64Array(n);
	let sum = 0;
	const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
	for (let t = 0; t < n; t++) {
		for (let i = 0; i < 9; i++) at[t * 9 + i] = p(tri[t] + ((i / 3) | 0), i % 3);
		const o = t * 9;
		if (t < own) sums[t] = sum += Math.hypot(...cross([3, 4, 5].map((j) => at[o + j] - at[o + j - 3]), [6, 7, 8].map((j) => at[o + j] - at[o + j - 6]))) / 2;
	}
	const found = [], every = Math.max(1, sum / most);
	let looked = 0;
	for (let k = 0, t = 0; (k + 0.5) * every < sum; k++) {
		while (sums[t] < (k + 0.5) * every) t++;
		const o = t * 9, w = cross([0, 1, 2].map((j) => at[o + 3 + j] - at[o + j]), [0, 1, 2].map((j) => at[o + 6 + j] - at[o + j])), size = Math.hypot(...w);
		// Not from the very middle, where rows of points would meet.
		const from = [0, 1, 2].map((j) => at[o + j] * 0.36 + at[o + 3 + j] * 0.31 + at[o + 6 + j] * 0.33), way = w.map((v) => -v / size);
		looked++;
		let near = Infinity;
		for (let q = 0; q < n; q++) {
			const b = q * 9;
			if (q === t || Math.min(at[b], at[b + 3], at[b + 6]) > from[0] + deep || Math.max(at[b], at[b + 3], at[b + 6]) < from[0] - deep || Math.min(at[b + 1], at[b + 4], at[b + 7]) > from[1] + deep || Math.max(at[b + 1], at[b + 4], at[b + 7]) < from[1] - deep || Math.min(at[b + 2], at[b + 5], at[b + 8]) > from[2] + deep || Math.max(at[b + 2], at[b + 5], at[b + 8]) < from[2] - deep) continue;
			const e = [at[b + 3] - at[b], at[b + 4] - at[b + 1], at[b + 5] - at[b + 2]], f = [at[b + 6] - at[b], at[b + 7] - at[b + 1], at[b + 8] - at[b + 2]];
			const h = cross(way, f), a = e[0] * h[0] + e[1] * h[1] + e[2] * h[2];
			// Only what faces the other way: seen from inside the sheet, its back. A sheet of two bodies may be inside out, and has its back in front.
			if (a > -1e-9 && (q < own || a < 1e-9)) continue;
			const s = [from[0] - at[b], from[1] - at[b + 1], from[2] - at[b + 2]], u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / a;
			if (u < 0 || u > 1) continue;
			const g = cross(s, e), v = (way[0] * g[0] + way[1] * g[1] + way[2] * g[2]) / a;
			if (v < 0 || u + v > 1) continue;
			const far = (f[0] * g[0] + f[1] * g[1] + f[2] * g[2]) / a;
			if ((a < 0 ? far : -far) > 0.05 && Math.abs(far) < near && (q < own || Math.abs(far) < apart)) near = Math.abs(far);
		}
		if (near < deep) found.push(near);
	}
	found.sort((a, b) => a - b);
	return { share: looked ? found.length / looked : 0, wall: found.length ? found[found.length >> 1] : 0 };
}

/** A spread (∫ x·xᵀ around the middle, as [xx, yy, zz, xy, xz, yz]) of `by` kg or mm³, seen from a point `d` away from that middle. */
export const shifted = (spread, by, d) => spread.map((v, k) => v + by * d[[0, 1, 2, 0, 0, 1][k]] * d[[0, 1, 2, 1, 2, 2][k]]);
const plus = (a, b, by = 1) => a.map((v, k) => v + by * b[k]);
const less = (a, b) => a.map((v, k) => v - b[k]);

/** What a piece weighs: `{ kg, at, spread (kg·mm² around `at`), sheet (kg of it that comes from open sheets), wall (mean, mm), bodies }`. `rule`: an entry of `parts` in weights.json. */
export function weigh(piece, rule = {}, data = DATA) {
	const all = bodies(piece);
	let kg = 0, sheet = 0, volume = 0, area = 0;
	const at = [0, 0, 0];
	for (const one of all) {
		const mine = ruleFor(rule, [...one.by].sort((a, b) => b[1] - a[1])[0][0]);
		// Printed or painted on what lies below it.
		if (rule.coats) for (const name of rule.coats) if ([...one.by].every(([other]) => other === name) && !one.closed) one.coat = true;
		const share = [...one.by].map(([name, part]) => [data.materials[rule.material ?? (name.startsWith('label:') ? 'label-white' : name)] ?? (() => { throw new Error(`weights.json has no material ${name}`); })(), part / one.area, ruleFor(rule, name)]);
		// A label or a coat of another color on a closed body is no part of its inside.
		const main = share.toSorted((a, b) => b[1] - a[1])[0][0];
		const usual = mine.wall ?? main.wall, sheets = all.filter((other) => other !== one && !other.closed && other.area > 5000);
		const twice = !one.closed && one.area > 5000 && mine.wall === undefined ? backed(piece, one, { others: sheets, apart: Math.min(6, Math.max(1.6, 1.6 * usual)) }) : { share: 0, wall: 0 };
		one.back = twice.share;
		one.kg = one.coat ? 0 : one.closed ? (one.volume * (mine.density ?? main.density)) / 1e6 : share.reduce((sum, [m, part, own]) => sum + (one.area * part * ((1 - twice.share) * (own.wall ?? m.wall) + (twice.share / 2) * twice.wall) * (own.density ?? m.density)) / 1e6, 0);
		if (twice.share > 0.5) one.wall = twice.wall;
		kg += one.kg;
		if (!one.closed) sheet += one.kg;
		else (volume += one.volume), (area += one.area);
		one.at.forEach((v, j) => (at[j] += v * one.kg));
	}
	const middle = kg ? at.map((v) => v / kg) : at;
	const spread = all.reduce((sum, one) => (one.kg ? plus(sum, shifted(one.spread.map((v) => (v * one.kg) / (one.closed ? one.volume : one.area)), one.kg, less(one.at, middle))) : sum), [0, 0, 0, 0, 0, 0]);
	const biggest = all.toSorted((a, b) => b.kg - a.kg)[0];
	return { kg, at: middle, spread, sheet, wall: area ? (2 * volume) / area : null, material: biggest ? [...biggest.by].sort((a, b) => b[1] - a[1])[0][0] : '', bodies: all };
}

/**
 * Whether a hybrid's skin runs over things of different weight, such as a steel frame and its rubber block. Then nobody can say what's inside, and what the build drew
 * for it says more.
 */
function fused(piece, data = DATA) {
	const [skin] = bodies(piece).toSorted((a, b) => b.volume - a.volume);
	const share = (heavy) => [...skin.by].reduce((sum, [name, area]) => sum + (data.materials[name] && data.materials[name].density > 2 === heavy ? area : 0), 0) / skin.area;
	return share(true) > 0.1 && share(false) > 0.1;
}

/** The whole car: `[{ name, assembly, bolt, kg, at, … }]`. */
export async function car(joints) {
	const names = readdirSync(join(root, 'assemblies'), { withFileTypes: true }).filter((one) => one.isDirectory() && !['details', 'hardware'].includes(one.name) && readdirSync(join(root, 'assemblies', one.name)).some((file) => file.endsWith('.glb'))).map((one) => one.name);
	const pieces = await solids(names, joints, { drawn: true }), drawn = new Map(pieces.filter((one) => one.drawn).map((one) => [one.name, one]));
	return pieces.filter((one) => !one.drawn).map((piece) => {
		const name = piece.name.replace(/^look-/, '');
		const rule = DATA.parts?.find(({ match }) => [match].flat().some((one) => like(one)(name.replace(/@right$/, ''))));
		return { name, assembly: piece.assembly, bolt: piece.bolt, place: piece.place, places: piece.places, above: piece.above, rule, ...(drawn.has(piece.name) && fused(piece) ? weigh(drawn.get(piece.name), rule) : weigh(piece, rule)) };
	});
}

/** One part, body by body, as lines. */
const shown = (one) => [`${one.name}  ${one.kg.toFixed(3)} kg, wall ${one.wall?.toFixed(1)} mm, sheet ${one.sheet.toFixed(2)} kg`, ...one.bodies.toSorted((a, c) => c.kg - a.kg).slice(0, 8).map((b) => `   ${b.closed ? 'closed' : `open(${b.loops})${b.wall ? `, two skins ${b.wall.toFixed(1)} mm apart` : ''}`} ${b.kg.toFixed(3)} kg  ${(b.volume / 1000).toFixed(1)} cm³  ${(b.area / 100).toFixed(0)} cm²  ${b.high.map((v, j) => Math.round(v - b.low[j])).join('×')} mm  ${[...b.by.keys()].join(' ')}`)].join('\n');

if (import.meta.filename === process.argv[1]) {
	const { values } = parseArgs({ options: { part: { type: 'string' }, last: { type: 'boolean' } } });
	const out = join(import.meta.dirname, '.out'), file = join(out, 'bodies.json');
	const print = (texts) => { const tests = values.part.split(',').map(like); for (const [name, text] of texts) if (tests.some((test) => test(name))) console.log(text); };
	mkdirSync(out, { recursive: true });
	if (values.part && values.last) print(Object.entries(JSON.parse(readFileSync(file, 'utf8'))));
	else {
		const all = await car();
		writeFileSync(file, JSON.stringify(Object.fromEntries(all.map((one) => [one.name, shown(one)]))));
		if (values.part) print(all.map((one) => [one.name, shown(one)]));
		else {
			const real = report(all);
			writeMasses(masses(all, real), implausible(all).map(({ text }) => text));
			writeFileSync(join(out, 'weights.json'), JSON.stringify(all.map(({ bodies: _, rule: __, place: ___, places: ______, above: ____, spread: _____, ...one }) => one)));
		}
	}
}
