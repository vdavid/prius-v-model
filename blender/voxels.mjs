/**
 * A grid of small cubes over some triangles, and how a fluid spreads through what's empty. For leaks.mjs.
 *
 * A cube is a wall when a surface crosses one of the three lines through its middle. A fluid that goes from cube to cube through
 * their faces can't pass such a wall, however thin the sheet is, and a gap has to be wider than about one cube to be seen.
 */

const WALL = 1, SOLID = 2, PLUG = 3;
export const KIND = { WALL, SOLID, PLUG };

export class Grid {
	/** `low` and `high` in mm, `h` the cube's edge. */
	constructor(low, high, h) {
		this.h = h;
		// A bit off the round numbers that parts are drawn with, so that no surface lies exactly on a row of middles.
		this.low = low.map((v, k) => v - h * [0.137, 0.211, 0.173][k]);
		this.n = low.map((v, k) => Math.max(3, Math.ceil((high[k] - v) / h) + 1));
		const [nx, ny, nz] = this.n;
		this.size = nx * ny * nz;
		if (this.size > 4e8) throw new Error(`${this.n} is too many cubes: take a bigger edge or a smaller box`);
		this.step = [1, nx, nx * ny];
		this.kind = new Uint8Array(this.size);
		this.part = new Uint16Array(this.size);
		this.names = [''];
	}

	index(x, y, z) { return x + this.n[0] * (y + this.n[1] * z); }
	cell(p) { return p.map((v, k) => Math.floor((v - this.low[k]) / this.h)); }
	has(c) { return c.every((v, k) => v >= 0 && v < this.n[k]); }
	middle(i) {
		const [nx, ny] = this.n;
		const { low, h } = this;
		return [low[0] + ((i % nx) + 0.5) * h, low[1] + ((Math.floor(i / nx) % ny) + 0.5) * h, low[2] + (Math.floor(i / (nx * ny)) + 0.5) * h];
	}
	name(name) {
		const at = this.names.indexOf(name);
		return at > 0 ? at : this.names.push(name) - 1;
	}

