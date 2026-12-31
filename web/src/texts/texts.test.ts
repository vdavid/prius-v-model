/** That both languages say everything, and the Hungarian keeps the rules of its typography. */
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { brotliDecompressSync, gunzipSync } from 'node:zlib';
import { expect, test } from 'vitest';
import { missing, words } from '../../prepare/hungarian.ts';
import { root } from '../../prepare/repo.ts';
import type { PartFacts } from '../facts';
import type { ThingsData } from '../car/things';
import courseEn from '../generated/course.en.json';
import courseHu from '../generated/course.hu.json';
import manifest from '../generated/manifest.json';
import { LOOPS } from '../lab/loops';
import type { LoopPack } from '../lab/types';
import { unpack } from '../lab/unpack';
import { inLang, plain } from '.';
import en from './en';
import hu from './hu';

/** Every text by its path, also those that functions make, with numbers and words that they may get. */
function flat(value: unknown, path = ''): [string, string][] {
	if (typeof value === 'string') return [[path, value]];
	if (typeof value === 'function') {
		const out = [];
		for (const n of [0, 1, 3]) {
			const made: unknown = value(...Array.from({ length: value.length }, () => n));
			out.push(...flat(made, `${path}(${n})`));
		}
		return out;
	}
	if (value && typeof value === 'object')
		return Object.entries(value).flatMap(([key, one]) => flat(one, path ? `${path}.${key}` : key));
	return [];
}
const [english, hungarian] = [new Map(flat(en)), new Map(flat(hu))];
/** Texts that may be the same in both: names, numbers, and what only one language needs. */
const SAME = /credits\.what|\.path$|^car\.keys|lab\.fluids\.places|progress\.names|credits\.who/;
const open = <T>(url: string) =>
	JSON.parse(gunzipSync(readFileSync(join(root, 'web/public', url))).toString()) as T;

