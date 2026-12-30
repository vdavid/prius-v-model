#!/usr/bin/env node
/**
 * Moves the models into the same tree as why/: assemblies/<assembly>/ becomes assemblies/<system>/<assembly>/, and the two libraries
 * `details` and `hardware` go to assemblies/shared/. Then it changes every path to them, in all tracked and new files.
 *
 *   node cmd/move-assemblies.mjs            # only says what it would do
 *   node cmd/move-assemblies.mjs --run      # does it, and commits nothing
 *
 * **Run it when nobody else builds**, on a tree without changes: it refuses otherwise. It stops with a list when a path is left that it
 * can't change by itself. Undo: `git reset --hard && git clean -fd assemblies assemblies-old blender/homes.mjs blender/homes.py`, right after it, and only then.
 * Afterward: `go run ./cmd/parts check`, `go test ./...`, `node --test 'assemblies/**\/*.test.mjs' 'blender/*.test.mjs'`, and
 * `blender/make.sh` on two or three assemblies. `private/` isn't in git: files there that name a model's folder are listed at the end.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, globSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { parseArgs } from 'node:util';

const { values } = parseArgs({ options: { run: { type: 'boolean' } } });
const root = resolve(import.meta.dirname, '..');
const git = (...args) => execFileSync('git', args, { cwd: root, encoding: 'utf8', maxBuffer: 1e9 });
const lines = (text) => text.split('\n').filter(Boolean);
const SELF = ['cmd/move-assemblies.mjs', 'internal/why/why.go', 'internal/why/why_test.go', 'cmd/parts/why.go'];

// ---------------------------------------------------------------- Where each one goes
const system = new Map([['details', 'shared'], ['hardware', 'shared']]);
for (const page of globSync('why/*/*.md', { cwd: root })) {
	const [, of, file] = page.split('/');
	system.set(file.slice(0, -3), of);
}
const names = globSync('assemblies/*/build.py', { cwd: root }).map((file) => file.split('/')[1]).sort();
if (!names.length) throw new Error('assemblies/ has no models right below it. Has it been moved?');
const homeless = names.filter((name) => !system.has(name));
if (homeless.length) throw new Error(`No page in why/ says which system these are in: ${homeless.join(', ')}`);
const moved = new Set(names);
/** A path in the repo after the move. */
const after = (path) => {
	const [top, name, ...rest] = path.split('/');
	return top === 'assemblies' && moved.has(name) ? ['assemblies', system.get(name), name, ...rest].join('/') : path;
};