	/** One part's triangles: `points` in mm, `index`. `skin`: it's drawn as a thin skin, so its inside is hollow. */
	add(name, points, index, { skin = false } = {}) {
		const id = this.name(name);
		const { h, low, n, step, kind, part } = this;
		const g = new Float64Array(points.length);
		const [a0, a1] = [[1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]];
		for (let i = 0; i < points.length; i++) {
			const k = i % 3;
			// In cubes, with 0 on the first middle.
			g[i] = (points[i] - low[k]) / h - 0.5;
			if (g[i] < a0[k]) a0[k] = g[i];
			if (g[i] > a1[k]) a1[k] = g[i];
		}
		if (a0.some((v, k) => v > n[k]) || a1.some((v) => v < -1)) return;
		const from = a0.map((v) => Math.max(0, Math.floor(v)));
		const to = a1.map((v, k) => Math.min(n[k] - 1, Math.ceil(v)));
		const span = to.map((v, k) => v - from[k] + 1);
		const votes = skin ? null : new Uint8Array(span[0] * span[1] * span[2]);
		for (let w = 0; w < 3; w++) {
			const u = (w + 1) % 3, v = (w + 2) % 3;
			const rows = [];
			for (let t = 0; t < index.length; t += 3) {
				const [a, b, c] = [index[t] * 3, index[t + 1] * 3, index[t + 2] * 3];
				const au = g[a + u], av = g[a + v], bu = g[b + u], bv = g[b + v], cu = g[c + u], cv = g[c + v];
				const u0 = Math.max(0, Math.ceil(Math.min(au, bu, cu))), u1 = Math.min(n[u] - 1, Math.floor(Math.max(au, bu, cu)));
				if (u0 > u1) continue;
				const v0 = Math.max(0, Math.ceil(Math.min(av, bv, cv))), v1 = Math.min(n[v] - 1, Math.floor(Math.max(av, bv, cv)));
				if (v0 > v1) continue;
				const area = (bu - au) * (cv - av) - (bv - av) * (cu - au);
				if (!area) continue;
				for (let q = v0; q <= v1; q++) for (let p = u0; p <= u1; p++) {
					const ea = side(bu, bv, cu, cv, p, q), eb = side(cu, cv, au, av, p, q), ec = side(au, av, bu, bv, p, q);
					if (area > 0 ? ea < 0 || eb < 0 || ec < 0 : ea > 0 || eb > 0 || ec > 0) continue;
					const at = (ea * g[a + w] + eb * g[b + w] + ec * g[c + w]) / area;
					const near = Math.round(at);
					if (near >= 0 && near < n[w]) {
						const i = p * step[u] + q * step[v] + near * step[w];
						if (kind[i] !== PLUG) (kind[i] = WALL), (part[i] = id);
					}
					if (votes) rows.push([(q - from[v]) * span[u] + p - from[u], at, area > 0 ? -1 : 1]);
				}
			}
			if (!votes) continue;
			rows.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
			const s = [1, span[0], span[0] * span[1]];
			for (let k = 0, wound = 0; k < rows.length; k++) {
				if (!k || rows[k - 1][0] !== rows[k][0]) wound = 0;
				wound += rows[k][2];
				// Not 0 is metal, also when a skin was drawn inside out: then it's below 0.
				if (!wound || k + 1 === rows.length || rows[k + 1][0] !== rows[k][0]) continue;
				const row = rows[k][0], base = (row % span[u]) * s[u] + Math.floor(row / span[u]) * s[v];
				for (let z = Math.max(from[w], Math.ceil(rows[k][1])); z <= Math.min(to[w], Math.floor(rows[k + 1][1])); z++) votes[base + (z - from[w]) * s[w]]++;
			}
		}
		if (!votes) return;
		// Inside, by two of three ways to look through it.
		for (let z = 0, k = 0; z < span[2]; z++) for (let y = 0; y < span[1]; y++) {
			let i = this.index(from[0], from[1] + y, from[2] + z);
			for (let x = 0; x < span[0]; x++, k++, i++) if (votes[k] > 1 && !kind[i]) (kind[i] = SOLID), (part[i] = id);
		}
	}

	/** Every cube whose middle is within `r` mm of `p`. */
	ball(p, r) {
		const out = [];
		const [a, b] = [this.cell(p.map((v) => v - r)), this.cell(p.map((v) => v + r))];
		for (let z = Math.max(0, a[2]); z <= Math.min(this.n[2] - 1, b[2]); z++) for (let y = Math.max(0, a[1]); y <= Math.min(this.n[1] - 1, b[1]); y++) for (let x = Math.max(0, a[0]); x <= Math.min(this.n[0] - 1, b[0]); x++) {
			const i = this.index(x, y, z);
			const dx = this.low[0] + (x + 0.5) * this.h - p[0], dy = this.low[1] + (y + 0.5) * this.h - p[1], dz = this.low[2] + (z + 0.5) * this.h - p[2];
			if (dx * dx + dy * dy + dz * dz <= r * r) out.push(i);
		}
		return out;
	}
	plug(p, r, name = 'stopper') {
		const id = this.name(name);
		for (const i of this.ball(p, r)) if (!this.kind[i]) (this.kind[i] = PLUG), (this.part[i] = id);
	}

	/** The free cube nearest to `p`, up to `r` mm away. */
	free(p, r = 6) {
		let best = -1, far = Infinity;
		for (const i of this.ball(p, r)) {
			if (this.kind[i]) continue;
			const [x, y, z] = this.middle(i), d = Math.hypot(x - p[0], y - p[1], z - p[2]);
			if (d < far) (best = i), (far = d);
		}
		return best;
	}
	/** The parts whose walls are within `r` mm. */
	around(p, r) {
		const count = new Map();
		for (const i of this.ball(p, r)) if (this.part[i] && this.kind[i] !== PLUG) count.set(this.part[i], (count.get(this.part[i]) ?? 0) + 1);
		return [...count].sort((a, b) => b[1] - a[1]).map(([id]) => this.names[id]);
	}

