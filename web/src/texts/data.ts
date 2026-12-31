/** What the build wrote in both languages. Each comes only in the one that somebody reads, before the page that needs it opens (sections.ts). */
import { lang } from '.';
import type { Course, Lesson } from '../facts';

/** The course as planned: docs/course.md. */
export let plan: { groups: Course; children: Lesson[] };
export async function loadPlan() {
	const { default: data } = await (lang === 'hu'
		? import('../generated/course.hu.json')
		: import('../generated/course.en.json'));
	plan = data as typeof plan;
}
/** What each node of the car is called. */
export let names: Record<string, string> = {};
export async function loadNames() {
	const { default: data } = await (lang === 'hu'
		? import('../generated/names.hu.json')
		: import('../generated/names.en.json'));
	names = data;
}
