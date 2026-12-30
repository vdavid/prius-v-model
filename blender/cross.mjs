/**
 * What runs through what, across all assemblies and within each, also on the car's right side, and while it moves:
 *
 *   node blender/cross.mjs                                  # the engine bay, 12 V battery, steering, suspension, and front wheels, at rest
 *   node blender/cross.mjs --only cooling                   # only pairs with a part of cooling
 *   node blender/cross.mjs --with exhaust,body-shell        # these too
 *   node blender/cross.mjs --pose '{ "steering-wheel-turn": 595 }'    # with these joints, and all that follows, moved
 *   node blender/cross.mjs --all                            # also what's meant to touch, with its reason
 *   node blender/cross.mjs --ours                           # as we drew it all, without the hybrid parts
 *
 * **Hybrid parts** (docs/hybrid.md) are in, wherever private/ has them. What touches one is listed when we drew it free, and also where it's
 * meant to touch, such as a bolt in its hole, when the hybrid goes at least 1 mm deeper than what we drew.
 *
 * The brakes and wheels, and what `--with` names, are neighbors: only what they do to the others is listed.
 *
 * It ends with 1 when something overlaps that nobody explained. **Run it before you finish an assembly.** cross.py does the geometry, and says
 * what the numbers mean. What may touch: `MEANT` in a build.py for pairs within one, overlaps.json for the rest.
 */
import { spawnSync } from 'node:child_process';
import { existsSync, globSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { follow } from './couplings.mjs';
import { open } from './gltf.mjs';
import { Matrix4 } from './matrix.mjs';
import { motions, poseOf } from './motions.mjs';

const root = join(import.meta.dirname, '..');
export const BAY = ['inverter', 'cooling', 'intake', 'oil', 'bay-electrics-and-fluids', 'spark-plug-area', 'engine-core', 'transaxle'];
export const ALL = [...BAY, 'battery-12v', 'steering-and-suspension'];
/** Only looked at against the others: what they do among themselves is for their own builder's `make.sh … --clash`. */
const NEIGHBORS = ['brakes-and-wheels'];
const CORNERS = ['front-left-side', 'rear-left-side', 'front-left', 'rear-left'];

/** The hybrid battery's file has its origin in its own middle, on the floor. All others count in the car's axes. */
const PLACED = { 'hybrid-battery': JSON.parse(readFileSync(join(root, 'frame/points.json'), 'utf8')).points.find(({ id }) => id === 'hybrid-battery-floor').at };

const times = (a, b) => Array.from({ length: 16 }, (_, i) => a[i % 4] * b[(i >> 2) * 4] + a[4 + (i % 4)] * b[(i >> 2) * 4 + 1] + a[8 + (i % 4)] * b[(i >> 2) * 4 + 2] + a[12 + (i % 4)] * b[(i >> 2) * 4 + 3]);
const scaled = (x, y, z) => [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1];
const flipped = (m) => m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5]) < 0;

/** A joint's move as a matrix: turned around `about`, then along `slide` (m). */
function moved({ turn = 0, about = [1, 0, 0], slide = [0, 0, 0], scale = [1, 1, 1] }) {
	const [c, s] = [Math.cos((turn * Math.PI) / 180), Math.sin((turn * Math.PI) / 180)];
	const size = Math.hypot(...about);
	const [x, y, z] = about.map((v) => v / size);
	const t = 1 - c;
	return times([t * x * x + c, t * x * y + s * z, t * x * z - s * y, 0, t * x * y - s * z, t * y * y + c, t * y * z + s * x, 0, t * x * z + s * y, t * y * z - s * x, t * z * z + c, 0, ...slide, 1], scaled(...scale));
}

/**
 * How big a body's open ends are together, as twice their area. Each rim counts for itself: a frame around a door has two that cancel each other
 * in the sum, and taken for closed, it "holds" whatever stands in the car.
 */
function holesOf(body, points, faces, same) {
	const edges = new Map();
	for (const k of body) for (let i = 0; i < 3; i++) {
		const [a, b] = [same[faces[k + i]], same[faces[k + ((i + 1) % 3)]]];
		if (a === b) continue;
		const back = `${b},${a}`;
		if (edges.get(back) > 0) edges.set(back, edges.get(back) - 1);
		else edges.set(`${a},${b}`, (edges.get(`${a},${b}`) ?? 0) + 1);
	}
	const open = [...edges].filter(([, many]) => many > 0).map(([key]) => key.split(',').map(Number));
	const above = new Map(open.flat().map((k) => [k, k]));
	const top = (k) => { while (above.get(k) !== k) k = above.get(k); return k; };
	for (const [a, b] of open) above.set(top(a), top(b));
	const rims = new Map();
	for (const [a, b] of open) {
		const id = top(a);
		const rim = rims.get(id) ?? [0, 0, 0];
		rims.set(id, rim);
		const [u, v] = [a, b].map((k) => [0, 1, 2].map((j) => points[k * 3 + j] - points[id * 3 + j]));
		[u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]].forEach((one, j) => { rim[j] += one; });
	}
	return [...rims.values()].reduce((sum, rim) => sum + Math.hypot(...rim), 0);
}

