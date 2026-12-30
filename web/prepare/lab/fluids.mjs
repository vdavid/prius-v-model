/**
 * One loop's rooms, as blender/leaks.mjs finds them: `node prepare/lab/fluids.mjs <folder> <system>`. Each cube of the room, the part whose wall is
 * nearest to it, where a pump starts, and the places that the test looks for.
 */
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { SYSTEMS } from '../../../blender/leak-systems.mjs';
import { KIND } from '../../../blender/voxels.mjs';
import { run } from '../../../blender/leaks.mjs';
import { pack } from './pack.mjs';

const [, , out, id] = process.argv;
const { flow, places: named, pour } = SYSTEMS[id];
const { grid, order, lists, places, name, published } = await run(id, { cells: true });

// Without a pump, it's all that its filler reaches.
const room = order
	? order
	: (lists.get(places[pour].room) ?? [...lists.values()].sort((a, b) => b.length - a.length)[0]);
if (!room?.length) throw new Error(`${id}: no closed room`);
const cells = Int32Array.from(room).sort();
const inside = new Map();
cells.forEach((i, k) => inside.set(i, k));

// From the walls inward, so each cube belongs to the part around it.
const part = new Uint16Array(cells.length);
const line = [];
cells.forEach((i, k) => {
	for (const j of grid.next(i))
		if (!part[k] && j >= 0 && grid.kind[j] && grid.kind[j] !== KIND.PLUG && grid.part[j])
			((part[k] = grid.part[j]), line.push(k));
});
for (let k = 0; k < line.length; k++)
	for (const j of grid.next(cells[line[k]])) {
		const next = inside.get(j);
		if (next !== undefined && !part[next]) ((part[next] = part[line[k]]), line.push(next));
	}

// Runs along x with one part each: `[steps from the last run's end, length, part]`.
const runs = [];
let end = 0;
for (let k = 0; k < cells.length;) {
	let long = 1;
	while (cells[k + long] === cells[k] + long && part[k + long] === part[k]) long++;
	runs.push(cells[k] - end, long, part[k]);
	end = cells[k] + long;
	k += long;
}
const at = (cube) => inside.get(cube) ?? -1;
const from = [flow?.from ?? pour].flat().map((one) => at(places[one].cube));
const gates = (flow?.gates ?? []).map(({ at: middle, r, late }) => ({
	late: !!late,
	cubes: grid
		.ball(middle, r)
		.map(at)
		.filter((k) => k >= 0)
}));
writeFileSync(
	join(out, `fluid-${id}.pack`),
	pack(
		{
			n: grid.n,
			low: grid.low,
			h: grid.h,
			id,
			name,
			published: published?.liters,
			pumped: !!flow,
			from: from.filter((k) => k >= 0),
			gates,
			parts: grid.names,
			places: Object.keys(named)
				.map((one) => ({ name: one, cube: at(places[one].cube) }))
				.filter(({ cube }) => cube >= 0)
		},
		{ runs: Uint32Array.from(runs) }
	)
);
