/** Puts a journey's words to what one sees. The pictures of a lesson are the same in every language, and only its words differ. */
import type { Stop, Tag } from '../types';

/** A stop's words: its names stand in the order of its places. */
export interface Said {
	name: string;
	text: string | string[];
	tags?: string[];
}
export type Seen = Omit<Stop, 'name' | 'text' | 'tags'> & { tags: Omit<Tag, 'name'>[] };
export const join = (seen: Seen[], said: Said[]): Stop[] =>
	seen.map(({ tags, ...stop }, k) => {
		const { tags: names = [], ...words } = said[k];
		if (names.length !== tags.length || seen.length !== said.length)
			throw new Error(`${words.name}: names and places differ`);
		return { ...stop, ...words, tags: tags.map((tag, i) => ({ ...tag, name: names[i] })) };
	});
