/** Triangles of whole assemblies in the car's millimeters, in any pose, for tools that work without a picture. */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { follow } from './couplings.mjs';
import { Matrix4 } from './matrix.mjs';
import { motions, nodesOf, poseOf, readId } from './motions.mjs';
import { assembly } from './stills.mjs';

/** The hybrid battery's file has its origin in its own middle, on the floor. All others count in the car's axes. */
const PLACED = { 'hybrid-battery': JSON.parse(readFileSync(join(import.meta.dirname, '../frame/points.json'), 'utf8')).points.find(({ id }) => id === 'hybrid-battery-floor').at.map((v) => v / 1000) };

const KINDS = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };

/** All numbers of an accessor, as floats. */
function numbers(accessor) {
	const raw = accessor.getArray();
	if (!accessor.getNormalized()) return raw;
	const by = KINDS[accessor.getComponentType()];
	return Float32Array.from(raw, (v) => Math.max(v / by, -1));
}

function local([tx, ty, tz], [x, y, z, w], [a, b, c]) {
	return [
		(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0,
		2 * (x * y - z * w) * b, (1 - 2 * (x * x + z * z)) * b, 2 * (y * z + x * w) * b, 0,
		2 * (x * z + y * w) * c, 2 * (y * z - x * w) * c, (1 - 2 * (x * x + y * y)) * c, 0,
		tx, ty, tz, 1
	];
}

/**
 * Reads `assemblies`. `parts(joints)` gives `[{ name, material, points, index }]` of all meshes whose part's name `wants`, posed.
 * A part's name is its node's, without `look-`, and that of the node above for one without a name. Bolts of the shared library are left out,
 * unless `bolts`. `turn`: a matrix that leads from the car's meters to other axes, also in meters.
 */
export async function scene(assemblies, { wants = () => true, bolts = false, turn } = {}) {
	await MeshoptDecoder.ready;
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
	const read = async (name) => (await io.read(assembly(name).file)).getRoot();
	const roots = await Promise.all(assemblies.map(read));
	const shapes = new Map(bolts ? (await read('hardware')).listNodes().map((node) => [node.getName(), node]) : []);
	const named = (node) => (!node ? '' : node.getName() ? node.getName().replace(/^look-/, '') : named(node.getParentNode()));
	const cache = new Map();
	const meshOf = (mesh) => {
		if (!cache.has(mesh)) cache.set(mesh, mesh.listPrimitives().map((one) => ({ material: one.getMaterial()?.getName() ?? '', at: numbers(one.getAttribute('POSITION')), index: one.getIndices().getArray(), joints: one.getAttribute('JOINTS_0')?.getArray(), weights: one.getAttribute('WEIGHTS_0') && numbers(one.getAttribute('WEIGHTS_0')) })));
		return cache.get(mesh);
	};
	const all = motions();
	const nodes = roots.flatMap((root) => root.listNodes());
	/** Where the nodes without a parent of such a file stand. */
	const placed = new Map(roots.flatMap((root, k) => (PLACED[assemblies[k]] ? root.listNodes().filter((node) => !node.getParentNode()).map((node) => [node, PLACED[assemblies[k]]]) : [])));

	const poses = (joints) => {
		if (!Object.keys(joints).length) return {};
		const known = Object.entries(follow(joints)).filter(([id]) => nodesOf(all.get(readId(id).name) ?? {}).length);
		return poseOf(Object.fromEntries(known), all);
	};
	return {
		names: new Set(nodes.map((node) => node.getName()).filter(Boolean)),
		parts(joints = {}, only = wants) {
			const pose = poses(joints);
			const known = new Map();
			const world = (node) => {
				if (!node) return turn ?? Matrix4.identity;
				if (!known.has(node)) {
					const { turn: by, about = [1, 0, 0], slide = [0, 0, 0], scale = [1, 1, 1] } = pose[node.getName()] ?? {};
					const half = ((by ?? 0) * Math.PI) / 360;
					const own = local(node.getTranslation().map((v, k) => v + slide[k] + (placed.get(node)?.[k] ?? 0)), by === undefined ? node.getRotation() : [...about.map((v) => v * Math.sin(half)), Math.cos(half)], node.getScale().map((v, k) => v * scale[k]));
					known.set(node, Matrix4.multiply(world(node.getParentNode()), own));
				}
				return known.get(node);
			};
			const out = [];
			const put = (name, mesh, matrix, skin) => {
				const bones = skin && skin.listJoints().map((joint, k) => Matrix4.multiply(world(joint), Array.from(skin.getInverseBindMatrices().getElement(k, []))));
				for (const { material, at, index, joints: which, weights } of meshOf(mesh)) {
					const points = new Float64Array(at.length);
					for (let i = 0; i < at.length; i += 3) {
						let m = matrix;
						if (bones && which) {
							m = new Array(16).fill(0);
							for (let k = 0; k < 4; k++) { const w = weights[(i / 3) * 4 + k]; if (w) bones[which[(i / 3) * 4 + k]].forEach((v, e) => (m[e] += v * w)); }
						}
						for (let k = 0; k < 3; k++) points[i + k] = 1000 * (m[k] * at[i] + m[4 + k] * at[i + 1] + m[8 + k] * at[i + 2] + m[12 + k]);
					}
					out.push({ name, material, points, index });
				}
			};
			for (const node of nodes) {
				const name = named(node);
				if (!only(name)) continue;
				if (node.getMesh()) put(name, node.getMesh(), world(node), node.getSkin());
				const shape = shapes.get(node.getExtras().shape);
				shape?.traverse((one) => one.getMesh() && put(name, one.getMesh(), Matrix4.multiply(world(node), one.getWorldMatrix())));
			}
			return out;
		}
	};
}

/** A part in one piece: what's drawn in several materials counts together, since only all of them close its skin. */
export function whole(pieces) {
	const by = new Map();
	for (const { name, material, points, index } of pieces) {
		const one = by.get(name) ?? { name, materials: new Set(), points: [], index: [], count: 0 };
		one.materials.add(material);
		one.points.push(points);
		one.index.push({ index, base: one.count });
		one.count += points.length / 3;
		by.set(name, one);
	}
	return [...by.values()].map(({ name, materials, points, index }) => {
		const all = new Float64Array(points.reduce((sum, one) => sum + one.length, 0));
		let at = 0;
		for (const one of points) (all.set(one, at), (at += one.length));
		const ids = new Uint32Array(index.reduce((sum, one) => sum + one.index.length, 0));
		at = 0;
		for (const { index: one, base } of index) for (const i of one) ids[at++] = i + base;
		return { name, materials, points: all, index: ids };
	});
}
