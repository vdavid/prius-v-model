/**
 * Makes hybrid/made/<part>.glb from what fuse.py left in private/: `node hybrid/build.mjs`, or with a part's name for one. That's in meters from the
 * node's origin, along the car's axes, and goes into git. From then on, `blender/make.sh <assembly>` puts it into the model: see swap.mjs.
 */
import { globSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { createRequire } from 'node:module';

const top = join(import.meta.dirname, '..');
const need = createRequire(join(top, 'blender/x.js'));
const from = async (name) => import(need.resolve(name));
const { Document, NodeIO } = await from('@gltf-transform/core');
const { ALL_EXTENSIONS } = await from('@gltf-transform/extensions');
const { meshopt } = await from('@gltf-transform/functions');
const { MeshoptDecoder, MeshoptEncoder } = await from('meshoptimizer');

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

const part = process.argv[2];
if (process.argv[1] === import.meta.filename) {
	await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
	mkdirSync(join(top, 'hybrid/made'), { recursive: true });
	for (const file of globSync(join(top, 'hybrid/parts/*.json'))) {
		const recipe = JSON.parse(readFileSync(file, 'utf8')), name = basename(file, '.json');
		const pieces = globSync(join(top, 'private/imports/ai-triposg/parts', `${name}.*.stl`)).sort();
		if (!pieces.length || (part && part !== name)) continue;
		const document = new Document(), buffer = document.createBuffer(), mesh = document.createMesh(name);
		document.getRoot().getAsset().generator = 'prius-v-model';
		for (const piece of pieces) {
			const material = basename(piece, '.stl').slice(name.length + 1);
			if (recipe.exact?.includes(material)) continue; // the build has those itself
			const { points, normals, index } = readStl(piece);
			const accessor = (type, array) => document.createAccessor().setType(type).setArray(array).setBuffer(buffer);
			mesh.addPrimitive(document.createPrimitive().setAttribute('POSITION', accessor('VEC3', points)).setAttribute('NORMAL', accessor('VEC3', normals)).setIndices(accessor('SCALAR', index)).setMaterial(document.createMaterial(material)));
		}
		document.createScene().addChild(document.createNode(name).setMesh(mesh));
		await document.transform(meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 16, quantizeNormal: 10 }));
		const out = join(top, 'hybrid/made', `${name}.glb`);
		await io.write(out, document);
		console.log(`${out}: ${(statSync(out).size / 1024).toFixed(0)} KB. Now blender/make.sh ${basename(dirname(recipe.model))}`);
	}
}
