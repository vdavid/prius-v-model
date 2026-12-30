/**
 * Writes the belts' joints and couplings into the parts list, from the belts.json that each row's build leaves (seats.py, `worn`):
 *
 *   node blender/belts.mjs
 *
 * One pull moves all of a belt: the tongue's way around a body, its turn into the buckle, the lap part's bend, and what the reel gives out.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = join(import.meta.dirname, '..');
const read = (file) => JSON.parse(readFileSync(join(root, file), 'utf8'));
const write = (file, value) => writeFileSync(join(root, file), `${JSON.stringify(value, null, 2)}\n`);
const list = read('parts/interior.json');
const parts = new Map(list.assemblies.flatMap((a) => a.parts).map((p) => [p.id, p]));
let couplings = read('parts/couplings.json');
const mine = (id) => /-belt-(left|right|center)-(pull|ride|hook-ride|round|tongue|lap|chest|upper|lower|hook|spool|pawl)|-(buckle|hook)(-left|-right|-center)?(-hook)?-button/.test(id);
const axis = { value: [1, 0, 0], source: 'reasoning', basis: 'estimated', why: 'By how it is built' };
const joint = (id, node, kind, min, max, why) => ({ id, joint: kind, node, axis, limits: { min, max, unit: kind === 'slide' ? 'mm' : 'deg', source: 'reasoning', basis: 'estimated', why } });
couplings = couplings.filter(({ id }) => !mine(id));

for (const row of ['front', 'middle', 'rear']) {
	const file = `assemblies/${row === 'front' ? 'front-seats' : `${row}-row`}/belts.json`;
	if (!existsSync(join(root, file))) continue;
	const belts = read(file);
	const kind = row === 'rear' ? 'third' : row;
	for (const [name, one] of Object.entries(belts)) {
		for (const side of name.includes('-left') ? ['left', 'right'] : ['center']) {
			const n = name.replace('left', side);
			const center = side === 'center' ? '-center' : '';
			const belt = parts.get(`${kind}-belt${center}`);
			const reel = parts.get(`${kind}-belt${center}-reel`);
			const reelNode = reel.nodes.find((x) => x.endsWith('reel') && (side === 'center' || x.includes(side)));
			for (const part of [belt, reel]) part.motion = (part.motion ?? []).filter((m) => !m.id.startsWith(`${n}-`) && !m.id.startsWith(`${reelNode}-`));
			belt.motion.push(joint(`${n}-pull`, `${n}-pull`, 'slide', 0, one.far, 'From where the tongue hangs to its buckle, in the model'));
			const follow = (what, kindOf, points, why) => {
				const id = what === 'spool' ? `${reelNode}-spool-turn` : `${n}-${what}-${kindOf === 'slide' ? 'slide' : 'turn'}`;
				const values = points.map(([, v]) => v);
				(what === 'spool' ? reel : belt).motion.push(joint(id, what === 'spool' ? `${reelNode}-spool` : `${n}-${what}`, kindOf, Math.min(...values), Math.max(...values), why));
				couplings.push({ id: `${n}-${what}-by-pull`, type: 'table', why, input: `${n}-pull`, output: id, ...(side === 'right' ? { like: `${name}-${what}-by-pull` } : { points: { value: points, source: 'reasoning', basis: 'estimated', why: 'Worked out by blender/seats.py from where the belt’s ends are' } }) });
			};
			if (one.round) follow('round', 'slide', one.round, 'The hand leads the tongue around whoever sits there');
			follow('tongue', 'turn', one.tongue, 'The tongue turns to point into its buckle');
			if (one.chest) follow('chest', 'turn', one.chest, 'Its upper end turns a bit, so that it lies in front of the backrest');
			for (const end of ['upper', 'lower']) if (one[end]) follow(end, 'turn', one[end], 'The belt turns flat onto the chest');
			follow('lap', 'turn', one.lap, 'One end of the lap belt turns, so that its middle rises over the thighs');
			if (one.hook) follow('hook', 'slide', one.hook, 'The lower tongue goes into its own buckle first');
			for (const [what, { input, grid }] of Object.entries(one.rides ?? {})) {
				const from = input.replace('left', side);
				// The passenger's seat doesn't rise.
				if (!list.assemblies.some((a) => a.parts?.some((p) => p.motion?.some((m) => m.id === from)))) continue;
				const why = 'The buckle rides on the seat, so the tongue goes where the seat stands';
				const all = grid.out.flat();
				belt.motion.push(joint(`${n}-${what}-slide`, `${n}-${what}`, 'slide', Math.min(...all), Math.max(...all), why));
				couplings.push({ id: `${n}-${what}-by-seat`, type: 'grid', why, inputs: [`${n}-pull`, from], output: `${n}-${what}-slide`, points: { value: grid, source: 'reasoning', basis: 'estimated', why: 'Worked out by blender/seats.py: the seat’s own way, times how far the belt is pulled' } });
				belt.nodes = [...new Set([...belt.nodes, `${n}-${what}`])];
			}
			follow('spool', 'turn', one.spool, `The reel gives out ${Math.round(one.pays_out)} mm`);
			reel.motion.push(joint(`${reelNode}-pawl-turn`, `${reelNode}-pawl`, 'turn', 0, 14, 'It falls into the locking wheel’s teeth when the car or the belt jerks. By eye'));
			belt.nodes = [...new Set([...belt.nodes, ...['pull', one.round && 'round', 'tongue', one.chest && 'chest', one.upper && 'upper', one.lower && 'lower', one.hook && 'hook', 'lap', 'shoulder', 'low', 'end'].filter(Boolean).map((x) => `${n}-${x}`)])];
			reel.nodes = [...new Set([...reel.nodes, `${reelNode}-spool`, `${reelNode}-pawl`])];
			for (const m of [...belt.motion, ...reel.motion]) if (m.id.includes('pull')) m.limits.why += '. Then it clicks in';
		}
	}
	for (const id of [`${kind}-buckle`, `${kind}-buckle-hook`]) {
		const part = parts.get(id);
		if (!part) continue;
		part.motion = [...(part.motion ?? []).filter((m) => !m.id.includes('-button')), { ...joint(`${id}-button-press`, undefined, 'slide', 0, 6, 'By eye. A spring brings it back'), node: undefined, nodes: part.nodes.filter((n) => !n.endsWith('-button')).map((n) => `${n}-button`) }];
		part.nodes = [...new Set([...part.nodes, ...part.motion.at(-1).nodes])];
	}
}
write('parts/interior.json', list);
write('parts/couplings.json', couplings);
// In the lists' own layout.
execFileSync('go', ['run', './cmd/parts', 'fmt', 'parts/interior.json', 'parts/couplings.json'], { cwd: root });