// ---------------------------------------------------------------- What a file says after the move
const isText = (file) => /\.(py|mjs|js|go|sh|md|json|html)$/.test(file);
const flat = names.sort((a, b) => b.length - a.length).join('|');
/** `assemblies/body` as a path of its own, from the repo's root or behind `join(root, …)`. Not behind `../`, which `steps` sees to. */
const literal = new RegExp(`(?<![\\w./-]|\\.\\./)((?:prius-v-model/)?)assemblies/(${flat})(?![\\w-])`, 'g');
/** The same behind a variable: "$root/assemblies/body". */
const shell = new RegExp(`(\\$\\{?\\w+\\}?/)assemblies/(${flat})(?![\\w-])`, 'g');
const steps = /(?<![\w.])((?:\.\.\/)+[\w.@<>*{}$-][\w./@<>*{}$-]*|(?<=['"`/])\.\.(?:\/\.\.)*(?=['"`]))(?![\w/])/g;

const HOMES = {
	mjs: `/** Where a model's folder is: assemblies/<system>/<assembly>. */
import { globSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';

const top = resolve(import.meta.dirname, '../assemblies');

/** All models' folders by name, with what's in assemblies/shared. */
export const homes = () => globSync(join(top, '*/*/build.py')).map((file) => basename(dirname(file))).sort();

/** One of them. A name that doesn't exist gives a path that doesn't either, so \`existsSync\` still works. */
export const homeOf = (name) => dirname(globSync(join(top, '*', name, 'build.py'))[0] ?? join(top, 'nowhere', name, 'build.py'));
`,
	py: `"""Where a model's folder is: assemblies/<system>/<assembly>."""

import glob
import os

TOP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assemblies')


def home_of(name):
    """A name that doesn't exist gives a path that doesn't either."""
    found = glob.glob(os.path.join(TOP, '*', name, 'build.py'))
    return os.path.dirname(found[0]) if found else os.path.join(TOP, 'nowhere', name)
`,
};

function rewrite(file, text) {
	const to = after(file);
	const moves = to !== file;
	let out = text;
	// Steps up and over: ../../blender, ../body/shape.py. They're counted from the file's own folder.
	out = out.replace(steps, (all, path, at) => {
		if (all === '..' && !moves) return all;
		const line = out.slice(out.lastIndexOf('\n', at) + 1, at);
		if (/importlib|\.\.\.$/.test(line) && all === '..') return all;
		const [clean, end] = [path.replace(/\/$/, ''), path.endsWith('/') ? '/' : ''];
		const dot = /\.+$/.exec(clean)?.[0] ?? '';
		const bare = dot && !clean.endsWith('..') ? clean.slice(0, -dot.length) : clean;
		const target = relative(root, resolve(root, dirname(file), bare));
		if (target.startsWith('..')) return all;
		const now = after(target);
		if (!moves && now === target) return all;
		return (relative(join(root, dirname(to)), join(root, now)) || '.') + (dot && bare !== clean ? dot : '') + end;
	});
	out = out.replace(literal, (_, repo, name) => `${repo}assemblies/${system.get(name)}/${name}`);
	out = out.replace(shell, (_, before, name) => `${before}assemblies/${system.get(name)}/${name}`);
	out = out.replaceAll(/assemblies\/\*\/(?!\*\/)/g, 'assemblies/*/*/').replaceAll('assemblies/<assembly>', 'assemblies/<system>/<assembly>').replaceAll('assemblies/<name>', 'assemblies/<system>/<name>');
	if (moves && file.endsWith('.py')) out = out.replaceAll(/(resolve\(\)\.parents\[)(\d)\]/g, (_, a, n) => `${a}${Number(n) + 1}]`);
	if (file.endsWith('.mjs')) out = names_(file, to, scripts(out));
	if (file.endsWith('.py')) out = python(out);
	if (file.endsWith('.sh')) out = out.replaceAll(/"assemblies\/\$name\/([\w.]+)"/g, 'assemblies/*/"$name"/$1');
	if (file === 'blender/make.sh') out = out.replace('folder="$here/../assemblies/$name"', 'folder=$(echo "$here"/../assemblies/*/"$name")');
	return out;
}

/** A folder whose name is only known when it runs. */
function scripts(text) {
	return text
		.replaceAll(/readdirSync\(join\(root, 'assemblies'\), \{ withFileTypes: true \}\)/g, 'homes().map((name) => ({ name, isDirectory: () => true }))')
		.replaceAll(/\bjoin\(root, name, /g, 'join(homeOf(name), ')
		.replaceAll(/readdirSync\(join\(root, 'assemblies'\)\)/g, 'homes()')
		.replaceAll(/(?:join|resolve)\((?:root|top|import\.meta\.dirname), '(?:\.\.\/)*assemblies', ([\w.]+)\)/g, 'homeOf($1)')
		.replaceAll(/(?:join|resolve)\((?:root|top|import\.meta\.dirname), '(?:\.\.\/)*assemblies', ([\w.]+), /g, 'join(homeOf($1), ')
		.replaceAll(/join\((?:root|top|import\.meta\.dirname), `(?:\.\.\/)*assemblies\/\$\{(\w+)\}\/([^`]*)`\)/g, (_, name, rest) => `join(homeOf(${name}), ${rest.includes('${') ? `\`${rest}\`` : `'${rest}'`})`);
}

function names_(file, to, text) {
	const used = ['homeOf', 'homes'].filter((one) => new RegExp(`\\b${one}\\(`).test(text));
	if (!used.length || /homes\.mjs'/.test(text)) return text;
	const from = relative(dirname(to), 'blender/homes.mjs');
	// Only those on top: some files hold a whole page with imports of its own.
	const code = /^(?:const|let|export|function|async|class|if|for|await)\b/m.exec(text)?.index ?? text.length;
	const imports = [...text.slice(0, code).matchAll(/^import [^;]*;$/gm)];
	const last = imports.at(-1);
	const at = last ? last.index + last[0].length : 0;
	return `${text.slice(0, at)}\nimport { ${used.join(', ')} } from '${from.startsWith('.') ? from : `./${from}`}';${text.slice(at)}`;
}

function python(text) {
	let out = text.replaceAll(/os\.path\.join\(ROOT, 'assemblies', (\w+), /g, 'os.path.join(home_of($1), ');
	if (out !== text) out = out.replace(/^ROOT = .*$/m, (line) => `${line}\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nfrom homes import home_of`);
	// shape.py joins ROOT with an f-string. A path that starts at / wins in a join.
	const made = out.replaceAll(/f'assemblies\/\{(\w+)\}'/g, 'home_of($1)');
	if (made !== out) out = made.replace(/^(sys\.path\.insert\(0, os\.path\.join\((?:FOLDER|HERE), '[./]+blender'\)\))$/m, '$1\nfrom homes import home_of');
	// A build that loads a neighbor by name. It has blender/ on its path already.
	const near = out.replaceAll(/os\.path\.join\((FOLDER|HERE), '[./]+', (\w+), /g, 'os.path.join(home_of($2), ');
	if (near !== out) out = near.replace(/^(sys\.path\.insert\(0, os\.path\.join\((?:FOLDER|HERE), '[./]+blender'\)\))$/m, '$1\nfrom homes import home_of');
	return out;
}

// ---------------------------------------------------------------- Go
const files = lines(git('ls-files', '--cached', '--others', '--exclude-standard')).filter((file) => existsSync(join(root, file)));
const changes = [];
for (const file of files) {
	if (!isText(file) || SELF.includes(file)) continue;
	const text = readFileSync(join(root, file), 'utf8');
	const now = rewrite(file, text);
	if (now !== text) changes.push([file, after(file), now, text]);
}

// What still looks for a flat folder.
const LEFT = [/(?<!get\()'assemblies', (?!'shared')/, /assemblies\/\$?\{?\$?name/, /assemblies\/\$\{?\w/, /assemblies\/\*\/[^*"]/, /'\.\.', name/, /join\(root, name,/, /readdirSync\([^)]*assemblies'/];
const left = [];
for (const file of files) {
	if (!isText(file) || SELF.includes(file) || !/\.(py|mjs|js|go|sh)$/.test(file)) continue;
	const text = changes.find(([one]) => one === file)?.[2] ?? readFileSync(join(root, file), 'utf8');
	text.split('\n').forEach((line, i) => {
		if (LEFT.some((one) => one.test(line)) && !line.trim().startsWith('*') && !line.trim().startsWith('//')) left.push(`${file}:${i + 1}: ${line.trim().slice(0, 160)}`);
	});
}

for (const name of [...names].sort()) console.log(`assemblies/${name} > ${after(`assemblies/${name}`)}`);
console.log(`\n${changes.length} files change:`);
for (const [file, , now, text] of changes) {
	const old = new Set(text.split('\n'));
	console.log(`  ${file}: ${now.split('\n').filter((line) => !old.has(line)).length} lines`);
}
const outside = globSync('private/**/*.{mjs,py,sh}', { cwd: root, exclude: (name) => name === 'node_modules' }).filter((file) => new RegExp(`assemblies(/|', ')`).test(readFileSync(join(root, file), 'utf8')));
if (outside.length) console.log(`\nNot in git, so change these by hand:\n  ${outside.join('\n  ')}`);
if (left.length) {
	console.error(`\nThese still look for a flat folder. Change them by hand first, or teach this script:\n  ${left.join('\n  ')}`);
	process.exit(1);
}
if (!values.run) {
	console.log('\nNothing done. Add --run.');
	process.exit();
}
const dirty = lines(git('status', '--porcelain'));
if (dirty.length) throw new Error(`Somebody is at work here. Commit these first:\n${dirty.join('\n')}`);
// Out of the way first: some systems are called like one of their assemblies.
git('mv', 'assemblies', 'assemblies-old');
for (const name of names) {
	const to = after(`assemblies/${name}`);
	mkdirSync(join(root, dirname(to)), { recursive: true });
	git('mv', `assemblies-old/${name}`, to);
}
rmSync(join(root, 'assemblies-old'), { recursive: true, force: true });
for (const [, to, now] of changes) writeFileSync(join(root, to), now);
for (const [kind, text] of Object.entries(HOMES)) writeFileSync(join(root, `blender/homes.${kind}`), text);
const lists = globSync('parts/*.json', { cwd: root }).filter((file) => changes.some(([one]) => one === file));
if (lists.length) execFileSync('go', ['run', './cmd/parts', 'fmt', ...lists], { cwd: root, stdio: 'inherit' });
console.log('\nDone. Now run the checks named at the top of this script, and commit all of it at once.');
