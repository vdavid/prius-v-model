/** Gives Blender's raw export its materials, by name and in their light version, and makes it small: `node pack.mjs <raw.glb> <battery.glb>`. */
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { NodeIO, PropertyType } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { DATA, fill, needsUv } from './materials.mjs';

function tangents(document, one) {
	const [place, normal, uv, index] = [one.getAttribute('POSITION'), one.getAttribute('NORMAL'), one.getAttribute('TEXCOORD_0'), one.getIndices()];
	const sums = Array.from({ length: place.getCount() }, () => [0, 0, 0, 0]);
	const minus = (a, b) => a.map((value, k) => value - b[k]);
	for (let i = 0; i < index.getCount(); i += 3) {
		const ids = [0, 1, 2].map((k) => index.getScalar(i + k));
		const [p, q, r] = ids.map((id) => place.getElement(id, []));
		const [s, t, u] = ids.map((id) => uv.getElement(id, []));
		const [e, f, [a, b], [c, d]] = [minus(q, p), minus(r, p), minus(t, s), minus(u, s)];
		const area = a * d - c * b;
		if (Math.abs(area) < 1e-14) continue;
		// Weighted by the triangle's size: its length grows with it, since it isn't divided by `area`.
		for (const id of ids) {
			for (let k = 0; k < 3; k++) sums[id][k] += Math.sign(area) * (e[k] * d - f[k] * b);
			sums[id][3] += area;
		}
	}
	const out = new Float32Array(sums.length * 4);
	sums.forEach(([x, y, z, side], id) => {
		const n = normal.getElement(id, []);
		const along = x * n[0] + y * n[1] + z * n[2];
		let way = [x - along * n[0], y - along * n[1], z - along * n[2]];
		let size = Math.hypot(...way);
		if (size < 1e-12) [way, size] = Math.abs(n[0]) < 0.9 ? [[0, n[2], -n[1]], Math.hypot(n[1], n[2])] : [[n[2], 0, -n[0]], Math.hypot(n[0], n[2])];
		out.set([...way.map((value) => value / size), side < 0 ? -1 : 1], id * 4);
	});
	return document.createAccessor().setType('VEC4').setArray(out).setBuffer(place.getBuffer());
}

const [input, output] = process.argv.slice(2);
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const document = await io.read(input);
document.getRoot().getAsset().generator = 'prius-v-model';
for (const material of document.getRoot().listMaterials()) fill(document, material, material.getName());
// Coordinates cost a third of a file, and dress.mjs can lay most textures by itself. Only turned metal keeps its own.
for (const mesh of document.getRoot().listMeshes()) for (const one of mesh.listPrimitives()) if (!needsUv(one.getMaterial().getName())) one.setAttribute('TEXCOORD_0', null);
// Materials that happen to look the same in their light version stay apart: their names pick the full one.
const same = dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.MESH] });
await document.transform(same, weld());
// A triangle has one direction of grooves, which shows as rays on a turned disc. One per corner, blended, makes them round.
for (const mesh of document.getRoot().listMeshes()) for (const one of mesh.listPrimitives()) if (DATA.materials[one.getMaterial().getName()].anisotropy) one.setAttribute('TANGENT', tangents(document, one));
await document.transform(meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 12 }));
await io.write(output, document);
const bytes = readFileSync(output);
console.log(`${output}: ${(bytes.length / 1024).toFixed(0)} KB, ${(gzipSync(bytes).length / 1024).toFixed(0)} zipped`);
