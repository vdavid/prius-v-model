import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { badJoints, open } from '../../blender/gltf.mjs';
import { scene } from '../../blender/scene.mjs';

const read = (name) => JSON.parse(readFileSync(join(import.meta.dirname, name), 'utf8'));
const { nodes } = await open(join(import.meta.dirname, 'washer-lines.glb'));
const minus = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => a.map((v) => v / Math.hypot(...a));

test('all nodes of the parts list are there, and joints stand on their axes', () => {
	const { assemblies } = read('../../parts/wipers-and-washers.json');
	for (const { nodes: named = [] } of assemblies.flatMap(({ parts }) => parts)) for (const name of named) if (/^(washer-(hose|joint|elbow|valve|nozzle|clip|rubber)|rain-)/.test(name)) assert.ok(nodes.has(name), name);
	assert.deepEqual(badJoints(nodes), []);
});

test('hoses are as long as Toyota cuts them, where the ways allow it', () => {
	const long = Object.fromEntries(Object.entries(read('routes.json')).map(([name, one]) => [name.replace('washer-hose-', ''), one.long]));
	for (const [names, wanted, off] of [[['front-5'], 250, 75], [['front-4'], 300, 40], [['front-6'], 810, 50], [['front-7'], 250, 50], [['front-2', 'front-3'], 1360, 130], [['rear-2'], 720, 90], [['rear-3'], 2950, 90], [['rear-6'], 450, 40]]) {
		const sum = names.reduce((all, name) => all + long[name], names.length > 1 ? 105 : 0);
		assert.ok(Math.abs(sum - wanted) <= off, `${names} is ${sum} mm, and not ${wanted}`);
	}
});

/** All triangles near a place, found by cells of 20 mm. */
async function skins() {
	const cells = new Map(), key = (p) => p.map((v) => Math.floor(v / 20)).join();
	for (const { points, index } of (await scene(['washer-lines'])).parts({}, (name) => /^washer-(hose|joint|elbow|valve|nozzle)/.test(name))) for (let t = 0; t < index.length; t += 3) {
		const corners = [0, 1, 2].map((k) => { const i = index[t + k] * 3; return [points[i], points[i + 1], points[i + 2]]; });
		const lo = [0, 1, 2].map((k) => Math.floor((Math.min(...corners.map((p) => p[k])) - 6) / 20)), hi = [0, 1, 2].map((k) => Math.floor((Math.max(...corners.map((p) => p[k])) + 6) / 20));
		for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let z = lo[2]; z <= hi[2]; z++) { const at = [x, y, z].join(); cells.has(at) ? cells.get(at).push(corners) : cells.set(at, [corners]); }
	}
	return (p) => cells.get(key(p)) ?? [];
}

/** How far along from `a` toward `way` the first triangle is, up to `far`. */
function hit(near, a, way, far) {
	let first = Infinity;
	for (const [p, q, r] of near) {
		const u = minus(q, p), v = minus(r, p), h = cross(way, v), det = dot(u, h);
		if (Math.abs(det) < 1e-12) continue;
		const s = minus(a, p), l = dot(s, h) / det;
		if (l < -1e-4 || l > 1.0001) continue; // a ray along an edge mustn't slip through
		const k = cross(s, u), m = dot(way, k) / det;
		if (m < -1e-4 || l + m > 1.0001) continue;
		const t = dot(v, k) / det;
		if (t > 1e-6 && t <= far && t < first) first = t;
	}
	return first;
}

test('water can run from both pumps to all three nozzles, and nowhere out on its way', async () => {
	const near = await skins();
	for (const [name, line] of Object.entries(read('ways.json'))) {
		const last = line.length - 8;
		let shut = null, open_ = null;
		for (let i = 1; i < line.length; i++) {
			const step = minus(line[i], line[i - 1]), long = Math.hypot(...step);
			if (long < 0.01) continue;
			const way = unit(step);
			if (hit(near(line[i - 1]), line[i - 1], way, long) < Infinity) shut ??= line[i - 1];
			if (i < 5 || i > last) continue;
			const aside = unit(cross(way, Math.abs(way[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0])), up = cross(way, aside);
			for (let k = 0; k < 12; k++) { const t = (Math.PI * k) / 6 + 0.1; if (hit(near(line[i]), line[i], aside.map((v, j) => v * Math.cos(t) + up[j] * Math.sin(t)), 6) === Infinity) open_ ??= line[i]; }
		}
		assert.equal(shut, null, `the way to the ${name} is shut at ${shut}`);
		assert.equal(open_, null, `the way to the ${name} is open to one side at ${open_}`);
	}
});