/**
 * Turns skins that look inward around, so that rays can count them. Each body of a piece is judged by its volume. One that looks inward
 * and lies within another is an inner wall, and stays. `solid` in the result: the faces of bodies that are closed, but for ends of
 * less than a twelfth of them, such as a bolt's. An open sheet or frame has no inside.
 */
function outward(piece) {
	const { points, faces } = piece;
	const same = new Map();
	const same_ = [];
	const root = Array.from({ length: points.length / 3 }, (_, k) => {
		const key = `${Math.round(points[k * 3] * 100)},${Math.round(points[k * 3 + 1] * 100)},${Math.round(points[k * 3 + 2] * 100)}`;
		if (!same.has(key)) same.set(key, k);
		return (same_[k] = same.get(key));
	});
	const find = (k) => { while (root[k] !== k) k = root[k] = root[root[k]]; return k; };
	for (let k = 0; k < faces.length; k += 3) { root[find(faces[k])] = find(faces[k + 1]); root[find(faces[k + 1])] = find(faces[k + 2]); }
	const bodies = new Map();
	for (let k = 0; k < faces.length; k += 3) {
		const id = find(faces[k]);
		const body = bodies.get(id) ?? { volume: 0, area: 0, way: [0, 0, 0], faces: [], low: [1e9, 1e9, 1e9], high: [-1e9, -1e9, -1e9] };
		bodies.set(id, body);
		const [a, b, c] = [0, 1, 2].map((i) => [0, 1, 2].map((j) => points[faces[k + i] * 3 + j] - points[id * 3 + j]));
		body.volume += a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]);
		body.faces.push(k);
		const [u, v] = [b.map((one, j) => one - a[j]), c.map((one, j) => one - a[j])];
		const way = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
		body.area += Math.hypot(...way);
		way.forEach((one, j) => { body.way[j] += one; });
		for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) {
			const v = points[faces[k + i] * 3 + j];
			if (v < body.low[j]) body.low[j] = v;
			if (v > body.high[j]) body.high[j] = v;
		}
	}
	const all = [...bodies.values()];
	for (const one of all) if (one.volume < 0 && !all.some((other) => other !== one && Math.abs(other.volume) > -one.volume && [0, 1, 2].every((j) => other.low[j] <= one.low[j] && other.high[j] >= one.high[j]))) for (const k of one.faces) [faces[k + 1], faces[k + 2]] = [faces[k + 2], faces[k + 1]];
	piece.solid = [];
	for (const one of all) if (holesOf(one.faces, points, faces, same_) < 0.08 * one.area) for (const k of one.faces) piece.solid.push(faces[k], faces[k + 1], faces[k + 2]);
	return piece;
}

/** The hybrid parts that private/ has, by node: `{ assembly, nodes, about, files }`. Straight from what fuse.py made, so never older than that. */
function hybridsOf(names) {
	const found = new Map();
	for (const file of globSync(join(root, 'hybrid/parts/*.json'))) {
		const recipe = JSON.parse(readFileSync(file, 'utf8'));
		const files = globSync(join(root, 'private/imports/ai-triposg/parts', `${basename(file, '.json')}.*.stl`));
		const assembly = basename(dirname(recipe.model));
		if (files.length && names.includes(assembly)) found.set(recipe.nodes[0], { assembly, nodes: recipe.nodes, about: recipe.about ?? recipe.nodes[0], files });
	}
	return found;
}

/**
 * Every piece of these assemblies in the car's millimeters: `{ name, assembly, bolt, points, faces, materials: [{ name, from (in faces) }] }`. The right
 * side's names end in `@right`. With `hybrids`, those stand in (`hybrid: true`), and what we drew for them comes along as `drawn: true`.
 */
