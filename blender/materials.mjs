/**
 * Materials from materials/materials.json as glTF. `node blender/materials.mjs` writes the two libraries that an app loads:
 * materials/full.glb and materials/light.glb, one small triangle per material, and repaints every assembly's .glb without Blender.
 * With a word, it prints the materials that have it in their name or use.
 */
import { globSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP, KHRMaterialsAnisotropy, KHRMaterialsClearcoat, KHRMaterialsIOR, KHRMaterialsSheen, KHRMaterialsTransmission, KHRTextureTransform } from '@gltf-transform/extensions';

const folder = join(import.meta.dirname, '../materials');
export const DATA = JSON.parse(readFileSync(join(folder, 'materials.json'), 'utf8'));

export const named = (name) => {
	const found = DATA.materials[name];
	if (!found) throw new Error(`No material named ${name} in materials/materials.json`);
	return found;
};

/** Whether the mesh has to bring its texture coordinates: where grooves run a certain way, where a texture follows a cable (`ownUv`), and on a label. dress.mjs lays all others. */
export const needsUv = (name) => name.startsWith('label:') || !!(named(name).anisotropy || named(name).ownUv);

/** Writes the entry `name` into a glTF material. The light version is plain metal and roughness, which costs least. */
export function fill(document, material, name, pictures) {
	const entry = pictures ? named(name) : { ...named(name), ...named(name).light };
	const { color, metalness, roughness, opacity = 1, twoSided = false } = entry;
	material.setName(name).setBaseColorFactor([...color, opacity]).setMetallicFactor(metalness).setRoughnessFactor(roughness).setDoubleSided(twoSided).setAlphaMode(opacity < 1 ? 'BLEND' : 'OPAQUE');
	if (!pictures) return material;
	const { clearcoat, clearcoatRoughness, anisotropy, transmission, ior, sheen, sheenRoughness = 0.6 } = entry;
	if (clearcoat) material.setExtension('KHR_materials_clearcoat', document.createExtension(KHRMaterialsClearcoat).createClearcoat().setClearcoatFactor(clearcoat).setClearcoatRoughnessFactor(clearcoatRoughness));
	// The grooves run along u, and light spreads across them.
	if (anisotropy) material.setExtension('KHR_materials_anisotropy', document.createExtension(KHRMaterialsAnisotropy).createAnisotropy().setAnisotropyStrength(anisotropy).setAnisotropyRotation(Math.PI / 2));
	if (transmission) material.setExtension('KHR_materials_transmission', document.createExtension(KHRMaterialsTransmission).createTransmission().setTransmissionFactor(transmission));
	if (ior) material.setExtension('KHR_materials_ior', document.createExtension(KHRMaterialsIOR).createIOR().setIOR(ior));
	// Short hairs catch light from the side.
	if (sheen) material.setExtension('KHR_materials_sheen', document.createExtension(KHRMaterialsSheen).createSheen().setSheenColorFactor(sheen).setSheenRoughnessFactor(sheenRoughness));
	if (entry.texture) {
		const { use, tile } = DATA.textures[entry.texture];
		const { picture, mean } = pictures[entry.texture];
		const place = document.createExtension(KHRTextureTransform).createTransform().setScale([1 / tile, 1 / tile]);
		if (use === 'normal') material.setNormalTexture(picture).setNormalScale(entry.textureStrength ?? 1).getNormalTextureInfo().setExtension('KHR_texture_transform', place);
		else material.setMetallicRoughnessTexture(picture).setRoughnessFactor(Math.min(1, roughness / mean)).getMetallicRoughnessTextureInfo().setExtension('KHR_texture_transform', place);
	}
	return material;
}

