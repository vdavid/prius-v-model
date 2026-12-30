/**
 * Commits only your own work while other agents write in the same folder: whole paths, and single entries of files that all share.
 *
 *   node cmd/commit-own.mjs message.txt --entries parts/couplings.json=brake-pedal-rod,parking-pedal-cable --entries parts/sources.json=pedal-photos \
 *       -- assemblies/pedals renders/pedals.webp parts/brakes-and-wheels.json
 *
 * `--through 'go run ./cmd/parts looks -fill-kinds -filter=parts/fuel.json,parts/doors.json'`: these files go in as they're in HEAD, after a command
 * that reads one from stdin and writes it to stdout. For a script's change to files in which others have changes too.
 *
 * A shared file goes in as it's in HEAD, plus the named entries as they are on disk: an `id` in a list, a part's `id` in a system's file (a new one goes after
 * the one named before it), or a key in an object. What others have
 * changed there stays uncommitted, and so does whatever they have staged. It works in an index of its own, and starts over when someone else
 * commits in between. Never pushes.
 */
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const args = process.argv.slice(2);
const cut = args.indexOf('--');
const paths = args.slice(cut + 1);
const message = args[0];
if (cut < 1 || !paths.length) throw new Error('Usage: node cmd/commit-own.mjs message.txt [--entries file=id,id] -- paths…');
const given = (flag) => args.slice(1, cut).flatMap((one, k, all) => (all[k - 1] === flag ? [[one.slice(0, one.lastIndexOf('=')), one.slice(one.lastIndexOf('=') + 1).split(',')]] : []));
const entries = given('--entries');
const through = given('--through').flatMap(([command, files]) => files.map((file) => [file, command]));
if (paths.some((path) => /^(\.\/)?private(\/|$)/.test(path))) throw new Error('private/ never goes into git');

const folder = mkdtempSync(join(tmpdir(), 'commit-own-'));
const git = (list, { input, own = true } = {}) => execFileSync('git', list, { encoding: 'utf8', input, maxBuffer: 1e9, env: { ...process.env, ...(own ? { GIT_INDEX_FILE: join(folder, 'index') } : {}) } }).trimEnd();

/** An entry's text on disk: from its first bracket to the one that closes it. */
function textOf(text, start) {
	let deep = 0;
	let quoted = false;
	for (let i = start; i < text.length; i++) {
		if (quoted) { if (text[i] === '\\') i++; else if (text[i] === '"') quoted = false; continue; }
		if (text[i] === '"') quoted = true;
		else if ('{['.includes(text[i])) deep++;
		else if ('}]'.includes(text[i]) && --deep === 0) return text.slice(start, i + 1);
	}
	throw new Error('An entry has no end');
}

/** HEAD's file with our entries at its end, or in place of their older selves. */
function merged(file, ids, before) {
	const disk = readFileSync(file, 'utf8');
	const list = Array.isArray(JSON.parse(disk));
	// A system's file has its parts deeper: `assemblies` > `parts`, each with its id on the line after its bracket.
	const deep = !list && Array.isArray(JSON.parse(disk).assemblies);
	let last = null;
	const find = (text, id) => {
		if (deep) { const at = text.search(new RegExp(`^        \\{\\n          "id": ${JSON.stringify(id)},`, 'm')); return at < 0 ? null : [at + 8, textOf(text, at + 8)]; }
		if (!list) { const at = text.search(new RegExp(`^  ${JSON.stringify(id)}: `, 'm')); return at < 0 ? null : [at + 2, `${JSON.stringify(id)}: ${textOf(text, text.indexOf('{', at))}`]; }
		for (const found of text.matchAll(/^  \{/gm)) { const one = textOf(text, found.index + 2); if (JSON.parse(one).id === id) return [found.index + 2, one]; }
		return null;
	};
	for (const id of ids) {
		const ours = find(disk, id);
		if (!ours) throw new Error(`${file} has no ${id}`);
		const older = find(before, id);
		if (deep && !older) {
			const above = last && find(before, last);
			if (!above) throw new Error(`${file}: ${id} is new, so name the part right before it first`);
			const end = above[0] + above[1].length;
			before = `${before.slice(0, end)},\n        ${ours[1]}${before.slice(end)}`;
			last = id;
			continue;
		}
		last = id;
		before = older ? before.slice(0, older[0]) + ours[1] + before.slice(older[0] + older[1].length) : before.trimEnd().replace(/\s*[\]}]$/, (end) => `,\n  ${ours[1]}${end}`) + '\n';
	}
	JSON.parse(before);
	return before;
}

try {
	for (let round = 0; ; round++) {
		const head = git(['rev-parse', 'HEAD']);
		git(['read-tree', head]);
		git(['add', '--', ...paths]);
		for (const [file, ids] of entries) {
			const blob = git(['hash-object', '-w', '--stdin'], { input: merged(file, ids, `${git(['show', `${head}:${file}`])}\n`) });
			git(['update-index', '--cacheinfo', `100644,${blob},${file}`]);
		}
		for (const [file, command] of through) {
			const changed = execFileSync('sh', ['-c', command], { encoding: 'utf8', input: `${git(['show', `${head}:${file}`])}\n`, maxBuffer: 1e9 });
			const blob = git(['hash-object', '-w', '--stdin'], { input: changed });
			git(['update-index', '--cacheinfo', `100644,${blob},${file}`]);
		}
		if (git(['ls-files', 'private'])) throw new Error('private/ is in the index');
		const made = git(['commit-tree', git(['write-tree']), '-p', head, '-F', message]);
		try { git(['update-ref', 'HEAD', made, head]); } catch (error) { if (round < 5) continue; throw error; }
		// The shared index still has the old versions of what we committed.
		git(['reset', '-q', '--', ...paths, ...[...entries, ...through].map(([file]) => file)], { own: false });
		console.log(git(['show', '--stat', '--format=%h %s', made]));
		break;
	}
} finally { rmSync(folder, { recursive: true }); }
