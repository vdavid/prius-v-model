/** Compares what weigh.mjs found with what's published, and writes docs/weights.md. */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parts } from './motions.mjs';

export const DATA = JSON.parse(readFileSync(join(import.meta.dirname, 'weights.json'), 'utf8'));
const dealer = join(import.meta.dirname, 'dealer.json');
DATA.dealer = existsSync(dealer) ? JSON.parse(readFileSync(dealer, 'utf8')).kg : {};

const bare = (name) => name.replace(/@right$/, '').replace(/^look-/, '');
const like = (pattern) => (pattern.endsWith('*') ? (name) => bare(name).startsWith(pattern.slice(0, -1)) : (name) => bare(name) === pattern);
const any = (list) => { const tests = [list ?? []].flat().map(like); return (name) => tests.some((test) => test(name)); };
const kg = (v) => (Math.abs(v) >= 10 ? v.toFixed(0) : Math.abs(v) >= 1 ? v.toFixed(1) : v.toFixed(2));

/** Below this, a shop weighs its box more than the part (a valve's seat of 5 g comes as 180 g). Then it only says what the part weighs at most. */
const BOX = 1;
/** A shop is plainly wrong now and then (a fan's motor of 6.6 kg), and so are we. When both are further apart than this, neither proves the other, and ours stays. */
export const DOUBT = 2.5;

/** What a shop says for our parts' numbers (dealer.json), for those that no maker weighs. Parts with one number are one thing. Numbers from 04 on are kits. */
export function shop(data = DATA, list = parts()) {
	const taken = new Set([...data.published.flatMap(({ part = [], pieces = [] }) => [...part, ...pieces.map((one) => one.replace(/-?\*$/, ''))]), ...(data.notFrom ?? [])]);
	const by = new Map();
	for (const { id, part_number: number, nodes } of list.values()) if (nodes?.length && data.dealer?.[number?.value] && !number.value.startsWith('04')) by.set(number.value, [...(by.get(number.value) ?? []), id]);
	return [...by].filter(([, ids]) => !ids.some((id) => taken.has(id))).map(([number, ids]) => ({ part: ids, kg: data.dealer[number], source: 'toyotapartsdeal', shop: number, most: data.dealer[number] < BOX }));
}

/** Each published weight beside the model's: `[{ name, is, low, high, off, each, … }]`, per piece on the car. */
export function compared(all, data = DATA, list = parts()) {
	return [...data.published, ...shop(data, list)].map((one) => {
		const ids = one.part ?? [];
		const mine = ids.length ? any(ids.flatMap((id) => [id, ...(list.get(id)?.nodes ?? []).map(bare)])) : any(one.pieces);
		const but = any(one.but);
		const found = all.filter(({ name, assembly, bolt }) => (one.assembly ? [one.assembly].flat().includes(assembly) && !but(name) : mine(name) && !bolt));
		const quantity = list.get(ids[0])?.quantity;
		const count = one.count ?? (one.assembly ? 1 : ((typeof quantity === 'object' ? quantity?.value : quantity) ?? 1));
		const guess = found.reduce((sum, piece) => sum + Math.max(0, hollow(piece, data)), 0) / count;
		const is = found.reduce((sum, { kg: v }) => sum + v, 0) / count;
		const [low, high] = [one.kg].flat().length > 1 ? one.kg : [one.kg, one.kg].flat();
		const off = is > high ? is - high : is < low ? is - low : 0;
		return { ...one, name: one.name ?? (ids.length ? ids.join(' + ') : [one.assembly].flat().join(' + ')), is, guess, low, high, off, count, found, doubt: !!one.shop && !one.most && ![guess, is].some((v) => v * DOUBT > low && v < high * DOUBT), wrong: one.most ? off > Math.max(0.1, 0.2 * high) : Math.abs(off) > Math.max(0.05, (one.shop ? 0.25 : 0.2) * (off > 0 ? high : low)) };
	});
}

/** What of a rule is about one of the part's materials: `by` has what's special for each, such as fins that are painted like steel and are aluminum foil. */
export const ruleFor = ({ by, ...rule } = {}, name) => ({ ...rule, ...by?.[name] });

/** What a piece would weigh if its closed bodies that are too thick had the usual wall of their material. */
export function hollow({ kg: is, bodies, rule }, data = DATA) {
	let less = 0;
	for (const one of bodies ?? []) {
		if (!one.closed || one.volume <= 0) continue;
		const name = [...one.by].sort((a, b) => b[1] - a[1])[0][0], mine = ruleFor(rule, name), own = data.materials[mine.material ?? name];
		const most = mine.most ?? own.most, wall = (2 * one.volume) / one.area;
		if (most && wall > most) less += one.kg - (one.area * (mine.wall ?? own.wall) * (mine.density ?? own.density)) / 1e6;
	}
	return is - Math.max(0, less);
}

