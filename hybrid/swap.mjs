/**
 * Puts the hybrid parts into a model while pack.mjs packs it, so every build has them: what's in hybrid/made/ takes the place of what the build
 * drew. A node keeps its name, pivot, joints, and children, and those of our materials that the recipe calls `exact`. What the build drew goes to
 * blender/.out/drawn/<assembly>.glb, at its real pivot: fuse.py starts from it, and cross.mjs measures against it. Packing moves the origin of a node
 * that has a mesh of its own, so never take a place from the packed model.
 */
import { existsSync, globSync, mkdirSync, readFileSync, rmSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { Matrix4 } from '../blender/matrix.mjs';

const root = join(import.meta.dirname, '..');

/** Recipes by part, for one assembly. `made` is where its shape is, once there is one. */
export const recipesOf = (assembly) => new Map(globSync(join(root, 'hybrid/parts/*.json')).map((file) => [basename(file, '.json'), JSON.parse(readFileSync(file, 'utf8'))]).filter(([, one]) => basename(dirname(one.model)) === assembly).map(([part, one]) => [part, { ...one, made: join(root, 'hybrid/made', `${part}.glb`) }]));

export const drawnFile = (assembly) => join(root, 'blender/.out/drawn', `${assembly}.glb`);

/** A primitive's points, normals, and corners, moved by a matrix, as a new primitive in `document`. */
function moved(one, m, document, material) {
	const buffer = document.getRoot().listBuffers()[0] ?? document.createBuffer();
	const [points, normals] = [one.getAttribute('POSITION'), one.getAttribute('NORMAL')];
	const [p, n] = [new Float32Array(points.getCount() * 3), new Float32Array(points.getCount() * 3)];
	for (let i = 0, v = [], w = []; i < points.getCount(); i++) {
		points.getElement(i, v);
		normals.getElement(i, w);
		const turned = [0, 1, 2].map((k) => m[k] * w[0] + m[4 + k] * w[1] + m[8 + k] * w[2]);
		const long = Math.hypot(...turned) || 1;
		for (let k = 0; k < 3; k++) {
			p[i * 3 + k] = m[k] * v[0] + m[4 + k] * v[1] + m[8 + k] * v[2] + m[12 + k];
			n[i * 3 + k] = turned[k] / long;
		}
	}
	const accessor = (type, array) => document.createAccessor().setType(type).setArray(array).setBuffer(buffer);
	return document.createPrimitive().setAttribute('POSITION', accessor('VEC3', p)).setAttribute('NORMAL', accessor('VEC3', n)).setIndices(accessor('SCALAR', Uint32Array.from(one.getIndices().getArray()))).setMaterial(material);
}

/** A node's place and axes in the car, without its size. */
function rigid(node) {
	const m = node.getWorldMatrix();
	return [0, 4, 8].flatMap((k) => { const long = Math.hypot(...m.slice(k, k + 3)); return [...m.slice(k, k + 3).map((v) => v / long), 0]; }).concat(m.slice(12, 15), 1);
}

/** Returns the parts that it put in. `material(name)` finds or makes one in `document`. */
export async function swapHybrids(document, assembly, io, material) {
	const recipes = recipesOf(assembly);
	const out = drawnFile(assembly);
	if (!recipes.size) return [];
	const nodes = new Map(document.getRoot().listNodes().map((node) => [node.getName(), node]));
	const drawn = new document.constructor(); // this folder has no packages of its own
	const scene = drawn.createScene();
	drawn.createBuffer();
	const names = new Map();
	const done = [];
	for (const [part, recipe] of recipes) {
		const holders = recipe.nodes.map((name) => [nodes.get(`look-${name}`), nodes.get(name)].find((node) => node?.getMesh()));
		if (holders.includes(undefined)) throw new Error(`hybrid/parts/${part}.json: ${assembly} has no shape for ${recipe.nodes.join(', ')}`);
		recipe.nodes.forEach((name, k) => {
			const mesh = drawn.createMesh(name), at = rigid(nodes.get(name));
			const back = Matrix4.invert(at);
			for (const one of holders[k].getMesh().listPrimitives()) {
				const its = one.getMaterial().getName();
				if (!names.has(its)) names.set(its, drawn.createMaterial(its));
				mesh.addPrimitive(moved(one, Matrix4.multiply(back, holders[k].getWorldMatrix()), drawn, names.get(its)));
			}
			scene.addChild(drawn.createNode(name).setMatrix(at).setMesh(mesh));
		});
		if (!existsSync(recipe.made)) continue;
		// `axes: "car"`: its shape was made along the car's axes, though its node leans, as the knuckle's does with the strut.
		const base = rigid(nodes.get(recipe.about ?? recipe.nodes[0]));
		const about = Matrix4.multiply(recipe.axes === 'car' ? [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, ...base.slice(12)] : base, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, ...(recipe.from ?? [0, 0, 0]).map((v) => v / 1000), 1]);
		const place = Matrix4.multiply(Matrix4.invert(holders[0].getWorldMatrix()), about);
		const mesh = document.createMesh(part);
		for (const one of holders[0].getMesh().listPrimitives()) if (recipe.exact?.includes(one.getMaterial().getName())) mesh.addPrimitive(one.clone());
		for (const node of (await io.read(recipe.made)).getRoot().listNodes()) for (const one of node.getMesh()?.listPrimitives() ?? []) {
			mesh.addPrimitive(moved(one, Matrix4.multiply(place, node.getWorldMatrix()), document, material(one.getMaterial().getName())));
		}
		holders.forEach((node, k) => node.setMesh(k ? null : mesh).setExtras({ ...node.getExtras(), hybrid: part }));
		done.push(part);
	}
	mkdirSync(dirname(out), { recursive: true });
	rmSync(out, { force: true });
	await io.write(out, drawn);
	return done;
}
