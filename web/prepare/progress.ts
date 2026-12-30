/**
 * Writes `web/progress.json`: what `go run ./cmd/parts status` counts against the catalog. That one is private and never in git, so the
 * site's build can't count by itself, and this runs where the catalog is: `pnpm progress`, after `status` changed.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import type { Snapshot } from '../src/facts.ts';
import { root, web } from './repo.ts';

// A worktree has no private/ of its own.
const common = execFileSync('git', ['rev-parse', '--path-format=absolute', '--git-common-dir'], {
	cwd: root,
	encoding: 'utf8'
});
const db = join(dirname(common.trim()), 'private/catalog.sqlite');
if (!existsSync(db)) throw new Error(`No catalog at ${db}, so there's nothing to count against`);
const status = JSON.parse(
	execFileSync('go', ['run', './cmd/parts', 'status', '-json', '-db', db], {
		cwd: root,
		encoding: 'utf8',
		maxBuffer: 1e9
	})
);
const places = status.places_of_named_parts;
const out: Snapshot = {
	date: new Date().toLocaleDateString('sv-SE'),
	named: status.named_parts.on_this_car,
	placed: {
		reason: places.own_shape_at_a_place_with_a_reason,
		unwritten: places.own_shape_with_no_word_on_its_place,
		guessed: places.own_shape_at_a_guessed_place,
		room: places.own_shape_where_there_was_room,
		shared: places.no_shape_of_their_own
	},
	systems: status.modeled.systems.map(
		(one: { id: string; on_this_car: number; modeled: number }) => ({
			id: one.id,
			named: one.on_this_car,
			modeled: one.modeled
		})
	)
};
for (const [key, value] of [['named', out.named], ...Object.entries(out.placed)])
	if (typeof value !== 'number')
		throw new Error(`\`status -json\` has no number for ${key} any more`);
writeFileSync(join(web, 'progress.json'), JSON.stringify(out, null, '\t') + '\n');
console.log(`${out.placed.reason} of ${out.named} named parts, on ${out.date}`);
