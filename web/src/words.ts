/** Small helpers for texts: weights, capitals, and the search. The texts themselves are in src/texts/. */
import type { Weight } from './facts';
import { lang, num, T } from './texts';
import { count } from './course/words';

export const kilos = ({ kg }: Weight) => {
	const say = (v: number) =>
		v < 1 ? `${Math.round(v * 1000)} g` : `${num(v, v < 10 ? 2 : 1).replace(/[.,]?0+$/, '')} kg`;
	const [low, high] = new Set(kg.map(say));
	return T.car.kilos(low, high);
};
export const thousands = (value: number) => count(value, lang);
/** Capital first, for a text that starts in the middle of a sentence. */
export const upper = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
/** The best first. A word at the start counts more than one in the middle. */
export function search<P extends { name: string; id: string; english?: string; number?: string }>(
	parts: P[],
	query: string
): P[] {
	const words = query.toLowerCase().split(/\s+/).filter(Boolean);
	if (!words.length) return [];
	return parts
		.flatMap((part) => {
			const text =
				`${part.name} ${part.id} ${part.english ?? ''} ${part.number ?? ''}`.toLowerCase();
			if (!words.every((word) => text.includes(word))) return [];
			const name = part.name.toLowerCase();
			return [
				{
					part,
					rank:
						(name.startsWith(words[0]) ? 0 : words.every((word) => name.includes(word)) ? 1 : 2) +
						name.length / 1000
				}
			];
		})
		.sort((a, b) => a.rank - b.rank)
		.map(({ part }) => part);
}
