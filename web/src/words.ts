/** How the site says what the parts list says in one word. The meanings are docs/format.md's. */
import type { Weight } from './facts';

export const SHAPE: Record<string, { short: string; long: string }> = {
	exact: { short: 'Exact', long: 'Within half a millimeter all over.' },
	sized: {
		short: 'Sized',
		long: 'Its main sizes are published or measured, and good to a millimeter.'
	},
	shaped: {
		short: 'Shaped by photos',
		long: 'Its outline follows photos, within about a centimeter.'
	},
	rough: {
		short: 'Rough',
		long: 'Drawn by eye. It’s the right kind of thing and about the right size, and may be off by centimeters.'
	},
	show: {
		short: 'Only an example',
		long: 'Nobody can check it. It’s there to explain how the thing works.'
	}
};
export const PLACE: Record<string, { short: string; long: string; sure: boolean }> = {
	published: { short: 'Published', long: 'A document says where it sits.', sure: true },
	scan: { short: 'Scanned', long: 'Read off a 3D scan of a car.', sure: true },
	photo: { short: 'From photos', long: 'Read off a photo.', sure: true },
	drawing: { short: 'From a drawing', long: 'A drawing shows where it sits.', sure: true },
	neighbor: {
		short: 'From its neighbor',
		long: 'Its place follows from the part it’s on.',
		sure: true
	},
	room: {
		short: 'Where there was room',
		long: 'Near where it belongs, wherever it fit.',
		sure: false
	},
	guess: { short: 'Guessed', long: 'Placed by eye.', sure: false },
	unknown: { short: 'Not written down', long: 'Nobody noted how we know its place.', sure: false }
};
export const SURE: Record<string, string> = {
	known: 'a source says so',
	likely: 'likely',
	guess: 'a guess',
	unknown: 'nobody knows'
};

export const kilos = ({ kg }: Weight) => {
	const say = (v: number) =>
		v < 1 ? `${Math.round(v * 1000)} g` : `${+v.toFixed(v < 10 ? 2 : 1)} kg`;
	const all = [...new Set(kg.map(say))];
	return all.join(' to ');
};
export const thousands = (value: number) =>
	Math.round(value).toLocaleString('en-US').replace('-', '−');
/** Capital first, for a text that starts in the middle of a sentence. */
export const upper = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
/** The best first. A word at the start counts more than one in the middle. */
export function search<T extends { name: string; id: string }>(parts: T[], query: string): T[] {
	const words = query.toLowerCase().split(/\s+/).filter(Boolean);
	if (!words.length) return [];
	return parts
		.flatMap((part) => {
			const text = `${part.name} ${part.id}`.toLowerCase();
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
