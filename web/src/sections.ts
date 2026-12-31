/**
 * The site's sections. The menu, the paths, and the titles all come from here, and each section's code loads when it's opened.
 * How to add one: web/CLAUDE.md, "Add a section".
 */
import type { Component } from 'svelte';
import { ADDRESSES, LESSONS } from './course/lessons';
import type icons from './icons.json';
import { lang, plain, T } from './texts';
import { loadNames, loadPlan } from './texts/data';

export interface Section {
	/** Without the language: `/hu/lab` is `/lab` here as well. */
	path: string;
	name: string;
	/** Only those with one are in the menu. */
	icon?: keyof typeof icons;
	/** Behind a login. The menu has it only in a browser that got in once. It's in English only. */
	locked?: true;
	load: () => Promise<{ default: Component }>;
}
const name = (path: string) => T.site.names[path];
/** The car itself. `App.svelte` keeps it open behind the others, since it takes the longest to load. */
export const HOME = { path: '/', name: name('/'), icon: 'car' } as const;
/** The lab's pages, once the parts' names are there. */
const lab = <P>(load: () => Promise<P>) =>
	Promise.all([load(), loadNames()]).then(([page]) => page);
export const SECTIONS: Section[] = [
	{
		path: '/course',
		name: name('/course'),
		icon: 'school' as const,
		load: () => loadPlan().then(() => import('./pages/Course.svelte'))
	},
	...ADDRESSES.filter((one) => one.lang === lang).map(({ path, lesson, told }) => ({
		path: plain(path),
		name: told.name,
		load: lesson.page ?? (() => import('./pages/Lesson.svelte'))
	})),
	{
		path: '/drive',
		name: name('/drive'),
		icon: 'road' as const,
		load: () => import('./pages/Drive.svelte')
	},
	{
		path: '/lab',
		name: name('/lab'),
		icon: 'flask' as const,
		load: () => import('./pages/lab/Lab.svelte')
	},
	{
		path: '/lab/rain',
		name: name('/lab/rain'),
		load: () => lab(() => import('./pages/lab/Rain.svelte'))
	},
	{
		path: '/lab/fluids',
		name: name('/lab/fluids'),
		load: () => lab(() => import('./pages/lab/Fluids.svelte'))
	},
	{
		path: '/lab/open',
		name: name('/lab/open'),
		load: () => lab(() => import('./pages/lab/Open.svelte'))
	},
	{
		path: '/lab/balance',
		name: name('/lab/balance'),
		load: () => import('./pages/lab/Balance.svelte')
	},
	{
		path: '/films',
		name: name('/films'),
		icon: 'movie' as const,
		load: () => import('./pages/Films.svelte')
	},
	{
		path: '/progress',
		name: name('/progress'),
		icon: 'chart-bar' as const,
		load: () => import('./pages/Progress.svelte')
	},
	{
		path: '/gallery',
		name: name('/gallery'),
		icon: 'photo' as const,
		locked: true as const,
		load: () => import('./pages/Gallery.svelte')
	},
	{ path: '/credits', name: name('/credits'), load: () => import('./pages/Credits.svelte') }
];
/** All three take a path without its language, as `plain` gives it. */
export const sectionAt = (path: string) => SECTIONS.find((one) => one.path === path);
/** Whether a menu entry is where one is, or above it. */
export const isIn = (entry: string, path: string) =>
	entry === '/' ? path === '/' : path === entry || path.startsWith(`${entry}/`);
/** Whether both languages have it. */
export const isInBoth = (path: string) => {
	const lesson = LESSONS.find(({ slug }) => path === `/course/${slug}`);
	return path !== '/gallery' && (!lesson || !!(lesson.in.en && lesson.in.hu));
};