/** How far off a shape's volume may be, by its grade in the parts list, and what we add for a wall that we chose or made thinner. */
const GRADES = { exact: 0.03, sized: 0.08, shaped: 0.15, rough: 0.3, show: 0.4 }, SHEET = 0.3, HOLLOW = 0.4;

/**
 * The best guess for each piece: `[{ name, assembly, kg, at, basis, error (a share of it), source }]`. Its published weight if there is one, else as drawn, with solid
 * bodies made hollow. `basis`: published (its own number's, or its share of a unit that's known as a whole: `whole`), closed, hollowed, or sheet, by what most of it is.
 * Fluids are in it. What isn't modeled isn't.
 */
export function believed(all, data = DATA, list = parts()) {
	const grades = new Map([...list.values()].flatMap(({ nodes = [], accuracy }) => nodes.map((node) => [bare(node), accuracy])));
	const out = new Map(all.map((one) => {
		const now = Math.max(0, hollow(one, data)), grade = GRADES[grades.get(bare(one.name))] ?? (one.bolt ? 0.08 : 0.3);
		const thinned = one.kg - now > 0.1 * one.kg, sheet = one.kg ? one.sheet / one.kg : 0;
		return [one, { name: one.name, assembly: one.assembly, kg: now, at: one.at, basis: thinned ? 'hollowed' : sheet > 0.5 ? 'sheet' : 'closed', error: Math.hypot(grade, 0.05, thinned ? HOLLOW : SHEET * sheet) }];
	}));
	// Whole units first, then shops, so that a part's own number wins inside them, and a maker's wins over a shop's.
	const rank = (one) => (one.assembly ? 0 : one.shop ? 1 : 2);
	for (const one of compared(all, data, list).toSorted((a, b) => rank(a) - rank(b))) {
		if (one.most || one.doubt) continue;
		const sum = one.found.reduce((s, piece) => s + out.get(piece).kg, 0), goal = ((one.low + one.high) / 2) * one.count;
		if (sum) for (const piece of one.found) {
			const has = out.get(piece);
			has.kg *= goal / sum;
			Object.assign(has, { basis: one.assembly ? 'whole' : 'published', source: one.source, error: Math.hypot((one.high - one.low) / (one.high + one.low), one.shop ? 0.1 + 0.25 / one.high : 0.05, one.found.length > 1 ? has.error / 2 : 0) });
		}
	}
	const all_ = [...out.values()];
	for (const { what, kg: weight, at } of data.car.fluids) { const holder = all.find(({ name }) => name === at); if (holder) all_.push({ name: what, assembly: 'fluids', kg: weight, at: holder.at, basis: 'published', error: 0.05 }); }
	return all_;
}

export const balance = (list) => { const sum = list.reduce((s, one) => s + one.kg, 0); return { kg: sum, at: [0, 1, 2].map((k) => list.reduce((s, one) => s + one.kg * one.at[k], 0) / sum) }; };

/** What each system weighs here, by how we know it, and what it should weigh: `[{ name, published, computed, has, low, high, missing, why }]`. */
export function budget(real, data = DATA, list = parts()) {
	const { systems, like: scale } = data.budget, home = new Map();
	for (const one of systems) for (const id of one.parts ?? []) for (const node of [id, ...(list.get(id)?.nodes ?? [])]) home.set(bare(node), one);
	const rows = new Map(systems.map((one) => [one, { name: one.name, published: 0, computed: 0, why: one.why, low: one.expect?.[0] ?? one.venza * scale * 0.88, high: one.expect?.[1] ?? one.venza * scale * 1.12 }]));
	for (const one of real) {
		const row = rows.get(home.get(bare(one.name)) ?? systems.find(({ assemblies }) => assemblies.includes(one.assembly)));
		if (!row) throw new Error(`weights.json, budget: no system has the assembly ${one.assembly}`);
		row[['published', 'whole'].includes(one.basis) ? 'published' : 'computed'] += one.kg;
	}
	return [...rows.values()].map((row) => { const has = row.published + row.computed; return { ...row, has, missing: has < row.low || has > row.high ? (row.low + row.high) / 2 - has : 0 }; });
}

