import type { Lang } from '../course/types';
import { inLang, lang, plain } from '../texts';

/** What somebody chose last. It never sends anybody to another page: it only decides whether the other language gets offered. */
const KEY = 'language';
export const chosen = (): string | null => {
	try {
		return localStorage.getItem(KEY);
	} catch {
		return null;
	}
};
export const choose = (which: Lang) => {
	try {
		localStorage.setItem(KEY, which);
	} catch {
		// Some browsers forbid keeping things.
	}
};
/** The language that one doesn't read now. */
export const other: Lang = lang === 'hu' ? 'en' : 'hu';

/** The open page in the other language. */
export const elsewhere = (path: string) => inLang(other, plain(path));
/**
 * What's after the path (`?show=egr`, `#u4`) changes without the link's knowing, so it's added when somebody is about to use it: at a press, on
 * focus, and at the click itself, which also counts as a choice.
 */
export function keeps(path: string) {
	const keep = (event: Event) => {
		(event.currentTarget as HTMLAnchorElement).href =
			elsewhere(path) + location.search + location.hash;
	};
	return {
		href: elsewhere(path),
		onpointerdown: keep,
		onfocus: keep,
		onclick: (event: Event) => {
			keep(event);
			choose(other);
		}
	};
}
