/** Compares what weigh.mjs found with what's published, and writes docs/weights.md. */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parts } from './motions.mjs';

export const DATA = JSON.parse(readFileSync(join(import.meta.dirname, 'weights.json'), 'utf8'));

const bare = (name) => name.replace(/@right$/, '').replace(/^look-/, '');
const like = (pattern) => (pattern.endsWith('*') ? (name) => bare(name).startsWith(pattern.slice(0, -1)) : (name) => bare(name) === pattern);
const any = (list) => { const tests = [list ?? []].flat().map(like); return (name) => tests.some((test) => test(name)); };
const kg = (v) => (Math.abs(v) >= 10 ? v.toFixed(0) : Math.abs(v) >= 1 ? v.toFixed(1) : v.toFixed(2));

/** Each published weight beside the model's: `[{ name, is, low, high, off, each, … }]`, per piece on the car. */
export function compared(all, data = DATA, list = parts()) {
	return data.published.map((one) => {
		const ids = one.part ?? [];
		const mine = ids.length ? any(ids.flatMap((id) => [id, ...(list.get(id)?.nodes ?? []).map(bare)])) : any(one.pieces);
		const but = any(one.but);
		const found = all.filter(({ name, assembly, bolt }) => (one.assembly ? [one.assembly].flat().includes(assembly) && !but(name) : mine(name) && !bolt));
		const quantity = list.get(ids[0])?.quantity;
		const count = one.count ?? (one.assembly ? 1 : (quantity?.value ?? quantity ?? 1));
		const is = found.reduce((sum, { kg: v }) => sum + v, 0) / count;
		const [low, high] = [one.kg].flat().length > 1 ? one.kg : [one.kg, one.kg].flat();
		const off = is > high ? is - high : is < low ? is - low : 0;
		return { ...one, name: one.name ?? (ids.length ? ids.join(' + ') : [one.assembly].flat().join(' + ')), is, low, high, off, count, found, wrong: Math.abs(off) > Math.max(0.05, 0.2 * (off > 0 ? high : low)) };
	});
}

/** What a piece would weigh if its closed bodies that are too thick had the usual wall of their material. */
export function hollow({ kg: is, bodies, rule }, data = DATA) {
	let less = 0;
	for (const one of bodies ?? []) {
		if (!one.closed || one.volume <= 0) continue;
		const own = data.materials[rule?.material ?? [...one.by].sort((a, b) => b[1] - a[1])[0][0]];
		const most = rule?.most ?? own.most, wall = (2 * one.volume) / one.area;
		if (most && wall > most) less += one.kg - (one.area * (rule?.wall ?? own.wall) * (rule?.density ?? own.density)) / 1e6;
	}
	return is - Math.max(0, less);
}

/**
 * The best guess for where the car's weight is: published where it is, else as drawn, with solid bodies made hollow. `[{ name, assembly, kg, at }]`.
 * Fluids are in it. What isn't modeled isn't.
 */
export function believed(all, data = DATA) {
	const out = new Map(all.map((one) => [one, { name: one.name, assembly: one.assembly, kg: Math.max(0, hollow(one, data)), at: one.at }]));
	// Whole units first, so that a part's own number wins inside them.
	for (const one of compared(all, data).toSorted((a, b) => !!b.assembly - !!a.assembly)) {
		const sum = one.found.reduce((s, piece) => s + out.get(piece).kg, 0), goal = ((one.low + one.high) / 2) * one.count;
		if (sum) for (const piece of one.found) out.get(piece).kg *= goal / sum;
	}
	const list = [...out.values()];
	for (const { what, kg: weight, at } of data.car.fluids) { const holder = all.find(({ name }) => name === at); if (holder) list.push({ name: what, assembly: 'fluids', kg: weight, at: holder.at }); }
	return list;
}

export const balance = (list) => { const sum = list.reduce((s, one) => s + one.kg, 0); return { kg: sum, at: [0, 1, 2].map((k) => list.reduce((s, one) => s + one.kg * one.at[k], 0) / sum) }; };