export async function solids(names, joints = {}, { hybrids = false } = {}) {
	const files = new Map();
	for (const name of names) files.set(name, await open(join(root, 'assemblies', name, readdirSync(join(root, 'assemblies', name)).find((file) => file.endsWith('.glb')))));
	const library = (await open(join(root, 'assemblies/hardware/hardware.glb'))).nodes;
	const pose = poseOf(Object.fromEntries(Object.entries(follow(joints)).filter(([id]) => motions().has(id.replace(/@right$/, '').replace(/\/.*/, '')))), motions());
	// What hangs on a node of another file goes along with it.
	const onto = new Map();
	for (const name of names) {
		const file = join(root, 'assemblies', name, 'joins.json');
		if (!existsSync(file)) continue;
		for (const [other, pairs] of Object.entries(JSON.parse(readFileSync(file, 'utf8')))) for (const [one, above] of Object.entries(pairs)) {
			// Mostly the other one hangs on this one. Doors and tailgate say it the other way around: their own node, and what of the other holds it.
			const [ours, theirs] = [files.get(name).nodes, files.get(other)?.nodes];
			const [child, holder] = theirs?.get(one) && ours.get(above) ? [theirs.get(one), ours.get(above)] : [ours.get(one), theirs?.get(above)];
			if (child && holder?.getParentNode()) onto.set(child, holder);
		}
	}
	const parent = (node) => onto.get(node) ?? node.getParentNode();
	const inverse = new Map();
	const local = (node) => {
		if (!onto.has(node)) return node.getMatrix();
		if (!inverse.has(node)) {
			// These files have no rotation or size above such a place that isn't the holder's own, so a rigid inverse will do.
			const [m, w] = [onto.get(node).getWorldMatrix(), node.getWorldMatrix()];
			const back = [m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, 0, 0, 0, 1];
			[12, 13, 14].forEach((k, i) => { back[k] = -(m[i * 4] * m[12] + m[i * 4 + 1] * m[13] + m[i * 4 + 2] * m[14]); });
			inverse.set(node, times(back, w));
		}
		return inverse.get(node);
	};
	const world = (node, right, cache) => {
		if (!node) return scaled(right ? -1 : 1, 1, 1);
		if (cache.has(node)) return cache.get(node);
		const name = node.getName();
		const by = (right && pose[`${name}@right`]) || pose[name];
		let m = times(world(parent(node), right, cache), local(node));
		if (by) m = times(m, moved(by));
		if (right && node.getExtras().same) m = times(m, scaled(1, 1, -1));
		cache.set(node, m);
		return m;
	};
	const out = [];
	const caches = [new Map(), new Map()];
	const made = hybrids ? hybridsOf(names) : new Map();
	const drawn = new Set([...made.values()].flatMap(({ nodes }) => nodes));
	const read = (mesh, place, into) => {
		for (const primitive of mesh.listPrimitives()) {
			const [at, indices, first] = [primitive.getAttribute('POSITION'), primitive.getIndices().getArray(), into.points.length / 3];
			const flip = place.flip;
			for (let k = 0; k < at.getCount(); k++) into.points.push(...place(at.getElement(k, []), primitive, k));
			(into.materials ??= []).push({ name: primitive.getMaterial()?.getName() ?? '', from: into.faces.length });
			for (let k = 0; k < indices.length; k += 3) into.faces.push(first + indices[k], first + indices[k + (flip ? 2 : 1)], first + indices[k + (flip ? 1 : 2)]);
		}
	};
	const by = (m) => Object.assign(([x, y, z]) => [0, 1, 2].map((i) => (m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i]) * 1000), { flip: flipped(m) });
	for (const [assembly, { every }] of files) for (const node of every) {
		const shape = node.getExtras().shape;
		if (!node.getMesh() && !shape) continue;
		const line = [];
		for (let one = node; one; one = parent(one)) line.push(one);
		// Packing may hang a mesh on a nameless child.
		const title = line.find((one) => one.getName()).getName();
		const side = line.map((one) => one.getExtras().side).find(Boolean);
		const corner = line.some((one) => CORNERS.includes(one.getName()));
		// One set of wheels is on the car.
		if (line.some((one) => one.getExtras().season === 'winter')) continue;
		for (const right of [false, true]) {
			if (right ? !corner || side === 'left' : corner && side === 'right') continue;
			const piece = { name: right ? `${title}@right` : title, assembly, bolt: !!shape, ...(drawn.has(title.replace(/^look-/, '')) && { drawn: true }), points: [], faces: [] };
			if (shape) {
				// As in factory/attach.mjs: a library part is the same one on both sides.
				const m = world(node, right, caches[+right]);
				const place = flipped(m) ? times(m, scaled(-1, 1, 1)) : m;
				const drawn = [];
				library.get(shape).traverse((one) => one.getMesh() && drawn.push(one));
				for (const one of drawn) read(one.getMesh(), by(times(place, one.getWorldMatrix())), piece);
			} else if (node.getSkin()) {
				const skin = node.getSkin();
				const joined = skin.listJoints().map((joint, k) => by(times(world(joint, right, caches[+right]), skin.getInverseBindMatrices().getElement(k, []))));
				read(node.getMesh(), Object.assign((p, primitive, k) => {
					const [which, share] = ['JOINTS_0', 'WEIGHTS_0'].map((name) => primitive.getAttribute(name).getElement(k, []));
					const sum = [0, 0, 0];
					share.forEach((w, j) => w && joined[which[j]](p).forEach((v, i) => { sum[i] += v * w; }));
					return sum;
				}, { flip: joined[0].flip }), piece);
			} else read(node.getMesh(), by(world(node, right, caches[+right])), piece);
			if (PLACED[assembly]) piece.points = piece.points.map((v, k) => v + PLACED[assembly][k % 3]);
			if (piece.faces.length) out.push(outward(piece));
		}
	}
	const { readStl } = made.size ? await import('../hybrid/build.mjs') : {};
	for (const [name, { assembly, about, files: pieces }] of made) {
		const node = files.get(assembly).nodes.get(name);
		// fuse.py counts from the place of `about`, along the car's axes, at rest.
		const rest = times(Matrix4.invert(node.getWorldMatrix()), [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, ...files.get(assembly).nodes.get(about).getWorldTranslation(), 1]);
		for (const right of [false, true]) {
			if (!out.some((one) => one.drawn && one.name.replace(/^look-/, '') === (right ? `${name}@right` : name))) continue;
			const place = by(times(world(node, right, caches[+right]), rest));
			const piece = { name: right ? `${name}@right` : name, assembly, bolt: false, hybrid: true, points: [], faces: [], materials: [] };
			for (const file of pieces) {
				const { points, index } = readStl(file);
				const first = piece.points.length / 3;
				piece.materials.push({ name: basename(file, '.stl').split('.').at(-1), from: piece.faces.length });
				for (let k = 0; k < points.length; k += 3) piece.points.push(...place(points.subarray(k, k + 3)));
				for (let k = 0; k < index.length; k += 3) piece.faces.push(first + index[k], first + index[k + (place.flip ? 2 : 1)], first + index[k + (place.flip ? 1 : 2)]);
			}
			if (PLACED[assembly]) piece.points = piece.points.map((v, k) => v + PLACED[assembly][k % 3]);
			out.push(outward(piece));
		}
	}
	return out;
}

