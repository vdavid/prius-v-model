/**
 * Puts the hybrid parts into copies of our models: `node hybrid/build.mjs`, or with a model's folder name for one: `node hybrid/build.mjs intake`.
 * It reads hybrid/parts/*.json, and what fuse.py made of them, and writes private/models/<model>.glb. If there's one already, with other borrowed
 * shapes, it starts from ours again. Nodes keep their names, pivots, joints, and children: only how they look changes. Never goes into git.
 */
import { existsSync, globSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { createRequire } from 'node:module';

const top = join(import.meta.dirname, '..');
const need = createRequire(join(top, 'blender/x.js'));
const from = async (name) => import(need.resolve(name));
const { Document, NodeIO } = await from('@gltf-transform/core');
const { ALL_EXTENSIONS } = await from('@gltf-transform/extensions');
const { meshopt, prune, unpartition } = await from('@gltf-transform/functions');
const { MeshoptDecoder, MeshoptEncoder } = await from('meshoptimizer');
const { swap } = await import('../blender/swap.mjs');

/** A binary STL as points and soft normals: corners share a normal where faces meet at less than 38 degrees. */
export function readStl(file) {
	const data = readFileSync(file);
	const count = data.readUInt32LE(80);
	const points = new Float32Array(count * 9), flat = new Float64Array(count * 3), size = new Float64Array(count);
	const around = new Map(), keys = new Array(count * 3);
	for (let f = 0; f < count; f++) {
		for (let c = 0; c < 9; c++) points[f * 9 + c] = data.readFloatLE(84 + f * 50 + 12 + c * 4) / 1000;
		const [a, b, c] = [0, 3, 6].map((k) => points.subarray(f * 9 + k, f * 9 + k + 3));
		const [e, g] = [b.map((v, k) => v - a[k]), c.map((v, k) => v - a[k])];
		const n = [e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]];
		size[f] = Math.hypot(...n) || 1e-30;
		n.forEach((v, k) => (flat[f * 3 + k] = v / size[f]));
		[a, b, c].forEach((p, k) => {
			const key = [...p].map((v) => Math.round(v * 1e6)).join();
			keys[f * 3 + k] = key;
			(around.get(key) ?? around.set(key, []).get(key)).push(f);
		});
	}
	const normals = new Float32Array(count * 9);
	for (let i = 0; i < count * 3; i++) {
		const own = Math.floor(i / 3), sum = [0, 0, 0];
		for (const f of around.get(keys[i])) {
			const same = flat[own * 3] * flat[f * 3] + flat[own * 3 + 1] * flat[f * 3 + 1] + flat[own * 3 + 2] * flat[f * 3 + 2];
			if (same > 0.79) for (let k = 0; k < 3; k++) sum[k] += flat[f * 3 + k] * size[f];
		}
		const long = Math.hypot(...sum) || 1;
		sum.forEach((v, k) => (normals[i * 3 + k] = v / long));
	}
	// Equal corners become one.
	const seen = new Map(), index = new Uint32Array(count * 3), p = [], n = [];
	for (let i = 0; i < count * 3; i++) {
		const key = keys[i] + '|' + [0, 1, 2].map((k) => Math.round(normals[i * 3 + k] * 200)).join();
		if (!seen.has(key)) {
			seen.set(key, seen.size);
			for (let k = 0; k < 3; k++) { p.push(points[i * 3 + k]); n.push(normals[i * 3 + k]); }
		}
		index[i] = seen.get(key);
	}
	return { points: new Float32Array(p), normals: new Float32Array(n), index };
}

async function main() {
	const only = process.argv[2];
	const parts = join(top, 'private/imports/ai-triposg/parts');
	const models = new Map();
	for (const file of globSync(join(top, 'hybrid/parts/*.json'))) {
		const recipe = JSON.parse(readFileSync(file, 'utf8'));
		const name = basename(file, '.json');
		const pieces = globSync(join(parts, `${name}.*.stl`));
		if (!pieces.length || (only && basename(dirname(recipe.model)) !== only)) continue;
		(models.get(recipe.model) ?? models.set(recipe.model, []).get(recipe.model)).push({ name, recipe, pieces });
	}
	await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
	mkdirSync(join(top, 'private/models'), { recursive: true });
	for (const [model, all] of models) {
		const document = await io.read(join(top, model));
		const own = new Map(document.getRoot().listNodes().map((node) => [node.getName(), node]));
		const raw = new Document(), buffer = raw.createBuffer(), scene = raw.createScene(), shapes = {}, materials = new Map();
		for (const { name, recipe, pieces } of all) {
			const mesh = raw.createMesh(name);
			// fuse.py counts from the origin of `about`, along the car's axes. Packing may have put a scale on that node, so only its place counts.
			const at = own.get(recipe.about ?? recipe.nodes[0]).getWorldTranslation();
			for (const piece of pieces) {
				const material = basename(piece, '.stl').slice(name.length + 1);
				const { points, normals, index } = readStl(piece);
				for (let i = 0; i < points.length; i++) points[i] += at[i % 3];
				const accessor = (type, array) => raw.createAccessor().setType(type).setArray(array).setBuffer(buffer);
				if (!materials.has(material)) materials.set(material, raw.createMaterial(material));
				mesh.addPrimitive(raw.createPrimitive().setAttribute('POSITION', accessor('VEC3', points)).setAttribute('NORMAL', accessor('VEC3', normals)).setIndices(accessor('SCALAR', index)).setMaterial(materials.get(material)));
			}
			const node = recipe.nodes[0];
			scene.addChild(raw.createNode(node).setMesh(mesh));
			shapes[node] = { in: '', import: 'ai-triposg' };
			for (const child of own.get(node).listChildren()) if (!child.getName()) child.setMesh(null);
		}
		swap(document, raw, shapes, { 'ai-triposg': { may_share: 'unclear' } });
		document.getRoot().getAsset().generator = 'prius-v-model, with hybrid shapes: private use only';
		await document.transform(prune({ keepLeaves: true, keepExtras: true }), unpartition(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 16, quantizeNormal: 10 }));
		const out = join(top, 'private/models', basename(model));
		const there = existsSync(out);
		await io.write(out, document);
		console.log(`${out}: ${(statSync(out).size / 1e6).toFixed(2)} MB, ${all.map((one) => one.name).join(', ')}${there ? ' (replaced)' : ''}`);
	}
}
if (process.argv[1] === import.meta.filename) await main();
