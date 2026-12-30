/**
 * Commits your files, and only your own entries of a list that others are changing too:
 *
 *     node blender/commit-own.mjs message.txt --own parts/couplings.json:third-seat- assemblies/rear-row blender/seats.py
 *
 * `--own <file>:<start>[,<start>]`: of this JSON list, only entries whose id starts so go in, on top of the last commit's. The rest stays
 * in the folder, uncommitted. It builds the commit in an index of its own, so what others have staged stays as it is. It doesn't push.
 */
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';

const root = join(import.meta.dirname, '..');
const [message, ...rest] = process.argv.slice(2);
const own = [];
const paths = [];
while (rest.length) {
	const one = rest.shift();
	if (one === '--own') {
		const [, file, starts] = rest.shift().match(/^(.+):(.+)$/);
		own.push([file, starts.split(',')]);
	} else paths.push(one);
}
if (!message || !(paths.length || own.length)) throw new Error('How to call it: see the top of this file');
const folder = mkdtempSync(join(tmpdir(), 'commit-own-'));
const git = (args, extra = {}) => execFileSync('git', args, { cwd: root, encoding: 'utf8', env: { ...process.env, GIT_INDEX_FILE: join(folder, 'index') }, ...extra }).trim();
try {
	const head = git(['rev-parse', 'HEAD']);
	git(['read-tree', head]);
	if (paths.length) git(['add', '--', ...paths]);
	for (const [file, starts] of own) {
		const mine = ({ id }) => starts.some((start) => id.startsWith(start));
		const committed = JSON.parse(git(['show', `${head}:${file}`]));
		const now = JSON.parse(readFileSync(join(root, file), 'utf8'));
		if (!Array.isArray(now)) throw new Error(`${file} isn't a list`);
		// Changed ones stay in their place, new ones go to the end, and what's gone is gone.
		const fresh = new Map(now.filter(mine).map((one) => [one.id, one]));
		const merged = committed.flatMap((one) => (mine(one) ? [fresh.get(one.id)].filter(Boolean) : [one]));
		const had = new Set(committed.map(({ id }) => id));
		merged.push(...[...fresh.values()].filter(({ id }) => !had.has(id)));
		const made = join(folder, basename(file));
		writeFileSync(made, JSON.stringify(merged));
		execFileSync('go', ['run', './cmd/parts', 'fmt', made], { cwd: root });
		git(['update-index', '--cacheinfo', `100644,${git(['hash-object', '-w', made])},${file}`]);
	}
	if (git(['ls-files', 'private'])) throw new Error('private/ is in it. Nothing was committed');
	const tree = git(['write-tree']);
	const commit = git(['commit-tree', tree, '-p', head, '-F', message]);
	// Fails when someone else has committed meanwhile. Then run it again.
	git(['update-ref', 'HEAD', commit, head]);
	const touched = git(['diff-tree', '--no-commit-id', '--name-only', '-r', commit]).split('\n');
	execFileSync('git', ['reset', '-q', '--', ...touched], { cwd: root });
	console.log(git(['show', '--stat', '--format=%h %s', commit]));
} finally {
	rmSync(folder, { recursive: true });
}