/** Runs cross.py on them. Returns what it says, and its exit code. */
export async function cross(names, { neighbors = [], pose = {}, args = [], hybrids = false } = {}) {
	const folder = join(import.meta.dirname, '.out/cross');
	mkdirSync(folder, { recursive: true });
	const pieces = await solids([...names, ...neighbors], pose, { hybrids });
	const file = join(folder, `solids-${process.pid}`);
	writeFileSync(`${file}.json`, JSON.stringify(pieces.map(({ points, faces, solid, ...one }) => ({ ...one, points: points.length, faces: faces.length, solid: solid.length }))));
	writeFileSync(`${file}.bin`, Buffer.concat(pieces.flatMap(({ points, faces, solid }) => [Buffer.from(new Float32Array(points).buffer), Buffer.from(new Uint32Array(faces).buffer), Buffer.from(new Uint32Array(solid).buffer)])));
	const { stdout, stderr, status } = spawnSync(process.env.BLENDER ?? '/opt/homebrew/bin/blender', ['-b', '--factory-startup', '--python-exit-code', '1', '-P', join(import.meta.dirname, 'cross.py'), '--', file, ...args, ...(neighbors.length ? ['--neighbors', neighbors.join(',')] : [])], { encoding: 'utf8', maxBuffer: 1e8 });
	return { status, said: stdout.split('\n').filter((line) => / mm  |overlaps that|^hybrids:/.test(line)).join('\n') || stderr };
}

if (import.meta.filename === process.argv[1]) {
	const given = process.argv.slice(2);
	const after = (flag) => (given.includes(flag) ? given[given.indexOf(flag) + 1] : undefined);
	const split = (flag) => (after(flag) ?? '').split(',').filter(Boolean);
	const names = [...new Set([...ALL, ...split('--only')])];
	const { status, said } = await cross(names, { neighbors: [...NEIGHBORS, ...split('--with')].filter((name) => !names.includes(name)), pose: JSON.parse(after('--pose') ?? '{}'), hybrids: !given.includes('--ours'), args: [...(after('--only') ? ['--only', after('--only')] : []), ...(given.includes('--all') ? ['--all'] : [])] });
	console.log(said);
	process.exit(status ?? 1);
}
