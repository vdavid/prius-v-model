/** That every lesson keeps the rules of docs/course.md, and that the plan there agrees with what the site has. */
import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { expect, test } from 'vitest';
import { childrensTrack, course } from '../../prepare/facts.ts';
import { root } from '../../prepare/repo.ts';
import { FILMS } from '../films';
import manifest from '../generated/manifest.json';
import { ADDRESSES, LESSONS } from './lessons';
import { clogOf } from './egr/figures';
import { speedOf } from './generator/gears';
import journeys from '../generated/journeys.json';
import { settle } from './journey/names';
import { STOP } from './stop/words';
import { STEPS, type Block, type Lang, type Lesson, type StepId } from './types';
import { count, tidy } from './words';

const plan = course().flatMap(({ units }) => units);
const loaded = await Promise.all(
	ADDRESSES.filter(({ told }) => told.load).map(async ({ path, lang, lesson, told }) => ({
		path,
		lang,
		slug: lesson.slug,
		guide: !!lesson.guide,
		lesson: (await told.load!()).default
	}))
);
const blocksOf = (lesson: Lesson) => lesson.steps.flatMap(({ blocks }) => blocks);
/** Every text that somebody reads, also those deep inside a figure. */
function textsOf(value: unknown): string[] {
	if (typeof value === 'string') return [value];
	if (Array.isArray(value)) return value.flatMap(textsOf);
	if (value && typeof value === 'object') return Object.values(value).flatMap(textsOf);
	return [];
}

