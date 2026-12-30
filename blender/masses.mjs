/**
 * The mass of everything, for physics: `parts/generated/masses.json`, written by weigh.mjs with each run, never by hand. Each part's and node's mass, how we
 * know it, how sure it is, its middle, and how hard it is to turn. docs/format.md, "Masses", says how to read it.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { Matrix4 } from './matrix.mjs';
import { motions, nodesOf, parts } from './motions.mjs';
import { compared, DATA } from './weigh-report.mjs';
import { shifted } from './weigh.mjs';

const FILE = join(import.meta.dirname, '../parts/generated/masses.json');
const bare = (name) => name.replace(/@right$/, '').replace(/^look-/, '');
const ORDER = ['published', 'whole', 'closed', 'hollowed', 'sheet'];
/** Three digits that count, so that a small change elsewhere doesn't touch each line. */
const three = (v) => (v ? Number(v.toPrecision(3)) : 0);
const mm = (at) => at.map((v) => Math.round(v) / 1000 || 0);

/** A node's matrix without its size, so that lengths stay lengths. A mirrored one stays mirrored. */
const rigid = (m) => [0, 4, 8].flatMap((k) => { const size = Math.hypot(m[k], m[k + 1], m[k + 2]); return [m[k] / size, m[k + 1] / size, m[k + 2] / size, 0]; }).concat(m.slice(12, 15), 1);
const put = (m, [x, y, z]) => [0, 1, 2].map((i) => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i]);
/** A spread in the car's axes, seen in a node's: RᵀSR. */
function turned([xx, yy, zz, xy, xz, yz], m) {
	const s = [[xx, xy, xz], [xy, yy, yz], [xz, yz, zz]], axis = (k) => m.slice(k * 4, k * 4 + 3);
	const at = (a, b) => axis(a).reduce((sum, u, i) => sum + axis(b).reduce((t, v, j) => t + u * s[i][j] * v, 0), 0);
	return [at(0, 0), at(1, 1), at(2, 2), at(0, 1), at(0, 2), at(1, 2)];
}

/** Several bodies as one rigid one: `[{ kg, at (mm), spread }]` → `{ kg, at, spread }`, all in the car's axes. */
export function together(list) {
	const kg = list.reduce((sum, one) => sum + one.kg, 0);
	const at = [0, 1, 2].map((k) => (kg ? list.reduce((sum, one) => sum + one.kg * one.at[k], 0) / kg : list[0].at[k]));
	return { kg, at, spread: list.reduce((sum, one) => shifted(one.spread, one.kg, one.at.map((v, k) => v - at[k])).map((v, k) => v + sum[k]), [0, 0, 0, 0, 0, 0]) };
}

/** A body as a physics engine takes it, seen from a node: kg, `center` in m from its origin, and `inertia` [xx, yy, zz, xy, xz, yz] around that center in kg·m², in the node's axes. */
export function seen({ kg, at, spread }, place) {
	const m = rigid(place), [xx, yy, zz, xy, xz, yz] = turned(spread, m).map((v) => v / 1e6);
	// A thin sheet or wire may come out a hair below 0.
	return { kg: three(kg), center: mm(put(Matrix4.invert(m), at)), inertia: [yy + zz, xx + zz, xx + yy].map((v) => three(Math.max(v, 0))).concat([xy, xz, yz].map((v) => three(-v))) };
}

