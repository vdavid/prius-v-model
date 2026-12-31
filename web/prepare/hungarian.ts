/**
 * The Hungarian side of the data: what the parts list, why/, and docs/course.md say in English, looked up in `words/*.json` by the English text
 * itself. So a text that changed has no Hungarian until somebody writes it, and the site shows the English one until then. `pnpm words` lists those.
 */
import type { Course, Lesson, PartFacts } from '../src/facts.ts';
import type { ThingsData } from '../src/car/things.ts';
import { json } from './repo.ts';
import { THINGS_HU } from './things-hu.ts';

export const FILES = ['names', 'reasons', 'materials', 'course'] as const;
export type WordFile = (typeof FILES)[number];
export const words = Object.fromEntries(
	FILES.map((name) => [name, json<Record<string, string>>(`web/words/${name}.json`)])
) as Record<WordFile, Record<string, string>>;

/** As it's looked up: on one line, without links into the repo. */
export const tidied = (text: string) =>
	text
		.replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
		.replace(/\s+/g, ' ')
		.trim();

/** What has no Hungarian yet, and what somebody asked for. */
export const missing = new Map<WordFile, Set<string>>(FILES.map((name) => [name, new Set()]));
export const asked = new Map<WordFile, Set<string>>(FILES.map((name) => [name, new Set()]));
function say(file: WordFile, text: string): string {
	const whole = tidied(text);
	if (!whole) return text;
	// A part's reason gets its capital on the way (`partFacts`).
	const small = whole.charAt(0).toLowerCase() + whole.slice(1);
	const key = !words[file][whole] && words[file][small] ? small : whole;
	asked.get(file)!.add(key);
	if (words[file][key]) return words[file][key];
	missing.get(file)!.add(key);
	return key;
}

export const hungarianFacts = (facts: PartFacts[]): PartFacts[] =>
	facts.map((part) => ({
		...part,
		name: say('names', part.name),
		english: part.name,
		material: part.material && say('materials', part.material),
		beside: part.beside && say('names', part.beside),
		purpose: part.purpose && { ...part.purpose, text: say('reasons', part.purpose.text) },
		features: part.features.map((one) => ({
			...one,
			name: say('reasons', one.name),
			text: say('reasons', one.text)
		})),
		compared: part.compared && { ...part.compared, text: say('reasons', part.compared.text) }
	}));
export const hungarianNames = (names: Record<string, string>) =>
	Object.fromEntries(Object.entries(names).map(([node, name]) => [node, say('names', name)]));

/** Their English names stay as other words, so that the search finds them in both languages. */
export function hungarianThings(data: ThingsData): ThingsData {
	return {
		...data,
		things: data.things.map((thing) => {
			const [name, also] = THINGS_HU[thing.id] ?? [];
			return {
				...thing,
				name: name ?? thing.name,
				also: [also, thing.name, thing.also].filter(Boolean).join(' ')
			};
		})
	};
}

const lesson = (one: Lesson): Lesson => ({
	...one,
	name: say('course', one.name),
	goal: say('course', one.goal)
});
export const hungarianCourse = (groups: Course, children: Lesson[]) => ({
	groups: groups.map((group) => ({
		name: say('course', group.name),
		intro: say('course', group.intro),
		units: group.units.map((unit) => ({
			...unit,
			name: say('course', unit.name),
			question: say('course', unit.question),
			lessons: unit.lessons.map(lesson),
			model: say('course', unit.model),
			car: say('course', unit.car),
			gaps: say('course', unit.gaps)
		}))
	})),
	children: children.map(lesson)
});
