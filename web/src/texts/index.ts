/**
 * All that the pages say, in English and Hungarian: one file per page and language in `en/` and `hu/`. The Hungarian ones have the type of the
 * English ones, so a missing text is an error. How to add one: web/CLAUDE.md, "Two languages".
 *
 * The address decides the language, and it stays the same until the next page load: a link to the other one loads the page anew. So
 * a text is a plain value (`T.car.close`), and the browser only ever gets one of the languages.
 */
import type { Lang } from '../course/types';
import { tidy } from '../course/words';
import type { Texts } from './en';

const HU = /^\/hu(?=\/|$)/;
export const langOf = (path: string): Lang => (HU.test(path) ? 'hu' : 'en');
export const lang: Lang = typeof location === 'undefined' ? 'en' : langOf(location.pathname);
/** The same texts, with each number and its unit on one line, also in what the functions make. */
function kept<V>(value: V): V {
	if (typeof value === 'string') return tidy(value) as V;
	if (typeof value === 'function')
		return ((...given: unknown[]) => kept(value(...given) as unknown)) as V;
	if (Array.isArray(value)) return value.map(kept) as V;
	if (value && typeof value === 'object')
		return Object.fromEntries(Object.entries(value).map(([key, one]) => [key, kept(one)])) as V;
	return value;
}
/** Filled by `ready`, before anything else of the site runs (`main.ts`). */
export const T = {} as Texts;
export async function ready(which = lang) {
	const { default: texts } = await (which === 'hu' ? import('./hu') : import('./en'));
	Object.assign(T, kept(texts));
}

/** An address without its language, and without a slash at the end: `/hu/lab/` is `/lab`, and `/hu/` is `/`. */
export const plain = (path: string) => path.replace(HU, '').replace(/(.)\/$/, '$1') || '/';
/** The gallery is in English only. */
const only = (path: string) => /^\/gallery(\/|$)/.test(path);
/** One of our addresses in a language, with whatever comes after it (`?show=egr`, `#u4`). */
export const inLang = (which: Lang, to: string) =>
	which === 'en' ||
	only(to) ||
	HU.test(to) ||
	!to.startsWith('/') ||
	/^\/(films|car|course)\/[^?#]+\.\w+$/.test(to)
		? to
		: `/hu${to}`;
/** The same for the language that one reads now. For each link in a page. */
export const to = (path: string) => inLang(lang, path);

const locale = lang === 'hu' ? 'hu-HU' : 'en-US';
/** A number with so many digits: 3.6 in English, and 3,6 in Hungarian. */
export const num = (value: number, digits = 0) =>
	value
		.toFixed(digits)
		.replace('-', '−')
		.replace('.', lang === 'hu' ? ',' : '.');
/** A number as short as it is: 7.6, or 8. */
export const short = (value: number) =>
	String(value)
		.replace('-', '−')
		.replace('.', lang === 'hu' ? ',' : '.');
/** `2026-12-31` as people write it. */
export const day = (iso: string) =>
	new Date(`${iso}T12:00:00`).toLocaleDateString(locale, {
		year: 'numeric',
		month: 'long',
		day: 'numeric'
	});
/** “a, b, and c”. */
export const list = (all: string[]) => new Intl.ListFormat(locale).format(all);