async function library(full) {
	const document = new Document();
	const buffer = document.createBuffer();
	let pictures;
	if (full) {
		const [{ withPage }, { texture }] = await Promise.all([import('./browser.mjs'), import('./textures.mjs')]);
		document.createExtension(EXTTextureWebP).setRequired(true);
		pictures = {};
		await withPage('<!doctype html><script>window.ready = true</script>', {}, async (tab) => {
			for (const name of Object.keys(DATA.textures)) {
				const { width, height, pixels, mean } = texture(name);
				const data = await tab.evaluate(async (w, h, bytes) => {
					const canvas = new OffscreenCanvas(w, h);
					canvas.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(Uint8Array.fromBase64(bytes)), w, h), 0, 0);
					return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.85 })).arrayBuffer()).toBase64();
				}, width, height, Buffer.from(pixels).toString('base64'));
				const image = Buffer.from(data, 'base64');
				console.log(`  ${name}: ${(image.length / 1024).toFixed(1)} KB`);
				pictures[name] = { mean, picture: document.createTexture(name).setMimeType('image/webp').setImage(image) };
			}
		});
	}
	// One triangle for all: a glTF reader only makes the materials that something is drawn with.
	const accessor = (type, values) => document.createAccessor().setType(type).setArray(new Float32Array(values)).setBuffer(buffer);
	const [position, normal, uv] = [accessor('VEC3', [0, 0, 0, 0.001, 0, 0, 0, 0.001, 0]), accessor('VEC3', [0, 0, 1, 0, 0, 1, 0, 0, 1]), accessor('VEC2', [0, 0, 1, 0, 0, 1])];
	const mesh = document.createMesh('materials');
	for (const name of Object.keys(DATA.materials)) {
		const one = document.createPrimitive().setAttribute('POSITION', position).setAttribute('NORMAL', normal).setMaterial(fill(document, document.createMaterial(), name, pictures));
		mesh.addPrimitive(full ? one.setAttribute('TEXCOORD_0', uv) : one);
	}
	document.createScene().addChild(document.createNode('materials').setMesh(mesh));
	const path = join(folder, full ? 'full.glb' : 'light.glb');
	await new NodeIO().registerExtensions(ALL_EXTENSIONS).write(path, document);
	console.log(`${path}: ${(statSync(path).size / 1024).toFixed(1)} KB, ${Object.keys(DATA.materials).length} materials`);
}

/** The JSON part of a .glb, and what follows it. */
export function split(file) {
	const bytes = readFileSync(file);
	const end = 20 + bytes.readUInt32LE(12);
	return { json: JSON.parse(bytes.subarray(20, end)), rest: bytes.subarray(end) };
}

/** Every assembly's file. */
export const models = () => globSync(join(folder, '../assemblies/*/*.glb')).sort();

/** The materials of a file as light.glb has them now. Its shapes and nodes stay as they are, to the byte. */
export function painted(json) {
	const now = new Map(split(join(folder, 'light.glb')).json.materials.map((one) => [one.name, one]));
	return json.materials.map((one) => now.get(one.name) ?? one);
}

function repaint(file) {
	const { json, rest } = split(file);
	const text = JSON.stringify({ ...json, materials: painted(json) });
	if (text === JSON.stringify(json)) return;
	const chunk = Buffer.from(text.padEnd(text.length + ((4 - (Buffer.byteLength(text) % 4)) % 4), ' '));
	const head = Buffer.alloc(20);
	[0x46546c67, 2, 20 + chunk.length + rest.length, chunk.length, 0x4e4f534a].forEach((value, k) => head.writeUInt32LE(value, k * 4));
	writeFileSync(file, Buffer.concat([head, chunk, rest]));
	console.log(`Repainted ${file}`);
}

if (import.meta.filename === process.argv[1]) {
	const asked = process.argv[2];
	if (asked !== undefined) {
		for (const [name, { for: use, sure }] of Object.entries(DATA.materials)) if (`${name} ${use}`.includes(asked)) console.log(`${name.padEnd(23)} ${use} (color ${sure.color}, surface ${sure.surface})`);
	} else {
		await library(true);
		await library(false);
		models().forEach(repaint);
	}
}