/** Why a part is likely off, by how it's drawn. A hint for whoever repairs it, no more. */
function cause({ off, found, guess, is }) {
	const sheet = found.reduce((sum, one) => sum + one.sheet, 0) / (found.reduce((sum, one) => sum + one.kg, 0) || 1);
	if (off > 0) return guess < 0.85 * is ? 'drawn solid' : sheet > 0.5 ? 'its wall, or its size' : 'its size, its material, or a room inside that we fill';
	return sheet > 0.5 ? "its wall, or sheets behind it that aren't drawn" : "something inside isn't drawn, or its size";
}

/** Everything that's wrong by how many kg, the worst first: `[{ name, off, text }]`. What a published weight says wins over what a wall says. */
export function repairs(all, list, plan) {
	const out = [], seen = new Set();
	for (const one of list.filter(({ wrong, doubt }) => wrong && !doubt)) {
		for (const id of one.part ?? []) seen.add(id);
		for (const { name } of one.found) if (!one.assembly) seen.add(bare(name));
		if (!one.assembly) out.push({ name: one.name, off: one.off * one.count, text: `${kg(one.is)} kg${one.count > 1 ? ` (each of ${one.count})` : ''}, should be ${kg(one.low === one.high ? one.low : (one.low + one.high) / 2)}. Likely ${cause(one)}` });
	}
	// What fits a published weight is right, however thick.
	for (const one of list.filter(({ wrong, doubt, most, assembly }) => !wrong && !doubt && !most && !assembly)) for (const { name } of one.found) seen.add(bare(name));
	const solid = new Map();
	for (const one of all) { const less = one.kg - hollow(one), name = bare(one.name).replace(/-(left|right)$/, ''); if (less > 0.3 && !one.bolt && !seen.has(bare(one.name))) { const has = solid.get(name) ?? { less: 0, is: 0, count: 0, assembly: one.assembly }; has.less += less; has.is += one.kg; has.count++; solid.set(name, has); } }
	for (const [name, { less, is, count, assembly }] of solid) out.push({ name, off: less, text: `${kg(is / count)} kg${count > 1 ? ` (each of ${count})` : ''}, about ${kg((is - less) / count)} with a usual wall. Drawn solid (${assembly}). No published weight` });
	for (const one of plan) if (Math.abs(one.missing) > 5) out.push({ name: one.name, off: -one.missing, text: `the whole system has ${kg(one.has)} kg, and should have ${kg(one.low)} to ${kg(one.high)}`, system: true });
	return out.sort((a, b) => Math.abs(b.off) - Math.abs(a.off));
}

