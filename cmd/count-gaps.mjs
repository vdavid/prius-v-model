/** Counts the entries of docs/gaps.md and writes the numbers into its "On this list" line: `node cmd/count-gaps.mjs`, after you took a line out. */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const file = join(import.meta.dirname, '../docs/gaps.md');
const text = readFileSync(file, 'utf8');
const entries = text.split('\n').filter((line) => line.startsWith('- **') && / · (missing|lump|loose|shape) · /.test(line));
const count = (test) => entries.filter((line) => test.test(line)).length;
const kind = (name) => count(new RegExp(` · ${name} · `));
const effort = (name) => count(new RegExp(`Effort: ${name}`));
const line = `- **On this list**: ${entries.length} entries. ${kind('missing')} lack pieces, ${kind('lump')} are lumps where the real thing is an assembly, ${kind('loose')} are held by nothing or run through a neighbor, and ${kind('shape')} have a shape that has little to do with the drawing. ${count(/Seen: (?!apart)/)} of them show without taking anything apart. ${count(/Breaks: /)} break something that works. By effort: ${effort('small')} small, ${effort('medium')} medium, ${effort('large')} large.`;
writeFileSync(file, text.replace(/^- \*\*On this list\*\*: .*$/m, line));
console.log(line);
