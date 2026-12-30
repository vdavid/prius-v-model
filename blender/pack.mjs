/** Gives Blender's raw export its materials, by name and in their light version, and makes it small: `node pack.mjs <raw.glb> <battery.glb>`. */
import { statSync } from 'node:fs';
import { NodeIO, PropertyType } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { fill, needsUv } from './materials.mjs';

const [input, output] = process.argv.slice(2);
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const document = await io.read(input);
document.getRoot().getAsset().generator = 'prius-v-model';
for (const material of document.getRoot().listMaterials()) fill(document, material, material.getName());
// Only what a texture lies on keeps its coordinates, since they cost bytes.
for (const mesh of document.getRoot().listMeshes()) for (const one of mesh.listPrimitives()) if (!needsUv(one.getMaterial().getName())) one.setAttribute('TEXCOORD_0', null);
// Materials that happen to look the same in their light version stay apart: their names pick the full one.
const same = dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.MESH] });
await document.transform(same, weld(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 12 }));
await io.write(output, document);
console.log(`${output}: ${(statSync(output).size / 1024).toFixed(0)} KB`);
