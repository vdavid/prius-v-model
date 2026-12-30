/** Prints our own nodes' triangles by material, in millimeters from one node's origin, in the car's axes: for shapes.py. With `others`, all nodes but these, each with its name. */
import { open } from '../blender/gltf.mjs';

const [file, ask] = process.argv.slice(2);
const { nodes: names, about, others, at: given } = JSON.parse(ask);
const { nodes, every } = await open(file);
// `at`: count from this place of the car instead, in meters, to see a neighbor in another model.
const at = given ?? nodes.get(about).getWorldTranslation();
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
			for (let k = 0; k < 3; k++) points.push(+(1000 * (m[k] * v[0] + m[4 + k] * v[1] + m[8 + k] * v[2] + m[12 + k] - at[k])).toFixed(3));
		}
		out.push({ name, material: primitive.getMaterial().getName(), points, faces: [...primitive.getIndices().getArray()] });
	}
	if (!others) node.listChildren().forEach((one) => visit(one, false));
};
const known = (node) => (node.getName() && !/^look-/.test(node.getName()) ? node.getName() : node.getParentNode() ? known(node.getParentNode()) : '');
if (others) for (const node of every) if (node.getMesh() && !names.includes(known(node))) visit(node, true, known(node));
if (!others) for (const name of names) {
	if (!nodes.has(name)) throw new Error(`No node ${name}`);
	visit(nodes.get(name), true);
}
process.stdout.write(JSON.stringify(out));
