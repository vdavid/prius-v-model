/**
 * For apps: hangs the library's shapes on the empty nodes of a model that ask for one by `extras.shape` (three.js:
 * `userData.shape`), and draws equal ones in one go. The node keeps its name, pivot, motion, and place, whatever its shape is.
 *
 *   const fasteners = attach(THREE, model, library);   // library: assemblies/hardware/hardware.glb's scene
 *   fasteners.update();                                // after something moved or was hidden, before drawing
 *
 * `find(hit)` gives the node of a raycast's hit.
 */
export function attach(T, model, library) {
	const wanted = new Map();
	model.traverse((node) => {
		const id = node.userData.shape;
		if (id) wanted.set(id, [...(wanted.get(id) ?? []), node]);
	});
	const sets = [];
	for (const [id, nodes] of wanted) {
		const shape = library.getObjectByName(id);
		if (!shape) throw new Error(`the library has no ${id}`);
		shape.updateWorldMatrix(true, true);
		shape.traverse((mesh) => {
			if (!mesh.isMesh) return;
			const set = new T.InstancedMesh(mesh.geometry, mesh.material, nodes.length);
			set.name = `instances-${id}`;
			// Packed files scale each mesh, so its own matrix belongs to its shape.
			sets.push({ set, nodes, own: mesh.matrixWorld.clone() });
			model.add(set);
		});
	}
	const mirror = new T.Matrix4().makeScale(-1, 1, 1);
	const [place, none, back] = [new T.Matrix4(), new T.Matrix4().makeScale(0, 0, 0), new T.Matrix4()];
	const shown = (node) => { for (let one = node; one && one !== model; one = one.parent) if (!one.visible) return false; return true; };
	const update = () => {
		model.updateWorldMatrix(true, true);
		back.copy(model.matrixWorld).invert();
		for (const { set, nodes, own } of sets) {
			nodes.forEach((node, k) => {
				place.multiplyMatrices(back, node.matrixWorld);
				// In a mirrored right side it would be inside out, with a left-hand thread. It's the same part there, so it's turned back.
				if (place.determinant() < 0) place.multiply(mirror);
				set.setMatrixAt(k, shown(node) ? place.multiply(own) : none);
			});
			set.instanceMatrix.needsUpdate = true;
			set.computeBoundingSphere();
		}
	};
	update();
	const find = ({ object, instanceId }) => sets.find(({ set }) => set === object)?.nodes[instanceId];
	return { update, find, draws: sets.length };
}
