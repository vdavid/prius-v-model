/**
 * How water runs through a grid of cubes by gravity: it falls, spreads on what it lands on, fills hollows up to their rim, and spills. For rain.mjs.
 * The grid is the leak test's (voxels.mjs), so walls and holes count the same. `y` is up, and the grid's sides are open.
 */

/** For each free cube, the height (as a row of cubes) that water has to rise to before it gets out: its own row when it runs off by itself, more in a hollow. −1: walled in on all sides. */
export function rims(grid) {
	const { n: [nx, ny, nz], step: [, sy, sz], size, kind } = grid;
	const rim = new Int16Array(size).fill(-1);
	let now = new Int32Array(1 << 20), next = new Int32Array(1 << 20), count = 0, later = 0;
	const push = (list, at, i) => { if (at === list.length) { const more = new Int32Array(at * 2); more.set(list); list = more; } list[at] = i; return list; };
	for (let level = 0; level < ny; level++) {
		[now, next] = [next, now];
		count = later;
		later = 0;
		// What went up from below may have been reached another way since.
		for (let k = 0; k < count; k++) if (rim[now[k]] < 0) rim[now[k]] = level; else now[k] = -1;
		const open = (i) => { if (rim[i] < 0 && !kind[i]) { rim[i] = level; now = push(now, count++, i); } };
		const base = level * sy;
		if (level === 0 || level === ny - 1) for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) open(base + z * sz + x);
		for (let x = 0; x < nx; x++) (open(base + x), open(base + (nz - 1) * sz + x));
		for (let z = 0; z < nz; z++) (open(base + z * sz), open(base + z * sz + nx - 1));
		for (let k = 0; k < count; k++) {
			const i = now[k];
			if (i < 0) continue;
			const x = i % nx, y = ((i / nx) | 0) % ny, z = (i / sz) | 0;
			if (x) open(i - 1);
			if (x < nx - 1) open(i + 1);
			if (z) open(i - sz);
			if (z < nz - 1) open(i + sz);
			if (y) open(i - sy);
			if (y < ny - 1 && rim[i + sy] < 0 && !kind[i + sy]) { if (y + 1 <= level) open(i + sy); else next = push(next, later++, i + sy); }
		}
	}
	return rim;
}

/** Where water gets from `sources`: `wet` cubes in the order they were reached, and `from`, the cube before each. */
export function run(grid, rim, sources) {
	const { n: [nx, ny, nz], step: [, sy, sz], size, kind } = grid;
	const from = new Int32Array(size).fill(-1);
	let list = new Int32Array(1 << 18), count = 0;
	const put = (i, by) => {
		if (from[i] >= 0 || kind[i]) return;
		from[i] = by;
		if (count === list.length) { const more = new Int32Array(count * 2); more.set(list); list = more; }
		list[count++] = i;
	};
	for (const i of sources) put(i, i);
	for (let k = 0; k < count; k++) {
		const i = list[k], x = i % nx, y = ((i / nx) | 0) % ny, z = (i / sz) | 0;
		const deep = rim[i] > y;
		if (y && !kind[i - sy]) { put(i - sy, i); if (rim[i - sy] < y) continue; }
		if (x) put(i - 1, i);
		if (x < nx - 1) put(i + 1, i);
		if (z) put(i - sz, i);
		if (z < nz - 1) put(i + sz, i);
		if (deep && y < ny - 1) put(i + sy, i);
	}
	return { wet: list.subarray(0, count), from };
}

/** Standing water: `[{ cubes, liters, deep (mm), low (the lowest place), rim (mm), over (where it spills) }]`, the biggest first. */
export function pools(grid, rim, { wet, from }, { deep = 3, liters = 0.005 } = {}) {
	const { n: [nx, ny], h, step: [, sy] } = grid;
	const row = (i) => ((i / nx) | 0) % ny;
	const seen = new Uint8Array(grid.size), out = [];
	for (const first of wet) {
		if (seen[first] || rim[first] <= row(first)) continue;
		const top = rim[first], cubes = [first];
		let low = first, over = -1;
		seen[first] = 1;
		for (let k = 0; k < cubes.length; k++) {
			if (row(cubes[k]) < row(low)) low = cubes[k];
			for (const j of grid.next(cubes[k])) {
				if (j < 0 || grid.kind[j] || from[j] < 0) continue;
				if (row(j) < top && rim[j] === top) { if (!seen[j]) (seen[j] = 1), cubes.push(j); }
				else if (over < 0 && row(j) === top && rim[j] === top) over = j;
			}
		}
		if (over >= 0) {
			// Along the surface to where it falls off.
			const surface = new Set([over]);
			for (const i of surface) { if (rim[i - sy] >= 0 && rim[i - sy] < top && !grid.kind[i - sy]) { over = i; break; } for (const j of [i - 1, i + 1, i - grid.step[2], i + grid.step[2]]) if (from[j] >= 0 && rim[j] === top && row(j) === top) surface.add(j); }
		}
		const one = { cubes, liters: (cubes.length * h ** 3) / 1e6, deep: (top - row(low)) * h, low: grid.middle(low), rim: grid.middle(low)[1] + (top - row(low)) * h, over: over < 0 ? null : grid.middle(over) };
		if (one.deep >= deep + h && one.liters >= liters) out.push(one);
	}
	return out.sort((a, b) => b.liters - a.liters);
}