	/** Neighbors by face, without leaving the grid. */
	*beside(i) { for (const j of this.next(i)) if (j >= 0) yield j; }
	next(i) {
		const [nx, ny, nz] = this.n, [, sy, sz] = this.step;
		const x = i % nx, y = Math.floor(i / nx) % ny, z = Math.floor(i / sz);
		return [x ? i - 1 : -1, x < nx - 1 ? i + 1 : -1, y ? i - sy : -1, y < ny - 1 ? i + sy : -1, z ? i - sz : -1, z < nz - 1 ? i + sz : -1];
	}

	/** Fills from `seeds` through free cubes, and writes `id` into `rooms`. The cubes, in the order they were reached. */
	flood(seeds, rooms, id, enter) {
		// Air, and cubes of one value, are most of the work: a look into an array is five times as fast as asking a function.
		return enter ? this.#spread(seeds, rooms, id, null, 0, enter) : this.#spread(seeds, rooms, id, this.kind, 0);
	}

	/**
	 * The same for the outside, which is most of the grid: marks all from cube 0 on, without a list. It goes over the rows forward and backward
	 * until nothing new comes. A list would jump around in memory, and took ten times as long.
	 */
	outside(rooms, id, data = this.kind, value = 0) {
		const { n: [nx, ny, nz], step: [, sy, sz], size } = this;
		if (data[0] !== value) return rooms;
		rooms[0] = id;
		for (let more = true; more; ) {
			more = false;
			for (let z = 0, i = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++, i++) if (data[i] === value && rooms[i] !== id && ((x && rooms[i - 1] === id) || (y && rooms[i - sy] === id) || (z && rooms[i - sz] === id))) (rooms[i] = id), (more = true);
			if (!more) break;
			more = false;
			for (let z = nz - 1, i = size - 1; z >= 0; z--) for (let y = ny - 1; y >= 0; y--) for (let x = nx - 1; x >= 0; x--, i--) if (data[i] === value && rooms[i] !== id && ((x < nx - 1 && rooms[i + 1] === id) || (y < ny - 1 && rooms[i + sy] === id) || (z < nz - 1 && rooms[i + sz] === id))) (rooms[i] = id), (more = true);
		}
		return rooms;
	}

