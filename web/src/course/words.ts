/** What the lesson pages say around a lesson, and how each language writes numbers. */
import type { Lang, StepId } from './types';

export const LANGS: Record<Lang, string> = { en: 'English', hu: 'Magyar' };

export const STEP: Record<Lang, Record<StepId, string>> = {
	en: {
		where: 'Where is it?',
		remember: 'Remember',
		predict: 'Predict',
		turn: 'Turn it',
		rule: 'Name the rule',
		break: 'Break it',
		check: 'Check it on your car',
		clean: 'What to do about it',
		sure: 'How sure is this?',
		keep: 'Keep it'
	},
	hu: {
		where: 'Hol van?',
		remember: 'Idézd fel',
		predict: 'Tippelj',
		turn: 'Forgasd meg',
		rule: 'Mondd ki a szabályt',
		break: 'Tedd próbára',
		check: 'Nézd meg a saját autódon',
		clean: 'Mit tegyél?',
		sure: 'Mennyire biztos ez?',
		keep: 'Jegyezd meg'
	}
};
const EN = {
	course: 'Course',
	unit: (n: number) => `Unit ${n}`,
	kids: 'With a child',
	minutes: (n: number) => `About ${n} minutes.`,
	show: 'Show the answer',
	hide: 'Hide the answer',
	first:
		'Pick one before you read on: an answer sticks better once you’ve guessed. In a hurry? Scroll on, it’s all below.',
	play: 'Play',
	pause: 'Pause',
	loading: 'Loading the parts',
	failed: 'This didn’t load.',
	reload: 'Reload the page',
	turnable: 'Drag to turn it. With the keyboard: arrows, plus, and minus.',
	closer: 'Closer',
	farther: 'Farther away',
	later: 'Ask yourself these again in a few weeks:',
	other: 'Read it in English',
	parts: 'On this page',
	home: 'Back to its lesson',
	from: 'comes from',
	to: 'goes to',
	back: 'One stop back',
	next: 'Next stop',
	front: 'front',
	map: 'The car from above: where you stand, and where you look'
};
export const WORDS: Record<Lang, typeof EN> = {
	en: EN,
	hu: {
		course: 'Tanfolyam',
		unit: (n) => `${n}. fejezet`,
		kids: 'Gyerekkel',
		minutes: (n) => `Körülbelül ${n} perc.`,
		show: 'Mutasd a választ',
		hide: 'Rejtsd el a választ',
		first:
			'Válassz egyet, mielőtt továbbolvasol: ha előbb tippelsz, jobban megmarad. Sietsz? Görgess tovább, lent minden ott van.',
		play: 'Indítás',
		pause: 'Megállítás',
		loading: 'Töltöm az alkatrészeket',
		failed: 'Ez nem töltődött be.',
		reload: 'Töltsd újra az oldalt',
		turnable: 'Húzással forgatható. Billentyűzettel: nyilak, plusz és mínusz.',
		closer: 'Közelebb',
		farther: 'Távolabb',
		later: 'Pár hét múlva kérdezd meg magadtól újra:',
		other: 'Olvasd magyarul',
		parts: 'Ezen az oldalon',
		home: 'Vissza a leckéhez',
		from: 'innen jön',
		to: 'ide megy',
		back: 'Vissza egyet',
		next: 'Tovább',
		front: 'eleje',
		map: 'Az autó felülről: hol állsz, és merre nézel'
	}
};

const THIN = '\u00a0';
/** Whole numbers: 4,044 in English, 4044 and 10 000 in Hungarian. */
export function count(value: number, lang: Lang) {
	const text = String(Math.abs(Math.round(value)));
	const gap = lang === 'hu' ? (text.length > 4 ? THIN : '') : ',';
	return (Math.round(value) < 0 ? '−' : '') + text.replace(/\B(?=(\d{3})+$)/g, gap);
}
/** Keeps a number and its unit on one line, and the groups of a long number. */
export const tidy = (text: string) =>
	text.replace(
		/(\d) (?=(?:km\/h|km|cm|mm|m|kg|g|l|V|kW|A|bar|kPa|rpm|°C|%|fok|perc|liter|\d{3}(?!\d))(?![\p{L}\d]))/gu,
		`$1${THIN}`
	);
