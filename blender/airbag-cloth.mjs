/**
 * Draws the opened airbags with three.js, for the film and the site's drive. `T` is three, since both bring their own. All in the car's meters.
 *
 *   const bags = read(buffer)                 // assemblies/airbags/open.bin, unzipped
 *   const one = cloth(T, bags.driver)         // { mesh, set(ms since its spark) }
 *   const cover = flaps(T, node, 'driver')    // the part's cover, torn along its line: { group, set(ms) }
 *
 * How the cloth moves was worked out before, by airbags-open.mjs. Here is only what's between two of its pictures.
 */
export function read(buffer) {
	const long = new DataView(buffer).getUint32(0, true), from = 4 + long;
	const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, long)));
	const part = (Kind, [at, bytes]) => new Kind(buffer.slice(from + at, from + at + bytes));
	return Object.fromEntries(head.map(({ id, spark, times, points, moves, faces, uv, vents }) => {
		const split = part(Uint8Array, moves), many = split.length / 2, now = new Float32Array(points * 3);
		const frames = times.map((_, k) => {
			for (let axis = 0; axis < 3; axis++) for (let i = 0; i < points; i++) {
				const o = (k * 3 + axis) * points + i;
				now[i * 3 + axis] += (((split[o] | (split[many + o] << 8)) << 16) >> 16) / 1000;
			}
			return now.slice();
		});
		return [id, { id, spark, times, frames, faces: part(Uint16Array, faces), uv: Float32Array.from(part(Int16Array, uv), (v) => v / 24), vents }];
	}));
}

/**
 * Each triangle in four, by Loop's rule, which also rounds what's coarse. So the file holds few points, and the edges against the light are soft.
 * Every new point is some old ones, each with its share.
 */
function finer(points, faces, uv) {
	const mids = new Map(), around = Array.from({ length: points }, () => new Set()), list = [], out = [];
	const mid = (a, b, c) => {
		const key = a < b ? a * points + b : b * points + a;
		if (!mids.has(key)) mids.set(key, { id: points + mids.size, ends: [a, b], beside: [] });
		const one = mids.get(key);
		one.beside.push(c);
		return one.id;
	};
	for (let k = 0; k < faces.length; k += 3) {
		const [a, b, c] = faces.subarray(k, k + 3), [p, q, r] = [mid(a, b, c), mid(b, c, a), mid(c, a, b)];
		out.push(a, p, r, p, b, q, r, q, c, p, q, r);
		for (const [one, two] of [[a, b], [b, c], [c, a]]) (around[one].add(two), around[two].add(one));
	}
	around.forEach((others, k) => { const by = others.size, w = by === 3 ? 3 / 16 : 3 / (8 * by); list.push([k, 1 - by * w], ...[...others].map((one) => [one, w]), null); });
	for (const { ends, beside } of mids.values()) list.push(...(beside.length === 2 ? [...ends.map((one) => [one, 3 / 8]), ...beside.map((one) => [one, 1 / 8])] : ends.map((one) => [one, 1 / 2])), null);
	const ids = [], shares = [], from = [0];
	for (const one of list) one ? (ids.push(one[0] * 3), shares.push(one[1])) : from.push(ids.length);
	const many = from.length - 1, wide = new Float32Array(many * 2);
	for (let k = 0; k < many; k++) for (let i = from[k]; i < from[k + 1]; i++) (wide[k * 2] += uv[(ids[i] / 3) * 2] * shares[i]), (wide[k * 2 + 1] += uv[(ids[i] / 3) * 2 + 1] * shares[i]);
	return { many, faces: Uint16Array.from(out), uv: wide, lay(coarse, fine) {
		for (let k = 0; k < many; k++) {
			let [x, y, z] = [0, 0, 0];
			for (let i = from[k]; i < from[k + 1]; i++) { const [o, w] = [ids[i], shares[i]]; x += coarse[o] * w; y += coarse[o + 1] * w; z += coarse[o + 2] * w; }
			fine[k * 3] = x; fine[k * 3 + 1] = y; fine[k * 3 + 2] = z;
		}
	} };
}