	#spread(seeds, rooms, id, data, value, enter) {
		const { n: [nx, ny, nz], step: [, sy, sz] } = this;
		let list = new Int32Array(1 << 16), count = 0;
		const put = (i) => {
			if (rooms[i] === id || !(data ? data[i] === value : enter(i))) return;
			rooms[i] = id;
			if (count === list.length) { const more = new Int32Array(count * 2); more.set(list); list = more; }
			list[count++] = i;
		};
		for (const i of seeds) put(i);
		for (let k = 0; k < count; k++) {
			const i = list[k], z = (i / sz) | 0, row = ((i - z * sz) / nx) | 0, x = i - z * sz - row * nx;
			if (data) {
				if (count + 6 > list.length) { const more = new Int32Array(list.length * 2); more.set(list); list = more; }
				let j;
				if (x && rooms[(j = i - 1)] !== id && data[j] === value) (rooms[j] = id), (list[count++] = j);
				if (x < nx - 1 && rooms[(j = i + 1)] !== id && data[j] === value) (rooms[j] = id), (list[count++] = j);
				if (row && rooms[(j = i - sy)] !== id && data[j] === value) (rooms[j] = id), (list[count++] = j);
				if (row < ny - 1 && rooms[(j = i + sy)] !== id && data[j] === value) (rooms[j] = id), (list[count++] = j);
				if (z && rooms[(j = i - sz)] !== id && data[j] === value) (rooms[j] = id), (list[count++] = j);
				if (z < nz - 1 && rooms[(j = i + sz)] !== id && data[j] === value) (rooms[j] = id), (list[count++] = j);
				continue;
			}
			if (x) put(i - 1);
			if (x < nx - 1) put(i + 1);
			if (row) put(i - sy);
			if (row < ny - 1) put(i + sy);
			if (z) put(i - sz);
			if (z < nz - 1) put(i + sz);
		}
		return list.subarray(0, count);
	}


	/** How far each cube is from the next wall, in thirds of a cube, up to `most` cubes. */
	clearance(most) {
		const { n: [nx, ny, nz], step: [, sy, sz], size, kind } = this;
		const top = Math.min(255, Math.round(most * 3));
		const far = new Uint8Array(size);
		for (let i = 0; i < size; i++) far[i] = kind[i] ? 0 : top;
		// Sides cost 3, corners 4 and 5: within 8% of the true distance.
		const pass = (i, x, y, z, s) => {
			if (!far[i]) return;
			let d = far[i];
			const bx = s > 0 ? x : nx - 1 - x, by = s > 0 ? y : ny - 1 - y, bz = s > 0 ? z : nz - 1 - z;
			const ex = s > 0 ? nx - 1 - x : x, ey = s > 0 ? ny - 1 - y : y;
			if (bx) d = Math.min(d, far[i - s] + 3);
			if (by) {
				d = Math.min(d, far[i - s * sy] + 3);
				if (bx) d = Math.min(d, far[i - s * sy - s] + 4);
				if (ex) d = Math.min(d, far[i - s * sy + s] + 4);
			}
			if (bz) {
				const j = i - s * sz;
				d = Math.min(d, far[j] + 3);
				if (bx) d = Math.min(d, far[j - s] + 4);
				if (ex) d = Math.min(d, far[j + s] + 4);
				if (by) d = Math.min(d, far[j - s * sy] + 4, bx ? far[j - s * sy - s] + 5 : 255, ex ? far[j - s * sy + s] + 5 : 255);
				if (ey) d = Math.min(d, far[j + s * sy] + 4, bx ? far[j + s * sy - s] + 5 : 255, ex ? far[j + s * sy + s] + 5 : 255);
			}
			far[i] = d;
		};
		for (let z = 0, i = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++, i++) pass(i, x, y, z, 1);
		for (let z = nz - 1, i = size - 1; z >= 0; z--) for (let y = ny - 1; y >= 0; y--) for (let x = nx - 1; x >= 0; x--, i--) pass(i, x, y, z, -1);
		return far;
	}

	/** The open air: what a ball of `far`'s biggest size reaches from the grid's corner. */
	air(far) {
		const top = far[0];
		return this.outside(new Uint8Array(this.size), 1, far, top);
	}

	/**
	 * The widest way from a cube into the open air, or null when there's none. The hole is where that way is narrowest,
	 * as close to the outside as it can be: `{ at, wide (mm, give or take a cube), inside, outside }`, the last two the cubes from the hole both ways.
	 */
	escape(seed, far, open) {
		const from = this.from ??= new Int32Array(this.size);
		from.fill(-1);
		const lanes = Array.from({ length: 256 }, () => []);
		from[seed] = seed;
		lanes[far[seed]].push(seed);
		// The widest frontier cube always goes next, so the way to each cube is as wide as it can be all along.
		for (let lane = far[seed]; lane > 0; ) {
			if (!lanes[lane].length) { lane--; continue; }
			const i = lanes[lane].pop();
			if (open[i]) {
				const way = [i];
				while (from[way.at(-1)] !== way.at(-1)) way.push(from[way.at(-1)]);
				const width = way.reduce((least, j) => Math.min(least, far[j]), 255);
				// `way` starts outside.
				const hole = way.findIndex((j) => far[j] <= width);
				return { at: this.middle(way[hole]), wide: ((2 * width) / 3) * this.h, outside: way.slice(0, hole + 1).reverse(), inside: way.slice(hole) };
			}
			for (const j of this.next(i)) if (j >= 0 && from[j] < 0 && far[j]) {
				from[j] = i;
				lanes[far[j]].push(j);
				if (far[j] > lane) lane = far[j];
			}
		}
		return null;
	}

	/** The cheapest way from cube to cube through anything: what it crosses is what keeps the fluid out. `[{ part, mm }]`, in order. */
	between(a, b, rooms, margin = 50) {
		const { h, n } = this;
		const [p, q] = [this.cell(this.middle(a)), this.cell(this.middle(b))];
		const m = Math.ceil(margin / h);
		const lo = p.map((v, k) => Math.max(0, Math.min(v, q[k]) - m)), hi = p.map((v, k) => Math.min(n[k] - 1, Math.max(v, q[k]) + m));
		const span = hi.map((v, k) => v - lo[k] + 1);
		const cost = new Int32Array(span[0] * span[1] * span[2]).fill(1e9), from = new Int32Array(cost.length).fill(-1);
		const local = (c) => c[0] - lo[0] + span[0] * (c[1] - lo[1] + span[1] * (c[2] - lo[2]));
		const s = [1, span[0], span[0] * span[1]];
		const whole = (i) => this.index((i % s[1]) + lo[0], (((i / s[1]) | 0) % span[1]) + lo[1], ((i / s[2]) | 0) + lo[2]);
		const price = (i) => (this.kind[i] === PLUG ? 4 : this.kind[i] ? 2 : rooms[i] > 1 ? 0 : 5);
		const [start, end] = [local(p), local(q)];
		cost[start] = 0;
		const lanes = [[start]];
		for (let lane = 0; lane < lanes.length && cost[end] === 1e9; lane++) for (let k = 0; k < (lanes[lane]?.length ?? 0); k++) {
			const i = lanes[lane][k];
			if (cost[i] < lane) continue;
			const c = [i % s[1], ((i / s[1]) | 0) % span[1], (i / s[2]) | 0];
			for (let axis = 0; axis < 3; axis++) for (const d of [-1, 1]) {
				if (c[axis] + d < 0 || c[axis] + d >= span[axis]) continue;
				const j = i + d * s[axis], next = lane + price(whole(j));
				if (next < cost[j]) (cost[j] = next), (from[j] = i), (lanes[next] ??= []).push(j);
			}
		}
		const runs = [];
		const way = [];
		for (let i = end; i >= 0; i = from[i]) way.push(whole(i));
		for (const i of way.reverse()) {
			const part = this.kind[i] === PLUG ? 'open' : this.kind[i] ? this.names[this.part[i]] : rooms[i] > 1 ? null : 'open';
			if (!part) continue;
			const same = runs.find((run) => run.part === part);
			if (same) (same.mm += h), same.cubes.push(i);
			else runs.push({ part, mm: h, cubes: [i] });
		}
		return runs.map(({ cubes, ...run }) => ({ ...run, at: this.middle(cubes[cubes.length >> 1]).map(Math.round) }));
	}

	/** What a room holds, in liters. A wall's cubes lie half inside. */
	liters(cubes, rooms, id) {
		const seen = new Set();
		let walls = 0;
		for (const i of cubes) for (const j of this.next(i)) if (j >= 0 && rooms[j] !== id && this.kind[j] === WALL && !seen.has(j)) seen.add(j), walls++;
		return ((cubes.length + walls / 2) * this.h ** 3) / 1e6;
	}

	/** How high each cube of a room is against gravity, in mm. `down` is a unit vector. */
	heights(cubes, down) {
		const out = new Float32Array(cubes.length);
		cubes.forEach((i, k) => { const m = this.middle(i); out[k] = -(m[0] * down[0] + m[1] * down[1] + m[2] * down[2]); });
		return out;
	}

	/**
	 * What doesn't run out of a room, or what air stays in it: the cubes that a fluid can't leave toward `gate` without going up
	 * (`rising` false, after draining), or air can't without going down (`rising` true, after filling). By a flood from the gate,
	 * lowest cube first: each cube's rim is the highest place on its best way out.
	 */
	trapped(cubes, gate, down, rising = false) {
		const sign = rising ? -1 : 1;
		const high = this.heights(cubes, down);
		const at = new Map();
		let low = Infinity;
		cubes.forEach((i, k) => { at.set(i, k); low = Math.min(low, high[k] * sign); });
		const lane = (k) => Math.round((high[k] * sign - low) / this.h);
		const lanes = [], rim = new Int32Array(cubes.length).fill(-1);
		const first = at.get(gate);
		rim[first] = lane(first);
		(lanes[rim[first]] ??= []).push(first);
		for (let l = 0; l < lanes.length; l++) for (let k = 0; k < (lanes[l]?.length ?? 0); k++) for (const j of this.next(cubes[lanes[l][k]])) {
			const next = at.get(j);
			if (next === undefined || rim[next] >= 0) continue;
			rim[next] = Math.max(l, lane(next));
			(lanes[rim[next]] ??= []).push(next);
		}
		return cubes.filter((_, k) => rim[k] > lane(k) + 1);
	}

	/** A room filled from its lowest place with `share` of what it holds: the surface's height in mm along gravity, and the cubes below it. */
	level(cubes, share, down) {
		const high = this.heights(cubes, down);
		const sorted = Float32Array.from(high).sort();
		const surface = sorted[Math.min(sorted.length - 1, Math.floor(share * sorted.length))];
		return { surface, wet: cubes.filter((_, k) => high[k] < surface) };
	}
}