export function report(all) {
	const lines = [], say = (...text) => lines.push(...text);
	const list = compared(all), real = believed(all), { car } = DATA;
	const drawn = balance(all), guess = balance(real), [low, high] = car.curb;
	say('# What it weighs', '', 'Made by `node blender/weigh.mjs`, never by hand. Volume times density for what is closed, area times a usual wall for open sheets. How sure that is: [modeling.md](modeling.md), "Does it weigh what it should?". Densities, walls, and published weights with their sources: `blender/weights.json`.', '');
	say('## The car', '', `- As drawn: **${kg(drawn.kg)} kg**. The real one: ${low.toLocaleString('en')} to ${high.toLocaleString('en')} kg.`, `- Best guess of what's modeled: **${kg(guess.kg)} kg, ${Math.round((guess.kg / ((low + high) / 2)) * 100)}% of the car**. For that, parts have their published weight if there is one, what's drawn solid gets the usual wall of its material, and fluids are in. The rest isn't modeled, or its walls are thicker in the real car.`, `- ${kg(all.reduce((s, one) => s + one.sheet, 0))} kg of what's drawn are open sheets, whose wall we chose: ± 30%.`, "- **Most of what's missing is the body's frame**: ours is a simplified one of a few bars. The bare body of a Toyota Venza, which is 200 kg heavier than this car, weighs 386 kg (EPA's study by FEV, P100EW1M).", '');
	const by = new Map();
	for (const one of all) { const sum = by.get(one.assembly) ?? [0, 0]; sum[0] += one.kg; by.set(one.assembly, sum); }
	for (const one of real) { const sum = by.get(one.assembly) ?? [0, 0]; sum[1] += one.kg; by.set(one.assembly, sum); }
	say('By assembly, as drawn and as our best guess, in kg:', '', ...[...by].sort((a, b) => Math.abs(b[1][0] - b[1][1]) - Math.abs(a[1][0] - a[1][1])).map(([name, [is, should]]) => `- \`${name}\`: ${kg(is)}, ${kg(should)}`), '');
	const row = (one) => `- \`${one.name}\`: ${kg(one.is)} kg, published ${kg(one.low) === kg(one.high) ? kg(one.low) : `${kg(one.low)} to ${kg(one.high)}`} (${one.source})${one.count > 1 ? `. Each of ${one.count}` : ''}${one.why ? `. ${one.why}` : ''}`;
	const wrong = list.filter((one) => one.wrong).sort((a, b) => Math.abs(b.off * b.count) - Math.abs(a.off * a.count));
	say(`## Off from a published weight: ${wrong.length} of ${list.length}`, '', 'By how much of the car it is. Shops may weigh the box too.', '');
	for (const [title, test] of [['Too heavy: solid, or walls too thick', (one) => one.off > 0], ["Too light: something inside isn't drawn, or walls are too thin", (one) => one.off < 0]]) say(`**${title}**`, '', ...wrong.filter(test).map((one) => `${row(one)}. **${one.off > 0 ? '+' : ''}${kg(one.off * one.count)} kg**`), '');
	say('## Within 20% of a published weight', '', ...list.filter((one) => !one.wrong).map(row), '');
	const known = new Set(wrong.flatMap(({ found }) => found));
	const thick = all.map((one) => ({ ...one, less: one.kg - hollow(one) })).filter((one) => one.less > 0.15 && !one.bolt).sort((a, b) => b.less - a.less);
	say(`## Drawn solid: ${thick.length} parts`, '', "Closed bodies with a wall that nobody makes of that material. In brackets: what it would weigh with the usual wall. Some are blocks on purpose, since nobody opens them (motors, computers). Those need a comment and no change.", '', ...thick.slice(0, 60).map((one) => `- \`${one.name}\` (${one.assembly}): ${kg(one.kg)} kg (${kg(one.kg - one.less)}), ${one.wall.toFixed(0)} mm thick on average, ${one.material}${known.has(all.find(({ name }) => name === one.name)) ? '. Also above' : ''}`), '');
	const minus = all.filter((one) => one.kg < -0.0005);
	if (minus.length) say('## Drawn inside out', '', `Their volume is below 0: ${minus.map(({ name }) => `\`${name}\``).join(', ')}`, '');
	writeFileSync(join(import.meta.dirname, '../docs/weights.md'), `${lines.join('\n').trimEnd()}\n`);
	console.log(lines.slice(4, 9).join('\n'));
	console.log(`${wrong.length} of ${list.length} published weights are off, ${thick.length} parts are drawn solid: docs/weights.md`);
}
