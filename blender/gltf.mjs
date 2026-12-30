/** Reads a packed .glb, for the assemblies' tests: they have no packages of their own. */
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { getBounds } from '@gltf-transform/functions';
import { MeshoptDecoder } from 'meshoptimizer';
import { motions, nodesOf } from './motions.mjs';

/** `nodes` by name, `every` one of them (packing leaves some without a name), `size(name)` in millimeters (across, up, along), `bounds(name)` in meters, and `cost`: triangles and draws. */
export async function open(file) {
	await MeshoptDecoder.ready;
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
	const root = (await io.read(file)).getRoot();
	const nodes = new Map(root.listNodes().map((node) => [node.getName(), node]));
	const bounds = (name) => getBounds(nodes.get(name));
	const size = (name) => {
		const { min, max } = bounds(name);
		return min.map((low, k) => (max[k] - low) * 1000);
	};
	const drawn = root.listNodes().flatMap((node) => node.getMesh()?.listPrimitives() ?? []);
	return { nodes, every: root.listNodes(), bounds, size, cost: { triangles: drawn.reduce((sum, one) => sum + one.getIndices().getCount() / 3, 0), draws: drawn.length } };
}

/** What's wrong with the nodes that the parts list moves, in one file: a mesh of their own, a rotation at rest, or a slanted axis. */
export function badJoints(nodes) {
	const out = [];
	for (const motion of motions().values()) for (const name of nodesOf(motion)) {
		const { id, joint, axis } = motion;
		const node = nodes.get(name);
		if (!node || joint === 'flex' || joint === 'fixed') continue;
		if (node.getMesh()) out.push(`${id}: ${name} has a mesh, so packing moved its origin. Put the shape into look-${name}`);
		if (node.getRotation().some((value, k) => Math.abs(value - +(k === 3)) > 1e-6)) out.push(`${id}: ${name} is rotated at rest`);
		if (axis?.value && axis.value.filter((value) => Math.abs(value) > 1e-6).length !== 1) out.push(`${id}: its axis isn't one of the node's own`);
	}
	return out;
}