/**
 * On which side of the line from a to b a place is. Both triangles at an edge ask this, one of them from b to a, and rounding must give both the same
 * answer: when each finds the place just outside of itself, there's a crack in a closed skin, and a pipe "leaks" somewhere along its way.
 */
export const side = (au, av, bu, bv, p, q) => (au < bu || (au === bu && av < bv) ? (bu - au) * (q - av) - (bv - av) * (p - au) : -((au - bu) * (q - bv) - (av - bv) * (p - bu)));

/** The skin of a set of cubes as a smooth mesh, in mm: one point per cube corner that has both sides around it, moved to the middle of its cut edges. `owner`: the cube that each point belongs to. */
export function skin(grid, cubes, rounds = 3) {
	const inside = new Set(cubes);
	const { n: [nx], step: [, sy, sz] } = grid;
	const points = [], index = [], ids = new Map(), links = [], owner = [];
	let now = -1;
	const corner = (i) => {
		let id = ids.get(i);
		if (id === undefined) {
			ids.set(i, (id = points.length));
			const m = grid.middle(i);
			points.push(m.map((v) => v - grid.h / 2));
			owner.push(now);
			links.push(new Set());
		}
		return id;
	};
	const FACES = [[-1, [0, sz, sz + sy, sy]], [1, [1, 1 + sy, 1 + sy + sz, 1 + sz]], [-sy, [0, 1, 1 + sz, sz]], [sy, [sy, sy + sz, sy + sz + 1, sy + 1]], [-sz, [0, sy, sy + 1, 1]], [sz, [sz, sz + 1, sz + 1 + sy, sz + sy]]];
	for (const i of cubes) for (const [to, corners] of FACES) {
		if (inside.has(i + to)) continue;
		now = i;
		const q = corners.map((c) => corner(i + c));
		index.push(q[0], q[1], q[2], q[0], q[2], q[3]);
		q.forEach((one, k) => links[one].add(q[(k + 1) % 4]).add(q[(k + 3) % 4]));
	}
	for (let r = 0; r < rounds; r++) {
		const next = points.map((p, i) => p.map((v, k) => { let sum = 0; for (const j of links[i]) sum += points[j][k]; return v * 0.4 + (sum / links[i].size) * 0.6; }));
		next.forEach((p, i) => (points[i] = p));
	}
	return { points: Float32Array.from(points.flat()), index: Uint32Array.from(index), owner };
}
