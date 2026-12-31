/** `pnpm words`: what still needs Hungarian, and what's in `words/` that nobody asks for any more. `pnpm words prune` takes the latter out. */
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { childrensTrack, course, partFacts } from './facts.ts';
import {
	asked,
	FILES,
	hungarianCourse,
	hungarianFacts,
	hungarianNames,
	missing,
	words
} from './hungarian.ts';
import { namesOf } from './lab.ts';
import { parts, root } from './repo.ts';

const list = parts();
hungarianFacts(partFacts(list));
hungarianNames(namesOf(list));
hungarianCourse(course(), childrensTrack());
for (const name of FILES) {
	const none = [...missing.get(name)!];
	const extra = Object.keys(words[name]).filter((key) => !asked.get(name)!.has(key));
	console.log(
		`words/${name}.json: ${none.length} without Hungarian, ${extra.length} not needed any more`
	);
	for (const text of none) console.log(`  + ${text}`);
	for (const text of extra) console.log(`  - ${text}`);
	if (process.argv[2] === 'prune' && extra.length)
		writeFileSync(
			join(root, `web/words/${name}.json`),
			`${JSON.stringify(Object.fromEntries(Object.entries(words[name]).filter(([key]) => !extra.includes(key))), null, '\t')}\n`
		);
}
