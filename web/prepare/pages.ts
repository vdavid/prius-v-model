/**
 * After `vite build`: one small file per address and language, so that a link has the right language and title before any script runs, and says
 * where the page is in the other language. All else in it is the built index.html. The gallery has none of its own, and unknown addresses get
 * index.html (`not_found_handling` in wrangler.jsonc).
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { LESSONS } from '../src/course/lessons.ts';
import type { Lang } from '../src/course/types.ts';
import en from '../src/texts/en/site.ts';
import hu from '../src/texts/hu/site.ts';
import { web } from './repo.ts';

const SITE = 'https://prius.veszelovszki.com';
const dist = join(web, 'dist');
const page = readFileSync(join(dist, 'index.html'), 'utf8');
const texts = { en, hu };
const escape = (text: string) =>
	text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;');

const pages = new Map<string, Partial<Record<Lang, string>>>();
for (const path of Object.keys(en.names))
	if (path !== '/gallery') pages.set(path, { en: texts.en.names[path], hu: texts.hu.names[path] });
for (const { slug, in: told } of LESSONS)
	pages.set(`/course/${slug}`, { en: told.en?.name, hu: told.hu?.name });

const at = (path: string, lang: Lang) => (lang === 'hu' ? `/hu${path}` : path);
let count = 0;
for (const [path, names] of pages) {
	const langs = (['en', 'hu'] as const).filter((lang) => names[lang]);
	const links = langs.map((lang) => [lang, at(path, lang)]);
	const others =
		langs.length > 1
			? [...links, ['x-default', path]]
					.map(([lang, to]) => `<link rel="alternate" hreflang="${lang}" href="${SITE}${to}" />`)
					.join('\n\t\t')
			: '';
	for (const lang of langs) {
		const title = path === '/' ? 'Prius Plus' : `${names[lang]} · Prius Plus`;
		const file = join(dist, path === '/' ? at('/index.html', lang) : `${at(path, lang)}.html`);
		mkdirSync(dirname(file), { recursive: true });
		const made = page
			.replace('<html lang="en">', `<html lang="${lang}">`)
			.replace('<title>Prius Plus</title>', () => `<title>${escape(title)}</title>\n\t\t${others}`);
		if (!made.includes(`lang="${lang}"`) || !made.includes(escape(title)))
			throw new Error(
				'index.html looks different, so prepare/pages.ts finds no language or title in it'
			);
		writeFileSync(file, made);
		count++;
	}
}
console.log(`${count} pages in ${dist}`);