test('no text is missing in either language', () => {
	for (const [path, text] of english) {
		if (!SAME.test(path)) expect(hungarian.has(path), `hu: ${path}`).toBe(true);
		expect(text.trim(), path).not.toBe('');
	}
	for (const [path, text] of hungarian) {
		if (!SAME.test(path)) expect(english.has(path), `en: ${path}`).toBe(true);
		expect(text.trim(), path).not.toBe('');
	}
});
test('nothing is left in English by mistake', () => {
	for (const [path, text] of hungarian)
		if (!SAME.test(path) && /\p{L}{4}/u.test(text) && text.length > 12)
			expect(text, path).not.toBe(english.get(path));
});
/** Curly quotes of the right kind, no em dashes, decimal commas, and no thousands with a comma. */
const check = (text: string, path: string) => {
	expect(text, path).not.toMatch(/[“‘"'—]|\d\.\d(?!\d*\.)(?!\.)|\d,\d{3}(?!\d)/);
	expect((text.match(/„/g) ?? []).length, path).toBe((text.match(/”/g) ?? []).length);
};
test('the Hungarian is typeset as Hungarian', () => {
	for (const [path, text] of hungarian)
		if (!/\.path$|^credits\.skinText|^drive\.policeTalk/.test(path)) check(text, path);
	for (const file of ['names', 'reasons', 'course'] as const)
		for (const [key, text] of Object.entries(words[file]))
			check(text.replace(/\d+[A-Z/]\S*|3,703|201,6/g, ''), `words/${file}.json: ${key}`);
});
test('every part and every thing has a Hungarian name: `pnpm words` lists those without', () => {
	const parts = {
		en: open<PartFacts[]>(manifest.facts.en),
		hu: open<PartFacts[]>(manifest.facts.hu)
	};
	const none = parts.en.filter(({ name }) => !words.names[name]).map(({ name }) => name);
	// Whoever adds a part sees it here. On GitHub it's only said, or every new part would hold up everybody's deploys.
	if (process.env.CI && none.length) console.warn(`No Hungarian name yet: ${none.join(', ')}`);
	else expect(none).toEqual([]);
	expect(parts.hu.map(({ id }) => id)).toEqual(parts.en.map(({ id }) => id));
	expect(parts.hu[0].english).toBe(parts.en[0].name);
	const things = {
		en: open<ThingsData>(manifest.things.en).things,
		hu: open<ThingsData>(manifest.things.hu).things
	};
	for (const [k, { id, name }] of things.en.entries())
		expect(things.hu[k].name === name && !/^Inverter$/.test(name), id).toBe(false);
	expect(missing.size).toBeGreaterThan(0);
});
test('no two parts that differ in English share a Hungarian name', () => {
	const seen = new Map<string, string>();
	const twice: string[] = [];
	for (const [key, text] of Object.entries(words.names)) {
		if (seen.has(text)) twice.push(`${text}: ${seen.get(text)} / ${key}`);
		seen.set(text, key);
	}
	expect(twice).toEqual([]);
});
test('the course has all its lessons in Hungarian', () => {
	const flatten = (all: typeof courseEn) => [
		...all.groups.flatMap(({ units }) => units.flatMap(({ lessons }) => lessons)),
		...all.children
	];
	for (const [k, one] of flatten(courseEn).entries()) {
		expect(flatten(courseHu)[k].plan).toBe(one.plan);
		expect(flatten(courseHu)[k].name, one.name).not.toBe(one.name);
	}
});
test('every loop of the lab has its name and its words, and every place in it', () => {
	for (const { id } of LOOPS) {
		expect(en.lab.fluids.loops[id], id).toBeDefined();
		const file = brotliDecompressSync(readFileSync(join(root, `web/recorded/fluid-${id}.br`)));
		const { places } = unpack<LoopPack>(new Uint8Array(file).buffer).head;
		for (const { name } of places) expect(hu.lab.fluids.places[name], name).toBeDefined();
	}
});
test('addresses keep their place in the other language', () => {
	expect(inLang('hu', '/?show=egr')).toBe('/hu/?show=egr');
	expect(inLang('hu', '/course#u4')).toBe('/hu/course#u4');
	expect(inLang('hu', '/gallery')).toBe('/gallery');
	expect(inLang('hu', '/hu/course/egr')).toBe('/hu/course/egr');
	expect(inLang('hu', '/films/egr.mp4')).toBe('/films/egr.mp4');
	expect(inLang('en', '/lab')).toBe('/lab');
	for (const [path, at] of [
		['/', '/'],
		['/hu', '/'],
		['/hu/', '/'],
		['/hu/lab/', '/lab'],
		['/hungry', '/hungry'],
		['/lab', '/lab']
	])
		expect(plain(path)).toBe(at);
});
test('each page asks only for texts, and never types one in itself', () => {
	const files = readdirSync(join(root, 'web/src'), { recursive: true, encoding: 'utf8' });
	const own = /^(pages\/(Gallery|GalleryViewer)|ui\/Language|course\/)/;
	for (const file of files.filter((one) => one.endsWith('.svelte') && !own.test(one))) {
		const markup = readFileSync(join(root, 'web/src', file), 'utf8')
			.replace(/<(script|style)[\s\S]*?<\/\1>/g, '')
			.replace(/<kbd>\w+<\/kbd>|<!--[\s\S]*?-->/g, '')
			.replace(/\{[^{}]*(\{[^{}]*(\{[^{}]*\}[^{}]*)*\}[^{}]*)*\}/g, '');
		const typed = [
			...markup.matchAll(/(?:>|(?:title|aria-label|placeholder)=")([^<>"]*\p{L}{3}[^<>"]*)/gu)
		]
			.map(([, text]) => text.trim())
			.filter((text) => text !== 'Prius Plus' && !/[=(]/.test(text));
		expect(typed, file).toEqual([]);
	}
});
