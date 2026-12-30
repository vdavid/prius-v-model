/**
 * Hangs borrowed shapes on a copy of our model's nodes: `node swap.mjs <model> <raw.glb> <out.glb>`. Run by imports/build.sh.
 *
 * A node keeps its name, parent, children, place, and so its joints. Only what it looks like changes: its own mesh, or its `look-` child's,
 * goes, and a child `look-<node>` brings the borrowed one. A node that our model doesn't have yet is made, below the shape's `in` node.
 */
import { existsSync, globSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { mergeDocuments, meshopt, prune, unpartition } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { Matrix4 } from './matrix.mjs';
import { fill } from './materials.mjs';

export function swap(document, raw, shapes, records) {
	const root = document.getRoot();
	const scene = root.getDefaultScene() ?? root.listScenes()[0] ?? document.createScene();
	const own = new Map(root.listNodes().map((node) => [node.getName(), node]));
	const ours = new Map(root.listMaterials().map((one) => [one.getName(), one]));
	const from = new Map(raw.getRoot().listNodes().map((node) => [node, node.getName()]));
	const merged = mergeDocuments(document, raw);
	for (const one of root.listScenes()) if (one !== scene) one.dispose();
	for (const [before, name] of from) {
		const look = merged.get(before);
		const { in: parent, import: record, node: target = name, hides = [] } = shapes[name];
		const above = parent ? own.get(parent) : null;
		if (parent && !above) throw new Error(`${name}: our model has no node ${parent}`);
		let node = own.get(target);
		if (!node) {
			node = document.createNode(target);
			above ? above.addChild(node) : scene.addChild(node);
			own.set(target, node);
		}
		for (const one of [target, `look-${target}`, ...hides]) own.get(one)?.setMesh(null);
		// The shape is in the parent's frame, and the node may sit anywhere below the scene.
		const local = Matrix4.invert(node.getWorldMatrix());
		look.setName(`look-${target}`).setMatrix(Matrix4.multiply(local, above ? above.getWorldMatrix() : Matrix4.identity));
		look.setExtras({ borrowed: record, mayShare: records[record].may_share });
		node.addChild(look);
		for (const one of look.getMesh().listPrimitives()) {
			const material = one.getMaterial();
			one.setMaterial(ours.get(material.getName()) ?? ours.set(material.getName(), fill(document, material, material.getName())).get(material.getName()));
		}
	}
	return document;
}

if (process.argv[1] === import.meta.filename) {
	const [name, raw, out] = process.argv.slice(2);
	const top = join(import.meta.dirname, '..');
	const read = (file) => JSON.parse(readFileSync(join(top, 'imports', file), 'utf8'));
	await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
	const [base] = globSync(join(top, 'assemblies', name, '*.glb')).filter((file) => !file.endsWith('.light.glb'));
	const document = base && existsSync(base) ? await io.read(base) : new Document();
	swap(document, await io.read(raw), read('shapes.json'), read('files.json'));
	document.getRoot().getAsset().generator = 'prius-v-model, with borrowed shapes: private use only';
	await document.transform(prune({ keepLeaves: true, keepExtras: true }), unpartition(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 16, quantizeNormal: 10 }));
	await io.write(out, document);
	console.log(`${out}: ${(statSync(out).size / 1e6).toFixed(1)} MB${base ? '' : ', all borrowed: we have no model of this yet'}`);
}
