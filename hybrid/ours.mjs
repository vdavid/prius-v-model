/** Prints our own nodes' triangles by material, in millimeters from one node's origin, in the car's axes: for shapes.py. With `others`, all nodes but these, each with its name. A part that is a hybrid in the model comes as the build drew it, unless `asIs`. */
import { existsSync } from 'node:fs';
import { basename } from 'node:path';
import { open } from '../blender/gltf.mjs';
import { drawnFile } from './swap.mjs';

const [file, ask] = process.argv.slice(2);
const { nodes: names, about, others, at: given, asIs } = JSON.parse(ask);
const { nodes, every } = await open(file);
// `at`: count from this place and along its axes, a matrix in meters.
const at = given ?? [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, ...nodes.get(about).getWorldTranslation(), 1];
const out = [];
const visit = (node, first, name) => {
	// Children with a name of their own in the parts list are other parts: ask for them by name. `look-` ones are the shape of this one.
	if (!first && node.getName() && !/^look-/.test(node.getName())) return;
	const m = node.getWorldMatrix();
	for (const primitive of node.getMesh()?.listPrimitives() ?? []) {
		const from = primitive.getAttribute('POSITION');
		const points = [], v = [];
		for (let i = 0; i < from.getCount(); i++) {
			from.getElement(i, v);
			const p = [0, 1, 2].map((k) => m[k] * v[0] + m[4 + k] * v[1] + m[8 + k] * v[2] + m[12 + k] - at[12 + k]);
			for (let k = 0; k < 3; k++) points.push(+(1000 * (at[k * 4] * p[0] + at[k * 4 + 1] * p[1] + at[k * 4 + 2] * p[2])).toFixed(3));
		}
		out.push({ name, material: primitive.getMaterial().getName(), points, faces: [...primitive.getIndices().getArray()] });
	}
	if (!others) node.listChildren().forEach((one) => visit(one, false));
};
const known = (node) => (node.getName() && !/^look-/.test(node.getName()) ? node.getName() : node.getParentNode() ? known(node.getParentNode()) : '');
if (others) for (const node of every) if (node.getMesh() && !names.includes(known(node))) visit(node, true, known(node));
if (!others) for (const name of names) {
	if (!nodes.has(name)) throw new Error(`No node ${name}`);
	const holder = [nodes.get(`look-${name}`), nodes.get(name)].find((node) => node?.getExtras().hybrid);
	const file_ = drawnFile(basename(file, '.glb'));
	if (!holder || asIs) visit(nodes.get(name), true);
	else if (existsSync(file_)) visit((await open(file_)).nodes.get(name), true);
	else throw new Error(`${name} is a hybrid, and what we drew for it isn't here. Run blender/make.sh ${basename(file, '.glb')}`);
}
process.stdout.write(JSON.stringify(out));
