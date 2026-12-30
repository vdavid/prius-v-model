/** What can't be right about a part's mass, without a published one: too thick a wall for its material, a material that doesn't go with its kind, or far off its family. */
import { parts } from './motions.mjs';
import { compared, DATA, hollow } from './weigh-report.mjs';

const bare = (name) => name.replace(/@right$/, '').replace(/^look-/, '');
const LIGHT = ['covers-and-trims', 'soft-trim', 'lamps', 'weatherstrips', 'seals-and-gaskets', 'labels-and-emblems'];
/** Kinds whose weight goes with their size. A cable's box says nothing about it. */
const FLAT = ['covers-and-trims', 'body-panels', 'brackets-and-pressed-sheets', 'soft-trim', 'lamps', 'castings-and-machined', 'sealed-units', 'glass', 'body-structure'];
const short = (v) => (Math.abs(v) >= 10 ? v.toFixed(0) : Math.abs(v) >= 1 ? v.toFixed(1) : v.toFixed(2));

/** Steel, aluminum, plastic, or soft, by density. */
export const sort = (density) => (density > 6 ? 'metal' : density > 2 ? 'light metal' : density > 0.8 ? 'plastic or rubber' : 'foam or cloth');

/** `[{ part, kg, less (how much it's off, at least), text }]`, the heaviest mistake first. One line per part, and left and right are one. */
export function implausible(all, list = parts(), data = DATA) {
	const owner = new Map([...list.values()].flatMap((part) => (part.nodes ?? []).map((node) => [bare(node), part])));
	const rows = new Map();
	for (const one of all) {
		const part = [bare(one.name), ...one.above.map(bare)].map((name) => owner.get(name)).find(Boolean);
		if (!part || one.bolt || one.name.endsWith('@right') || !one.kg) continue;
		// Where its mass is, by material: a black screw doesn't make a seat of steel.
		const by = new Map();
		for (const body of one.bodies) { const name = one.rule?.material ?? [...body.by].sort((a, b) => b[1] - a[1])[0][0], density = one.rule?.density ?? data.materials[name]?.density ?? 1; by.set(sort(density), (by.get(sort(density)) ?? 0) + body.kg); }
		const [kind, most] = [...by].sort((a, b) => b[1] - a[1])[0];
		const low = [0, 1, 2].map((k) => Math.min(...one.bodies.map((b) => b.low[k]))), size = [0, 1, 2].map((k) => Math.max(...one.bodies.map((b) => b.high[k])) - low[k]);
		const area = 2 * (size[0] * size[1] + size[1] * size[2] + size[0] * size[2]);
		const has = rows.get(part.id);
		if (!has || one.kg > has.kg) rows.set(part.id, { part, kg: one.kg, less: one.kg - hollow(one, data), wall: one.wall, material: one.material, made: kind, metal: kind.includes('metal') ? most : 0, dense: one.kg / area, area, stout: size.toSorted((a, b) => b - a)[0] < 6 * size.toSorted((a, b) => b - a)[1], own: !!one.rule });
	}
	const families = new Map();
	for (const row of rows.values()) { const key = `${row.part.kind}, ${row.made}`; (families.get(key) ?? families.set(key, []).get(key)).push(row); }
	const middle = (values) => values.toSorted((a, b) => a - b)[values.length >> 1];
	const out = [], fits = new Set(compared(all, data, list).filter((one) => !one.wrong && !one.most && !one.doubt).flatMap(({ part = [] }) => part));
	for (const [family, members] of families) {
		const usual = middle(members.map(({ dense }) => Math.log(dense))), spread = Math.max(0.35, middle(members.map(({ dense }) => Math.abs(Math.log(dense) - usual))) * 1.48);
		for (const row of members) {
			if (fits.has(row.part.id)) continue;
			const { part, kg, less, wall, material } = row, expected = Math.exp(usual) * row.area, far = (Math.log(row.dense) - usual) / spread;
			const add = (off, text) => out.push({ part: part.id, kg, less: off, text: `${part.id}: ${text}` });
			if (less > 0.15) add(less, `${short(kg)} kg, with walls of ${wall.toFixed(0)} mm ${material}. With usual ones it's ${short(kg - less)}`);
			else if (LIGHT.includes(part.kind) && row.metal > 0.3 && !data.metal?.includes(part.id) && !row.own) add(kg * 0.8, `${short(kg)} kg of ${row.made}, for one of the ${part.kind.replaceAll('-', ' ')}`);
			else if (members.length >= 8 && FLAT.includes(part.kind) && row.stout && Math.abs(far) > 2.5 && Math.abs(kg - expected) > 0.3 && (kg > 3 * expected || expected > 4 * kg)) add(kg - expected, `${short(kg)} kg, where others of its size weigh ${short(expected)} (${family.replaceAll('-', ' ')})`);
		}
	}
	return out.sort((a, b) => Math.abs(b.less) - Math.abs(a.less));
}
