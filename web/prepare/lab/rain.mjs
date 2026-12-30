/**
 * The walls that the lab's rain runs along: the same cubes that blender/rain.mjs tests with. `node prepare/lab/rain.mjs <folder>` writes one pack
 * per view. Three are the project's own tests as they are. The fourth is the whole car, with each door and lid once closed and once open.
 */
import { readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { solids } from '../../../blender/cross.mjs';
import { motions } from '../../../blender/motions.mjs';
import { RAIN } from '../../../blender/rain-systems.mjs';
import { opened, rain } from '../../../blender/rain.mjs';
import { Grid } from '../../../blender/voxels.mjs';
import { bits, pack } from './pack.mjs';

const out = process.argv[2];
const root = join(import.meta.dirname, '../../..');
const bare = (name) => name.replace(/^look-/, '');
const frame = (grid) => ({ n: grid.n, low: grid.low, h: grid.h });

const holes = new Map();
for (const id of ['front-door-slot', 'rear-door-slot', 'cowl', 'tailgate']) {
	const { grid, sources, holes: found } = await rain(id, { mesh: true });
	holes.set(id, found ?? []);
	// The rear door is like the front one. Only its holes are needed here.
	if (id === 'rear-door-slot') continue;
	const { out: gone, dry, pour } = RAIN[id];
	writeFileSync(
		join(out, `rain-${id}.pack`),
		pack(
			{ ...frame(grid), id, gone, dry, sky: pour === 'sky' },
			{ walls: bits(grid.kind), ...(pour !== 'sky' && { sources: Int32Array.from(sources) }) }
		)
	);
}

/** What opens, and the node that all of it hangs on. */
const LIDS = {
	fl: { joint: 'front-door-turn', node: 'front-door-left' },
	fr: { joint: 'front-door-turn', node: 'front-door-right' },
	rl: { joint: 'rear-door-turn', node: 'rear-door-left' },
	rr: { joint: 'rear-door-turn', node: 'rear-door-right' },
	hood: { joint: 'hood-turn', node: 'hood' },
	tailgate: { joint: 'tailgate-turn', node: 'tailgate' }
};
const { box, dry, voxel, narrow } = RAIN.car;
// Higher than the test's, so that the open tailgate fits. An open door stands farther out than the box goes.
const [low, high] = [box[0], [box[1][0], 2120, box[1][2]]];
const names = readdirSync(join(root, 'assemblies'), { withFileTypes: true })
	.filter(
		(one) =>
			one.isDirectory() &&
			!['details', 'hardware'].includes(one.name) &&
			readdirSync(join(root, 'assemblies', one.name)).some((file) => file.endsWith('.glb'))
	)
	.map(({ name }) => name);
const pose = Object.fromEntries(
	['front-door-turn', 'rear-door-turn', 'hood-turn', 'tailgate-turn'].map((id) => [
		id,
		motions().get(id).limits.max
	])
);
const [shut, open] = [await solids(names), await solids(names, pose)];
if (shut.length !== open.length) throw new Error('A pose has other parts than the car at rest');
const lidOf = ({ above, points }, other) => {
	const known = Object.keys(LIDS).find((id) => above.includes(LIDS[id].node));
	if (known) return known;
	if (points.every((v, k) => Math.abs(v - other.points[k]) < 0.5)) return;
	// Struts and straps follow, but hang elsewhere.
	const [x, , z] = points;
	return z > 1000 ? 'hood' : z < -1700 ? 'tailgate' : `${z > -150 ? 'f' : 'r'}${x > 0 ? 'l' : 'r'}`;
};
const lids = shut.map((one, k) => lidOf(one, open[k]));
const fill = (pieces) => {
	const grid = new Grid(low, high, voxel);
	for (const { name, points, faces } of pieces) grid.add(bare(name), points, faces);
	for (const id of narrow)
		for (const { at } of holes.get(id))
			for (const side of [1, -1]) {
				const place = [at[0] * side, at[1] + voxel, at[2]];
				if (grid.has(grid.cell(place))) opened(grid, place, voxel);
			}
	return grid;
};
const still = fill(shut.filter((_, k) => !lids[k]));
const arrays = { walls: bits(still.kind) };
for (const id of Object.keys(LIDS))
	for (const [state, pieces] of [
		['shut', shut],
		['open', open]
	]) {
		const mine = pieces.filter((_, k) => lids[k] === id);
		if (!mine.length) throw new Error(`Nothing hangs on ${LIDS[id].node}`);
		const { kind } = fill(mine);
		// Their cubes as a list of steps, since there are few.
		const list = [];
		let last = 0;
		for (let i = 0; i < kind.length; i++) if (kind[i]) (list.push(i - last), (last = i));
		arrays[`${id}-${state}`] = Uint32Array.from(list);
	}
writeFileSync(
	join(out, 'rain-car.pack'),
	pack({ ...frame(still), id: 'car', gone: RAIN.car.out, dry, sky: true, lids: LIDS }, arrays)
);