/** Where wet cubes fall through a level, `y` in mm: `[{ at, size: [across, along], cubes }]`. */
export function falls(grid, { from }, y) {
	const row = grid.cell([0, y, 0])[1], [nx, , nz] = grid.n, seen = new Set(), out = [];
	for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) {
		const first = grid.index(x, row, z);
		if (from[first] < 0 || seen.has(first)) continue;
		const cubes = [first], low = [x, z], high = [x, z];
		seen.add(first);
		for (let k = 0; k < cubes.length; k++) {
			const [a, , b] = grid.cell(grid.middle(cubes[k]));
			[a, b].forEach((v, j) => { low[j] = Math.min(low[j], v); high[j] = Math.max(high[j], v); });
			// Drops a few cubes apart are one stream.
			for (let dz = -3; dz <= 3; dz++) for (let dx = -3; dx <= 3; dx++) { if (!grid.has([a + dx, row, b + dz])) continue; const j = grid.index(a + dx, row, b + dz); if (from[j] >= 0 && !seen.has(j)) (seen.add(j), cubes.push(j)); }
		}
		const [p, q] = [grid.middle(grid.index(low[0], row, low[1])), grid.middle(grid.index(high[0], row, high[1]))];
		out.push({ at: [0, 1, 2].map((k) => (p[k] + q[k]) / 2), size: [q[0] - p[0] + grid.h, q[2] - p[2] + grid.h], cubes: cubes.length });
	}
	return out.sort((a, b) => b.cubes - a.cubes);
}

/**
 * Where water drips out of a fold between two sheets, such as a door's lower edge: `[{ at, long (mm) }]`, along the fold. `skin` and `frame` are the
 * sheets' names, `axis` goes from one to the other (0 or 2), and only what's below the height `y` counts. What runs down outside of them isn't in it.
 */
export function drips(grid, { from }, { skin, frame, axis, y }) {
	const { step, n, kind, part } = grid, [one, two] = [skin, frame].map((name) => grid.names.indexOf(name)), along = 2 - axis, out = [];
	/** The first sheet that one meets from a cube. */
	const meets = (i, way) => { for (let k = 0, room = way > 0 ? n[axis] - 1 - grid.cell(grid.middle(i))[axis] : grid.cell(grid.middle(i))[axis]; k < room; k++) { i += way * step[axis]; if (kind[i] && (part[i] === one || part[i] === two)) return part[i]; } return -1; };
	const within = (i) => { const ends = [meets(i, 1), meets(i, -1)]; return ends.includes(one) && ends.includes(two); };
	const places = [];
	for (let a = 0; a < n[along]; a++) {
		let found = -1;
		for (let row = 1; row < Math.min(n[1] - 1, grid.cell([0, y, 0])[1]) && found < 0; row++) for (let b = 0; b < n[axis] && found < 0; b++) {
			const i = a * step[along] + row * step[1] + b * step[axis];
			if (from[i] >= 0 && from[i + step[1]] >= 0 && !within(i) && within(i + step[1])) found = i;
		}
		if (found >= 0) places.push([a, found]);
	}
	for (const [a, i] of places) { const last = out.at(-1); if (last && a - last.end <= 3) last.end = a; else out.push({ start: a, end: a, cube: i }); }
	return out.map(({ start, end, cube }) => ({ at: grid.middle(cube).map((v, k) => (k === along ? v + ((end - start) / 2) * grid.h : v)), long: (end - start + 1) * grid.h }));
}

/** The way back from a wet cube to where its water came from, and its narrowest place: `{ at, wide (mm), way }`. */
export function trace(grid, { from }, end, most = 12) {
	const way = [end];
	while (from[way.at(-1)] !== way.at(-1)) way.push(from[way.at(-1)]);
	let best = { wide: Infinity };
	for (const i of way) {
		// A sheet of water needs its smallest free height or width: the shortest of the three straight lines through the cube.
		const wide = grid.step.reduce((least, s) => { let sum = 1; for (const d of [s, -s]) for (let k = 1; k <= most && !grid.kind[i + d * k]; k++) sum++; return Math.min(least, sum); }, Infinity) * grid.h;
		if (wide < best.wide) best = { wide, cube: i };
	}
	return { at: grid.middle(best.cube), wide: best.wide, cube: best.cube, way: way.reverse() };
}