/** `mirrored`: the one on the car's right. */
export function cloth(T, { times, frames, faces: coarse, uv: own, vents }, material, { mirrored = false, dark } = {}) {
	const n = frames[0].length, better = finer(n / 3, coarse, own), { many, faces, uv } = better, now = new Float32Array(n);
	const shape = new T.BufferGeometry(), at = new T.BufferAttribute(new Float32Array(many * 3), 3), sign = mirrored ? -1 : 1;
	at.setUsage(T.DynamicDrawUsage);
	shape.setAttribute('position', at);
	shape.setAttribute('normal', new T.BufferAttribute(new Float32Array(many * 3), 3).setUsage(T.DynamicDrawUsage));
	shape.setAttribute('uv', new T.BufferAttribute(uv, 2));
	shape.setIndex(new T.BufferAttribute(mirrored ? faces.map((_, k) => faces[k - (k % 3) + [0, 2, 1][k % 3]]) : faces, 1));
	const mesh = new T.Mesh(shape, material);
	mesh.frustumCulled = false;
	const disc = new T.CircleGeometry(0.02, 20), look = new T.Vector3();
	const holes = vents.map(() => { const one = new T.Mesh(disc, dark ?? new T.MeshBasicMaterial({ color: '#14161a', side: T.DoubleSide })); mesh.add(one); return one; });
	let shown = -1;
	return { mesh, last: times.at(-1), set(ms) {
		mesh.visible = ms > 0;
		const t = Math.min(Math.max(ms, 0), times.at(-1));
		if (t === shown) return false;
		shown = t;
		let k = times.findIndex((one) => one >= t);
		k = Math.max(k, 1);
		const [a, b] = [frames[k - 1], frames[k]], share = (t - times[k - 1]) / (times[k] - times[k - 1]), out = at.array;
		for (let i = 0; i < n; i += 3) {
			now[i] = (a[i] + (b[i] - a[i]) * share) * sign;
			now[i + 1] = a[i + 1] + (b[i + 1] - a[i + 1]) * share;
			now[i + 2] = a[i + 2] + (b[i + 2] - a[i + 2]) * share;
		}
		better.lay(now, out);
		at.needsUpdate = true;
		shape.computeVertexNormals();
		const turned = shape.attributes.normal.array;
		holes.forEach((one, h) => {
			const i = vents[h] * 3;
			look.set(turned[i], turned[i + 1], turned[i + 2]);
			one.position.set(out[i], out[i + 1], out[i + 2]).addScaledVector(look, 0.003);
			one.lookAt(look.add(one.position));
		});
		return true;
	}, free() { shape.dispose(); disc.dispose(); } };
}

/** Uncoated nylon: threads that cross, about one per mm in the picture. */
export function weave(T, draw) {
	const canvas = draw(64, 64), pen = canvas.getContext('2d');
	pen.fillStyle = '#f1f0ea';
	pen.fillRect(0, 0, 64, 64);
	for (let x = 0; x < 64; x += 4) for (let y = 0; y < 64; y += 4) {
		pen.fillStyle = (x + y) % 8 ? 'rgba(120,122,118,.05)' : 'rgba(255,255,255,.15)';
		pen.fillRect(x, y, 3, 3);
	}
	const texture = new T.CanvasTexture(canvas);
	texture.wrapS = texture.wrapT = T.RepeatWrapping;
	texture.colorSpace = T.SRGBColorSpace;
	texture.anisotropy = 8;
	return texture;
}

const lean = Math.atan2(196, 458), [s, c] = [Math.sin(lean), Math.cos(lean)];
/**
 * Where the covers tear, in a frame that looks out of the opening: along the car's width, then `v`, then outward, in meters from `o`. Toyota shows
 * no line, so all of them are guessed: across the middle, with a hinge above and below. Only what's within `box` turns.
 */
export const TEARS = {
	driver: { node: 'wheel-airbag', o: [0.37, 0.992, 0.436], v: [0, c, s], out: [0, s, -c], box: [[-0.078, -0.068, 0.012], [0.078, 0.072, 0.09]], tear: -0.012, most: [112, 112] },
	passenger: { node: 'dash-pad', o: [-0.4, 1.027, 0.905], v: [0, 0, 1], out: [0, 1, 0], box: [[-0.142, -0.095, 0.01], [0.142, 0.075, 0.12]], tear: -0.01, most: [48, 125] },
	knee: { node: 'knee-airbag', o: [0.3, 0.737, 0.722], v: [0, 1, 0], out: [0, 0, -1], box: [[-0.125, -0.042, 0.0], [0.125, 0.042, 0.12]], tear: 0, most: [95, 95] }
};

