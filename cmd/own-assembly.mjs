/**
 * For `--through` of commit-own.mjs, when a whole assembly of a shared parts file is yours: reads the file as it's in HEAD from stdin, and writes it
 * with the named assemblies as they are on disk. The assemblies of others stay as they were.
 *
 *   node cmd/commit-own.mjs message.txt --through 'node cmd/own-assembly.mjs parts/body.json under-covers=parts/body.json' -- assemblies/under-covers
 */
import { readFileSync } from 'node:fs';

const [file, ...ids] = process.argv.slice(2);
const disk = readFileSync(file, 'utf8');
let head = readFileSync(0, 'utf8');
/** The text of an assembly in a file laid out by `parts fmt`: from its `    {` to its `    }`. */
const find = (text, id) => {
	const at = text.search(new RegExp(`^      "id": ${JSON.stringify(id)},`, 'm'));
	if (at < 0) return null;
	const start = text.lastIndexOf('{', at);
	return [start, text.indexOf('\n    }', at) + 6];
};
for (const id of ids) {
	const ours = find(disk, id);
	if (!ours) throw new Error(`${file} has no assembly ${id}`);
	const older = find(head, id);
	const text = disk.slice(...ours);
	head = older ? head.slice(0, older[0]) + text + head.slice(older[1]) : head.replace(/\n    \}\n  \]\n\}\s*$/, (end) => end.replace('    }', `    },\n    ${text}`));
}
if (ids.some((id) => !JSON.parse(head).assemblies.some((one) => one.id === id))) throw new Error('It went in nowhere');
process.stdout.write(head);