export function report(all) {
	const lines = [], say = (...text) => lines.push(...text);
	const list = compared(all), real = believed(all), { car } = DATA;
	const drawn = balance(all), guess = balance(real), [low, high] = car.curb;
	say('# What it weighs', '', 'Made by `node blender/weigh.mjs`, never by hand. Volume times density for what is closed, area times a usual wall for open sheets. How sure that is: [modeling.md](modeling.md), "Does it weigh what it should?". Densities, walls, and published weights with their sources: `blender/weights.json`.', '');
	say('## The car', '', `- As drawn: **${kg(drawn.kg)} kg**. The real one: ${low.toLocaleString('en')} to ${high.toLocaleString('en')} kg.`, `- Best guess of what's modeled: **${kg(guess.kg)} kg, ${Math.round((guess.kg / ((low + high) / 2)) * 100)}% of the car**. For that, parts have their published weight if there is one, what's drawn solid gets the usual wall of its material, and fluids are in. The rest isn't modeled, or its walls are thicker in the real car.`, `- ${kg(all.reduce((s, one) => s + one.sheet, 0))} kg of what's drawn are open sheets, whose wall we chose: ± 30%.`, '');
	const plan = budget(real);
	say('## The budget', '', `By system: published, computed, and what it should weigh. ${DATA.budget.why}.`, '', ...plan.toSorted((a, b) => Math.abs(b.missing) - Math.abs(a.missing)).map((one) => `- ${one.name}: **${kg(one.has)} kg**, of which ${kg(one.published)} published and ${kg(one.computed)} computed. Should be ${kg(one.low)} to ${kg(one.high)}${one.missing ? `. **${one.missing > 0 ? 'Missing' : 'Too much'}: about ${kg(Math.abs(one.missing))} kg**` : ', fits'}${one.why ? `. ${one.why}` : ''}`), '', `Together ${kg(guess.kg)} kg, where the systems should have ${kg(plan.reduce((s, one) => s + one.low, 0))} to ${kg(plan.reduce((s, one) => s + one.high, 0))}, and the car ${low.toLocaleString('en')} to ${high.toLocaleString('en')}.`, '');
	const order = repairs(all, list, plan);
	say(`## What to repair first`, '', 'By how much of the car it is. Never by tuning a wall or a density: find the room, the wall, the material, or the size that is wrong. Details on each are further below.', '', ...order.slice(0, 60).map(({ name, off, text, system }) => `1. ${system ? `**${name}**` : `\`${name}\``}: **${off > 0 ? '+' : ''}${kg(off)} kg**. ${system ? text[0].toUpperCase() + text.slice(1) : text}`), '');
	const by = new Map();
	for (const one of all) { const sum = by.get(one.assembly) ?? [0, 0]; sum[0] += one.kg; by.set(one.assembly, sum); }
	for (const one of real) { const sum = by.get(one.assembly) ?? [0, 0]; sum[1] += one.kg; by.set(one.assembly, sum); }
	say('By assembly, as drawn and as our best guess, in kg:', '', ...[...by].sort((a, b) => Math.abs(b[1][0] - b[1][1]) - Math.abs(a[1][0] - a[1][1])).map(([name, [is, should]]) => `- \`${name}\`: ${kg(is)}, ${kg(should)}`), '');
	const row = (one) => `- \`${one.name}\`: ${kg(one.is)} kg, published ${kg(one.low) === kg(one.high) ? kg(one.low) : `${kg(one.low)} to ${kg(one.high)}`} (${one.source}${one.shop ? `, ${one.shop}` : ''})${one.count > 1 ? `. Each of ${one.count}` : ''}${one.why ? `. ${one.why}` : ''}`;
	const wrong = list.filter((one) => one.wrong && !one.doubt).sort((a, b) => Math.abs(b.off * b.count) - Math.abs(a.off * a.count));
	say(`## Off from a published weight: ${wrong.length}`, '', 'By how much of the car it is. Shops may weigh the box too.', '');
	for (const [title, test] of [['Too heavy: solid, or walls too thick', (one) => one.off > 0], ["Too light: something inside isn't drawn, or walls are too thin", (one) => one.off < 0]]) say(`**${title}**`, '', ...wrong.filter(test).map((one) => `${row(one)}. **${one.off > 0 ? '+' : ''}${kg(one.off * one.count)} kg**`), '');
	const fits = list.filter((one) => !one.wrong && !one.most && !one.doubt), light = list.filter((one) => one.most && !one.wrong), odd = list.filter((one) => one.doubt).sort((a, b) => Math.abs(b.off * b.count) - Math.abs(a.off * a.count));
	say(`## A shop and we are far apart: ${odd.length}`, '', `More than ${DOUBT} times. A shop is plainly wrong now and then, so these prove nothing yet. Compare with a photo or another shop, then put the right one into \`published\` or fix the part.`, '', ...odd.map(row), '');
	say(`## Within 20% of a published weight: ${fits.length} of ${list.length - light.length}`, '', `25% for a shop's, since it has the box in it. ${light.length} more are lighter than a shop's weight under ${BOX} kg, which is mostly box and says no more.`, '', ...fits.map(row), '');
	const known = new Set(wrong.flatMap(({ found }) => found));
	const thick = all.map((one) => ({ ...one, less: one.kg - hollow(one) })).filter((one) => one.less > 0.15 && !one.bolt).sort((a, b) => b.less - a.less);
	say(`## Drawn solid: ${thick.length} parts`, '', "Closed bodies with a wall that nobody makes of that material. In brackets: what it would weigh with the usual wall. Some are blocks on purpose, since nobody opens them (motors, computers). Those need a comment and no change.", '', ...thick.slice(0, 60).map((one) => `- \`${one.name}\` (${one.assembly}): ${kg(one.kg)} kg (${kg(one.kg - one.less)}), ${one.wall.toFixed(0)} mm thick on average, ${one.material}${known.has(all.find(({ name }) => name === one.name)) ? '. Also above' : ''}`), '');
	const minus = all.filter((one) => one.kg < -0.0005);
	if (minus.length) say('## Drawn inside out', '', `Their volume is below 0: ${minus.map(({ name }) => `\`${name}\``).join(', ')}`, '');
	writeFileSync(join(import.meta.dirname, '../docs/weights.md'), `${lines.join('\n').trimEnd()}\n`);
	console.log(lines.slice(4, 9).join('\n'));
	console.log(`Published: ${fits.length} fit, ${wrong.length} are off, ${odd.length} are too far apart to tell, ${light.length} say only what a part weighs at most. ${thick.length} parts are drawn solid: docs/weights.md`);
	return real;
}