/** What `all` (weigh.mjs) and `real` (believed, in the same order) say, by part, node, and joint. */
export function masses(all, real, list = parts(), joints = motions(), data = DATA) {
	const pieces = all.map((one, k) => ({ ...one, ...real[k], spread: one.kg ? one.spread.map((v) => (v * real[k].kg) / one.kg) : one.spread }));
	const owner = new Map([...list.values()].flatMap(({ id, nodes = [] }) => nodes.map((node) => [bare(node), id])));
	const ofPart = new Map(), inside = new Map(), nodes = {}, moving = {};
	for (const one of pieces) {
		const right = one.name.endsWith('@right'), name = bare(one.name);
		const above = one.above.map(bare), id = [name, ...above].map((node) => owner.get(node)).find(Boolean);
		if (id) (ofPart.get(id) ?? ofPart.set(id, []).get(id)).push(one);
		for (const other of new Set(above.map((node) => owner.get(node)))) if (other && other !== id) (inside.get(other) ?? inside.set(other, []).get(other)).push(one);
		if (!right) nodes[name] = { part: id, ...seen(one, one.place), basis: one.basis, error: three(one.error) };
	}
	const mean = (found) => { const kg = found.reduce((sum, one) => sum + one.kg, 0); return kg ? found.reduce((sum, one) => sum + one.kg * one.error, 0) / kg : 0.5; };
	const basisOf = (found) => { const sums = Object.fromEntries(ORDER.map((basis) => [basis, found.filter((one) => one.basis === basis).reduce((sum, one) => sum + one.kg, 0)])); return ORDER.toSorted((a, b) => sums[b] - sums[a])[0]; };
	const out = {};
	for (const part of list.values()) {
		const own = ofPart.get(part.id), found = own ?? inside.get(part.id), count = part.quantity?.value ?? 1, number = part.part_number?.value, shop = data.dealer?.[number];
		const alike = data.like?.[part.id];
		if (found) {
			const { kg, at } = together(found), basis = basisOf(found), sources = [...new Set(found.filter((one) => one.basis === basis && one.source).map((one) => one.source))];
			out[part.id] = { kg: three(kg / count), count, basis, error: three(mean(found)), ...(sources.length && { source: sources.join(' ') }), ...(!own && { sum: true }), at: mm(at) };
		} else if (shop) out[part.id] = { kg: three(shop), count, basis: 'published', error: 0.3, source: 'toyotapartsdeal', missing: true };
		else out[part.id] = { kg: null, count, basis: 'unknown' };
		if (alike) out[part.id] = { ...out[part.id], alike };
	}
	for (const [id, one] of Object.entries(out)) if (one.alike) { const { kg, basis, error, source } = out[one.alike]; out[id] = { kg, count: one.count, basis, error, ...(source && { source }), alike: one.alike }; }
	// What's not drawn takes the middle of its kind.
	const kinds = new Map();
	for (const { id, kind } of list.values()) if (out[id].kg && !out[id].missing) (kinds.get(kind) ?? kinds.set(kind, []).get(kind)).push(out[id].kg);
	for (const { id, kind } of list.values()) if (out[id].kg === null) { const sizes = (kinds.get(kind) ?? [0.01]).toSorted((a, b) => a - b); out[id] = { kg: three(sizes[sizes.length >> 1]), count: out[id].count, basis: 'kind', error: 1, missing: true }; }
	for (const joint of joints.values()) {
		if (['flex', 'fixed'].includes(joint.joint)) continue;
		for (const node of nodesOf(joint)) {
			const found = pieces.filter(({ name, above }) => !name.endsWith('@right') && above.includes(node));
			if (!found.length || moving[node]) continue;
			const own = found.find(({ name }) => bare(name) === node) ?? found[0];
			moving[node] = { ...seen(together(found), own.places[node]), error: three(mean(found)) };
		}
	}
	return { parts: out, nodes, moving };
}

const lines = (map) => Object.keys(map).sort().map((key) => `\t\t${JSON.stringify(key)}: ${JSON.stringify(map[key])}`).join(',\n');

/** Writes it when it changed. `warnings`: what weigh-report.mjs finds implausible, for `parts check`. */
export function writeMasses(found, warnings) {
	mkdirSync(join(FILE, '..'), { recursive: true });
	const text = `{\n\t"about": "Written by \`node blender/weigh.mjs\`, never by hand. How to read it: docs/format.md, Masses.",\n${['parts', 'nodes', 'moving'].map((key) => `\t"${key}": {\n${lines(found[key])}\n\t}`).join(',\n')},\n\t"warnings": [\n${warnings.map((one) => `\t\t${JSON.stringify(one)}`).join(',\n')}\n\t]\n}\n`;
	if (!existsSync(FILE) || readFileSync(FILE, 'utf8') !== text) writeFileSync(FILE, text);
}
