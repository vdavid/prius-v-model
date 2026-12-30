/** What leaks.mjs found, drawn: the fluid in color inside a see-through engine bay, with leaks in red and what blocks it in orange. */
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { merged } from './bay.mjs';
import { SYSTEMS } from './leak-systems.mjs';
import { out, wanted } from './leaks.mjs';
import { scene, whole as joined } from './scene.mjs';
import { stills } from './stills.mjs';

const read = (id) => JSON.parse(readFileSync(join(out, `${id}.json`), 'utf8'));

/** A room's skin, as leaks.mjs wrote it, in meters. */
export function meshOf(id, room) {
	const file = readFileSync(join(out, `${id}-${room}.mesh`));
	const all = file.buffer.slice(file.byteOffset, file.byteOffset + file.length);
	const [n, m] = new Uint32Array(all, 0, 2);
	const rest = 8 + (n + m) * 4;
	return { points: new Float32Array(all, 8, n).map((v) => v / 1000), index: new Uint32Array(all, 8 + n * 4, m), uv: rest < all.byteLength ? new Float32Array(all, rest) : null };
}

/** A ball around `at` (mm), in meters. */
export function ball(at, r, n = 14) {
	const points = [], index = [];
	for (let i = 0; i <= n; i++) for (let k = 0; k <= n; k++) {
		const [a, b] = [(Math.PI * i) / n, (2 * Math.PI * k) / n];
		points.push(...[Math.sin(a) * Math.cos(b), Math.cos(a), Math.sin(a) * Math.sin(b)].map((v, axis) => (at[axis] + v * r) / 1000));
		if (i < n && k < n) { const p = i * (n + 1) + k; index.push(p, p + 1, p + n + 2, p, p + n + 2, p + n + 1); }
	}
	return { points: Float32Array.from(points), index: Uint32Array.from(index) };
}

function normals({ points, index }) {
	const sum = new Float32Array(points.length);
	for (let t = 0; t < index.length; t += 3) {
		const [a, b, c] = [index[t] * 3, index[t + 1] * 3, index[t + 2] * 3];
		const [u, v] = [[0, 1, 2].map((k) => points[b + k] - points[a + k]), [0, 1, 2].map((k) => points[c + k] - points[a + k])];
		const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
		for (const i of [a, b, c]) for (let k = 0; k < 3; k++) sum[i + k] += n[k];
	}
	for (let i = 0; i < sum.length; i += 3) { const l = Math.hypot(sum[i], sum[i + 1], sum[i + 2]) || 1; for (let k = 0; k < 3; k++) sum[i + k] /= l; }
	return sum;
}

/** One file with the system's assemblies, its fluid (`leak-room-…`), and its leaks (`leak-spot-…`), and what's what in it. */
export async function drawn(id) {
	await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
	const system = SYSTEMS[id], report = read(id);
	const { file, root } = await merged(system.assemblies, join(out, `${id}.glb`));
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
	const whole = await io.read(file);
	// Bolts can't be faded, and only hide what's behind them. The cowl and the engine's cover would lie over everything.
	for (const node of whole.getRoot().listNodes()) { const { shape, ...rest } = node.getExtras(); if (shape) node.setExtras(rest); }
	const buffer = whole.getRoot().listBuffers()[0] ?? whole.createBuffer();
	const put = (name, mesh, material) => {
		const accessor = (type, array) => whole.createAccessor().setType(type).setArray(array).setBuffer(buffer);
		const one = whole.createPrimitive().setAttribute('POSITION', accessor('VEC3', mesh.points)).setAttribute('NORMAL', accessor('VEC3', normals(mesh))).setAttribute('TEXCOORD_0', mesh.uv ? accessor('VEC2', mesh.uv) : null).setIndices(accessor('SCALAR', mesh.index)).setMaterial(whole.createMaterial(material).setDoubleSided(true));
		whole.getRoot().listScenes()[0].addChild(whole.createNode(name).setMesh(whole.createMesh(name).addPrimitive(one)));
	};
	// The right side of what the files have on the left only.
	if (system.mirrored) for (const { name, points, index } of joined((await scene(system.assemblies, { wants: wanted(system.mirrored) })).parts())) put(`${name}@right`, { points: Float32Array.from(points, (v, k) => (k % 3 ? v : -v) / 1000), index: Uint32Array.from(index, (_, k) => index[k % 3 ? k + (k % 3 === 1 ? 1 : -1) : k]) }, 'steel-galvanized');
	const rooms = report.rooms.map(({ room }) => room);
	rooms.forEach((room) => put(`leak-room-${room}`, meshOf(id, room), 'fluid-coolant'));
	if (report.flow) put('leak-flow', meshOf(id, 'flow'), 'fluid-coolant');
	report.leaks.forEach(({ at, wide }, k) => put(`leak-spot-${k}`, ball(at, Math.max(6, wide * 0.7)), 'label-red'));
	await io.write(file, whole);
	const every = whole.getRoot().listNodes().filter((node) => node.getMesh()).map((node) => { while (!node.getName()) node = node.getParentNode(); return node.getName(); });
	const ours = wanted(system.parts), plain = (name) => name.replace(/^look-|@right$/g, '');
	const blocks = new Set(report.links.flatMap(({ by }) => by.filter(({ mm }) => mm >= 4).map(({ part }) => part)));
	const show = [...new Set(every)].filter((name) => !name.startsWith('leak-'));
	const fluids = show.filter((name) => root.listNodes().some((node) => node.getName() === name && node.getMesh()?.listPrimitives().some((one) => one.getMaterial()?.getName().startsWith('fluid-'))));
	const hide = [...fluids, ...(system.without ?? []), ...show.filter((name) => /^(look-)?(cowl|wiper|engine-cover)/.test(name))];
	return { file, system, report, rooms, hide, blocks: show.filter((name) => blocks.has(plain(name))), ours: show.filter((name) => ours(plain(name))), others: show.filter((name) => !ours(plain(name))) };
}

export async function pictures(names) {
	const shots = [];
	for (const id of names.filter((name) => SYSTEMS[name])) {
		const { file, system, report, rooms, hide, blocks, ours, others } = await drawn(id);
		const shot = {
			name: id, ...system.view, ground: false, background: '#dfe3e6', hide,
			fade: { ...Object.fromEntries(others.map((name) => [name, 0.03])), ...Object.fromEntries(ours.map((name) => [name, 0.14])), ...Object.fromEntries(blocks.map((name) => [name, 0.2])) },
			color: { ...Object.fromEntries(blocks.map((name) => [name, '#ff8a1f'])), ...Object.fromEntries(rooms.map((room) => [`leak-room-${room}`, system.color ?? '#ff3f9a'])), ...Object.fromEntries(report.leaks.map((_, k) => [`leak-spot-${k}`, '#ff0000'])) }
		};
		shots.push({ file, shot });
	}
	for (const { file, shot } of shots) await stills(file, [shot], out);
	// All systems in one picture, for git.
	if (shots.length === Object.keys(SYSTEMS).length) execFileSync('magick', ['montage', ...shots.map(({ shot }) => join(out, `${shot.name}.webp`)), '-tile', '2x', '-geometry', '880x560+4+4', join(import.meta.dirname, '../renders/leaks.webp')]);
	console.log(shots.map(({ shot }) => join(out, `${shot.name}.webp`)).join('\n'));
}
