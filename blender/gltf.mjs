/** Reads a packed .glb, for the assemblies' tests: they have no packages of their own. */
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { getBounds } from '@gltf-transform/functions';
import { MeshoptDecoder } from 'meshoptimizer';

/** `nodes` by name, `size(name)` in millimeters (across, up, along), `bounds(name)` in meters, and `cost`: triangles and draws. */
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
	return { nodes, bounds, size, cost: { triangles: drawn.reduce((sum, one) => sum + one.getIndices().getCount() / 3, 0), draws: drawn.length } };
}
