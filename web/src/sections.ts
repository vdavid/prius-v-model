/**
 * The site's sections. The menu, the paths, and the titles all come from here, and each section's code loads when it's opened.
 * How to add one: web/CLAUDE.md, "Add a section".
 */
import type { Component } from 'svelte';
import { ADDRESSES } from './course/lessons';
import type { Lang } from './course/types';
import type icons from './icons.json';

export interface Section {
	path: string;
	name: string;
	/** Only those with one are in the menu. */
	icon?: keyof typeof icons;
	/** What it's written in, if not English. Its path then starts with it: `/hu/course/…`. */
	lang?: Lang;
	/** Behind a login. The menu has it only in a browser that got in once. */
	locked?: true;
	load: () => Promise<{ default: Component }>;
}
/** The car itself. `App.svelte` keeps it open behind the others, since it takes the longest to load. */
export const HOME = { path: '/', name: 'Car', icon: 'car' } as const;
export const SECTIONS: Section[] = [
	{ path: '/course', name: 'Course', icon: 'school', load: () => import('./pages/Course.svelte') },
	...ADDRESSES.map(({ path, lang, lesson, told }) => ({
		path,
		lang,
		name: told.name,
		load: lesson.page ?? (() => import('./pages/Lesson.svelte'))
	})),
	{ path: '/drive', name: 'Drive', icon: 'road', load: () => import('./pages/Drive.svelte') },
	{ path: '/lab', name: 'Lab', icon: 'flask', load: () => import('./pages/lab/Lab.svelte') },
	{ path: '/lab/rain', name: 'Rain', load: () => import('./pages/lab/Rain.svelte') },
	{ path: '/lab/fluids', name: 'Fluids', load: () => import('./pages/lab/Fluids.svelte') },
	{ path: '/lab/open', name: 'Open and move', load: () => import('./pages/lab/Open.svelte') },
	{
		path: '/lab/balance',
		name: 'Balance and weight',
		load: () => import('./pages/lab/Balance.svelte')
	},
	{ path: '/films', name: 'Films', icon: 'movie', load: () => import('./pages/Films.svelte') },
	{
		path: '/progress',
		name: 'Progress',
		icon: 'chart-bar',
		load: () => import('./pages/Progress.svelte')
	},
	{
		path: '/gallery',
		name: 'Gallery',
		icon: 'photo',
		locked: true,
		load: () => import('./pages/Gallery.svelte')
	},
	{ path: '/credits', name: 'Credits', load: () => import('./pages/Credits.svelte') }
];
export const sectionAt = (path: string) => SECTIONS.find((one) => one.path === path);
/** Whether a menu entry is where one is, or above it. */
export const isIn = (entry: string, path: string) => {
	const plain = path.replace(/^\/hu(?=\/)/, '');
	return entry === '/' ? plain === '/' : plain === entry || plain.startsWith(`${entry}/`);
};
