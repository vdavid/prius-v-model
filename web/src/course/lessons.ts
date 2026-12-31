/**
 * All lessons that one can take today. The addresses, the course page, and the tests follow from here, and each lesson's own code loads when
 * it's opened. How to add one: web/CLAUDE.md, "Add a lesson".
 */
import type { Component } from 'svelte';
import type { Lang, Lesson } from './types';

export interface Told {
	name: string;
	/** What it asks at the start, for the course page. */
	question: string;
	/** Its content. A lesson with a page of its own has none. */
	load?: () => Promise<{ default: Lesson }>;
}
export interface LessonInfo {
	slug: string;
	/** Its name in docs/course.md, letter by letter. There it has to be marked `ready`: a test compares them. */
	plan: string;
	/** Its unit there, or `kids` for the children's track. */
	unit: string;
	number: number;
	minutes: number;
	in: { en: Told; hu?: Told } | { en?: Told; hu: Told };
	/** How to do something, instead of why it is so: it needs no guess, and its steps are its own. */
	guide?: true;
	/** The lesson that a guide belongs to, by its slug: the way back at its top goes there. */
	of?: string;
	/** A page of its own instead of the eight steps. */
	page?: () => Promise<{ default: Component }>;
}
export const LESSONS: LessonInfo[] = [
	{
		slug: 'generator',
		plan: 'The generator that runs backward',
		unit: 'u2',
		number: 2,
		minutes: 18,
		in: {
			en: {
				name: 'The generator that runs backward',
				question: 'You drive 50 km/h, and the engine is off. What does the generator do?',
				load: () => import('./generator/en')
			},
			hu: {
				name: 'A generátor, amelyik hátrafelé forog',
				question: '50 km/h-val mész, és a benzinmotor áll. Mit csinál közben a generátor?',
				load: () => import('./generator/hu')
			}
		}
	},
	{
		slug: 'stop',
		plan: 'How does the car stop?',
		unit: 'kids',
		number: 2,
		minutes: 10,
		page: () => import('./stop/Page.svelte'),
		in: {
			en: {
				name: 'How does the car stop?',
				question: 'For a child of about six, with a grown-up beside: does a car have feet?'
			},
			hu: {
				name: 'Hogyan áll meg az autó?',
				question: 'Egy hat év körüli gyereknek, egy felnőttel: van az autónak lába?'
			}
		}
	},
	{
		slug: 'egr',
		plan: 'Breathing its own exhaust',
		unit: 'u7',
		number: 4,
		minutes: 12,
		in: {
			en: {
				name: 'EGR: the engine that breathes its own exhaust',
				question: 'Where is it, what does it link, what is it for, and when does it need cleaning?',
				load: () => import('./egr/en')
			},
			hu: {
				name: 'EGR: a motor, amelyik visszaszívja a kipufogógázát',
				question: 'Hol van, mit köt össze, mire jó, és mikor kell tisztítani?',
				load: () => import('./egr/hu')
			}
		}
	},
	{
		slug: 'egr-cleaning',
		plan: 'Cleaning the EGR',
		unit: 'u7',
		number: 5,
		minutes: 12,
		guide: true,
		of: 'egr',
		in: {
			en: {
				name: 'How to clean the EGR',
				question:
					'Three jobs, from the easier one to the hard one. What’s in the way, and where do you stop?',
				load: () => import('./egr/cleaning-en')
			},
			hu: {
				name: 'Hogyan kell kitisztítani az EGR-t?',
				question: 'Három munka, a könnyebbtől a nehézig. Mi van útban, és hol állj meg?',
				load: () => import('./egr/cleaning-hu')
			}
		}
	}
];

export const pathOf = (slug: string, lang: Lang) =>
	`${lang === 'en' ? '' : `/${lang}`}/course/${slug}`;
/** Every address of a lesson, one per language that it has. */
export const ADDRESSES = LESSONS.flatMap((lesson) =>
	(Object.entries(lesson.in) as [Lang, Told][]).map(([lang, told]) => ({
		path: pathOf(lesson.slug, lang),
		lang,
		lesson,
		told
	}))
);
export type Address = (typeof ADDRESSES)[number];
export const addressAt = (path: string) =>
	ADDRESSES.find((one) => one.path === path.replace(/\/$/, ''));
