/**
 * Copies the curves that the builds of doors and tailgate worked out (motion.json) into the parts list: tables, and how far things go.
 *
 *   node assemblies/doors/write-motion.mjs && go run ./cmd/parts fmt parts/doors.json parts/couplings.json
 *
 * Run it after each rebuild on a changed outside. `--check` only says what's out of date.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = join(import.meta.dirname, '../..');
const read = (path) => JSON.parse(readFileSync(join(root, path), 'utf8'));
const [doors, gate, list, couplings] = ['assemblies/doors/motion.json', 'assemblies/tailgate/motion.json', 'parts/doors.json', 'parts/couplings.json'].map(read);
const stale = [];
const set = (thing, key, value, name) => {
	if (JSON.stringify(thing[key]) !== JSON.stringify(value)) stale.push(name);
	thing[key] = value;
};
const points = (id, value) => set(couplings.find((one) => one.id === id).points, 'value', value, id);
const limits = (id, ends) => {
	const motion = list.assemblies.flatMap(({ parts = [] }) => parts).flatMap((part) => part.motion ?? []).find((one) => one.id === id);
	for (const [key, value] of Object.entries(ends)) set(motion.limits, key, value, id);
};
const round = (value) => Math.round(value * 100) / 100;

for (const which of ['front', 'rear']) {
	const { travel, arm, gear, strap, fork } = doors[which];
	points(`${which}-door-lifter-arm-by-window`, arm);
	points(`${which}-door-check-strap-by-door`, strap);
	points(`${which}-door-lock-fork-by-door`, fork);
	const down = arm.at(-1)[1];
	limits(`${which}-door-window-turn`, { max: travel });
	limits(`${which}-door-lifter-arm-turn`, { min: down });
	limits(`${which}-door-lifter-cross-arm-turn`, { max: round(-2 * down) });
	limits(`${which}-door-lifter-pinion-turn`, { max: Math.round(-down * gear * 10) / 10 });
	limits(`${which}-door-check-strap-turn`, { max: strap.at(-1)[1] });
}
points('tailgate-strut-by-tailgate', gate.tube);
points('tailgate-strut-rod-by-tailgate', gate.rod);
points('tailgate-strut-lean-by-tailgate', gate.lean);
limits('tailgate-strut-lean', { min: Math.min(...gate.lean.map(([, turn]) => turn)) });
points('tailgate-lock-fork-by-tailgate', gate.fork);
limits('tailgate-turn', { max: gate.opens });
limits('tailgate-strut-turn', { max: round(Math.max(...gate.tube.map(([, turn]) => turn))) });

console.log(stale.length ? `Out of date: ${[...new Set(stale)].join(', ')}` : 'All up to date.');
if (process.argv[2] === '--check') process.exitCode = stale.length ? 1 : 0;
else if (stale.length) {
	writeFileSync(join(root, 'parts/doors.json'), JSON.stringify(list, null, 1));
	writeFileSync(join(root, 'parts/couplings.json'), JSON.stringify(couplings, null, 1));
	for (const file of ['parts/doors.json', 'parts/couplings.json']) execFileSync('go', ['run', './cmd/parts', 'fmt', file], { cwd: root });
}