test('a lesson that one can take is marked ready in docs/course.md, at its place', () => {
	for (const { plan: name, unit, number } of LESSONS) {
		const all = unit === 'kids' ? childrensTrack() : plan.find(({ id }) => id === unit)?.lessons;
		const found = all?.[number - 1];
		expect(found?.name, `${name}: lesson ${number} of ${unit}`).toBe(name);
		expect(found?.mark, `${name} is on the site, so docs/course.md has to say ready`).toBe('ready');
	}
});
test('addresses are plain, and nobody has two', () => {
	expect(new Set(ADDRESSES.map(({ path }) => path)).size).toBe(ADDRESSES.length);
	for (const { slug } of LESSONS) expect(slug).toMatch(/^[a-z][a-z0-9-]+$/);
});
test.each(loaded)(
	'$path keeps its steps in order, and asks before it tells',
	({ lesson, guide }) => {
		expect(lesson.steps.some(({ id }) => id === 'sure')).toBe(true);
		const marks = lesson.steps.map(({ id, at }) => at ?? id);
		expect(new Set(marks).size).toBe(marks.length);
		if (guide)
			return expect(lesson.steps.every(({ id, name }) => name || id === 'sure')).toBe(true);
		const order = lesson.steps.map(({ id }) => STEPS.indexOf(id as StepId));
		expect(order).toEqual([...new Set(order)].sort((a, b) => a - b));
		expect(order).not.toContain(-1);
		const gate = lesson.steps.findIndex(({ blocks }) => blocks.some((one) => 'guess' in one));
		expect(lesson.steps[gate]?.id).toBe('predict');
		const shows = (one: Block) =>
			'figure' in one || 'model' in one || 'film' in one || 'journey' in one;
		// Where it is comes first. What it does waits for the guess.
		const before = lesson.steps.slice(0, gate + 1).filter(({ id }) => id !== 'where');
		expect(before.some(({ blocks }) => blocks.some(shows))).toBe(false);
	}
);
test.each(loaded)('$path only has pieces that exist', ({ lesson }) => {
	for (const one of blocksOf(lesson)) {
		if ('guess' in one) {
			expect(one.guess.options[one.guess.right]).toBeDefined();
			expect(one.guess.replies.length).toBe(one.guess.options.length);
		}
		if ('cards' in one) expect(one.cards.length).toBeLessThanOrEqual(3);
		if ('rows' in one) for (const row of one.rows) expect(row.length).toBe(one.head.length);
		if ('film' in one) {
			expect(FILMS.map(({ id }) => id)).toContain(one.film);
			expect(existsSync(join(root, `web/public/films/${one.film}.mp4`))).toBe(true);
		}
		if ('model' in one)
			for (const file of one.model.files)
				expect(manifest.files.map(({ name }) => name)).toContain(file);
		if ('journey' in one) {
			const { map, stops, streams = {}, chain = [], poster } = one.journey;
			const groups = (journeys as Record<string, { groups: { id: string }[] }>)[map].groups;
			const known = groups.map(({ id }) => id);
			for (const { show, move = {}, turn = {}, cut, streams: on = [], at = 0 } of stops) {
				const named = [show, move, turn].flatMap((all) => Object.keys(all));
				for (const id of [...named, ...(cut?.of ?? [])]) expect(known).toContain(id);
				for (const id of on) expect(Object.keys(streams)).toContain(id);
				expect(at).toBeLessThan(Math.max(chain.length, 1));
			}
			for (const end of poster ? ['', '-tall'] : [])
				expect(existsSync(join(root, `web/public/course/${poster}${end}.webp`))).toBe(true);
		}
	}
});
test('names in a journey stay inside the picture, and off each other', () => {
	const spots = [0, 1, 2].map((k) => ({
		at: [380 - k, 200 + k * 4] as [number, number],
		side: 'right' as const,
		w: 120,
		h: 30
	}));
	const [a, b, c] = settle(spots, { wide: 390, high: 420 });
	for (const { x, y } of [a, b, c]) {
		expect(x).toBeGreaterThanOrEqual(0);
		expect(x + 120).toBeLessThanOrEqual(390);
		expect(y + 30).toBeLessThanOrEqual(420);
	}
	expect(b.y - a.y).toBeGreaterThanOrEqual(30);
	expect(c.y - b.y).toBeGreaterThanOrEqual(30);
});
test('both languages of a lesson have the same steps, made of the same pieces', () => {
	const shape = (lesson: Lesson) =>
		lesson.steps.map(({ id, blocks }) => [id, blocks.map((one) => Object.keys(one).sort().join())]);
	for (const { slug, lesson } of loaded)
		for (const other of loaded.filter((one) => one.slug === slug))
			expect(shape(other.lesson), slug).toEqual(shape(lesson));
});
const LANGUAGES: Lang[] = ['en', 'hu'];
const WRONG: Record<Lang, [RegExp, string][]> = {
	en: [[/„/, 'a Hungarian quotation mark']],
	hu: [
		[/“/, 'an English quotation mark: „így”'],
		[/\d\.\d/, 'a decimal point: 3,6'],
		[/\d,\d{3}(?!\d)(?!-)/, 'a comma in a long number: 4044, 10 000'],
		[/\d%?-(tól|től)\b.*\d%?-ig\b.*–/, 'a dash and words for the same range']
	]
};
const written = [
	...loaded.map(({ path, lang, lesson }) => ({ path, lang, texts: textsOf(lesson) })),
	...LANGUAGES.map((lang) => ({ path: `stop in ${lang}`, lang, texts: textsOf(STOP[lang]) }))
];
test('the children’s lesson has the same parts in both languages, and its pictures', () => {
	const shape = (lang: Lang) => STOP[lang].parts.map((one) => [one.say.length, one.picture?.[0]]);
	expect(shape('hu')).toEqual(shape('en'));
	for (const { picture } of STOP.en.parts)
		if (picture) expect(existsSync(join(root, `web/public/course/${picture[0]}.webp`))).toBe(true);
});
test.each(written)('$path is written as its language is', ({ lang, texts }) => {
	for (const text of texts) {
		expect(text, 'a straight quotation mark').not.toMatch(/["']/);
		expect(text, 'an em dash').not.toMatch(/—/);
		for (const [bad, why] of WRONG[lang]) expect(text, why).not.toMatch(bad);
	}
});
test('numbers look as they do in each language', () => {
	expect(count(-4044, 'en')).toBe('−4,044');
	expect(count(-4044, 'hu')).toBe('−4044');
	expect(count(12500, 'hu')).toBe('12\u00a0500');
	expect(tidy('At 50 km/h, 650 V, 10 000 km, and 4 kerék')).toBe(
		'At 50\u00a0km/h, 650\u00a0V, 10\u00a0000\u00a0km, and 4 kerék'
	);
});
test('the generator’s rule gives the numbers of its lesson', () => {
	expect(speedOf({ kmh: 50, rpm: 0 })).toBeCloseTo(-4044, -0.5);
	expect(speedOf({ kmh: 0, rpm: 1000 })).toBe(3600);
});
test('the exhaust gas’s lesson says what soot does, as its valve does it', () => {
	expect([0, 25, 60, 90].map(clogOf)).toEqual(['free', 'hidden', 'less', 'shut']);
});