/** `list`: `[{ geometry, matrix, material }]`, all that's drawn of the part whose cover tears. What it gives takes the part's place. */
export function flaps(T, list, id) {
	const { o, v: up, out, box: [low, high], tear, most } = TEARS[id];
	const [origin, y, z] = [o, up, out].map((one) => new T.Vector3(...one)), x = new T.Vector3(1, 0, 0);
	const group = new T.Group(), hinges = [high[1], low[1]].map((v) => { const one = new T.Group(); one.position.copy(origin).addScaledVector(y, v).addScaledVector(z, low[2]); group.add(one); return one; });
	const made = [], normal = new T.Matrix3();
	for (const { geometry, matrix, material } of list) {
		const { position, normal: normals, uv } = geometry.attributes, index = geometry.index;
		normal.getNormalMatrix(matrix);
		const flip = matrix.determinant() < 0;
		const corner = (k) => {
			const p = new T.Vector3().fromBufferAttribute(position, k).applyMatrix4(matrix), n = normals ? new T.Vector3().fromBufferAttribute(normals, k).applyMatrix3(normal).normalize() : new T.Vector3();
			const d = p.clone().sub(origin);
			return { p, n, u: uv ? [uv.getX(k), uv.getY(k)] : [0, 0], q: [d.dot(x), d.dot(y), d.dot(z)] };
		};
		const between = (a, b, t) => ({ p: a.p.clone().lerp(b.p, t), n: a.n.clone().lerp(b.n, t).normalize(), u: a.u.map((one, k) => one + (b.u[k] - one) * t), q: a.q.map((one, k) => one + (b.q[k] - one) * t) });
		/** Both halves of a polygon: where its `axis` is below `at`, and above. */
		const split = (polygon, axis, at) => {
			const [less, more] = [[], []];
			polygon.forEach((a, k) => {
				const b = polygon[(k + 1) % polygon.length], [da, db] = [a.q[axis] - at, b.q[axis] - at];
				(da < 0 ? less : more).push(a);
				if (da < 0 !== db < 0) { const cut = between(a, b, da / (da - db)); less.push(cut); more.push(cut); }
			});
			return [less, more];
		};
		const piles = [[], [], []];
		const keep = (pile, polygon) => { for (let k = 2; k < polygon.length; k++) piles[pile].push(polygon[0], polygon[k - 1], polygon[k]); };
		const many = index ? index.count : position.count, id3 = (k) => (index ? index.getX(k) : k);
		for (let k = 0; k < many; k += 3) {
			let rest = [corner(id3(k)), corner(id3(k + (flip ? 2 : 1))), corner(id3(k + (flip ? 1 : 2)))];
			for (let axis = 0; axis < 3 && rest.length; axis++) {
				let [less, more] = split(rest, axis, low[axis]);
				keep(0, less);
				[rest, less] = split(more, axis, high[axis]);
				keep(0, less);
			}
			if (!rest.length) continue;
			const [below, above] = split(rest, 1, tear);
			keep(1, above);
			keep(2, below);
		}
		piles.forEach((pile, k) => {
			if (!pile.length) return;
			const shape = new T.BufferGeometry(), home = k ? hinges[k - 1].position : new T.Vector3();
			shape.setAttribute('position', new T.Float32BufferAttribute(pile.flatMap(({ p }) => [p.x - home.x, p.y - home.y, p.z - home.z]), 3));
			shape.setAttribute('normal', new T.Float32BufferAttribute(pile.flatMap(({ n }) => [n.x, n.y, n.z]), 3));
			if (uv) shape.setAttribute('uv', new T.Float32BufferAttribute(pile.flatMap(({ u }) => u), 2));
			// One sees a flap from behind, too.
			const look = k ? material.clone() : material;
			if (k) look.side = T.DoubleSide;
			const mesh = new T.Mesh(shape, look);
			(k ? hinges[k - 1] : group).add(mesh);
			made.push(shape);
		});
	}
	return { group, set(ms) {
		// Torn after 2 ms, wide open 7 ms later. They spring back a bit.
		const t = Math.min(Math.max((ms - 2) / 7, 0), 1), by = (1 - (1 - t) ** 2) * (1 - 0.12 * Math.min(Math.max((ms - 60) / 500, 0), 1));
		hinges.forEach((one, k) => one.quaternion.setFromAxisAngle(x, ((k ? 1 : -1) * most[k] * by * Math.PI) / 180 * turnSign(up, out)));
	}, free: () => made.forEach((one) => one.dispose()) };
}
/** Around the car's width, positive turns go from up to ahead: whether that opens a cover depends on where it looks. */
const turnSign = (up, out) => Math.sign(up[1] * out[2] - up[2] * out[1]) || 1;
