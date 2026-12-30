/**
 * The right side, made from the left one in the file. For apps too: it needs only three.js objects.
 *
 * `addRight(pack, ['front-left', …])` copies each of these nodes and mirrors the copy. Its nodes end in `@right`, and so do its joints'
 * states: `front-strut-turn@right`. What the catalog has once for both sides carries `extras.same` and is turned around instead: that keeps
 * right-hand threads right-handed. What only one side has carries `extras.side`, `left` or `right`, and is drawn on the left as well: here
 * each side keeps its own. A positive angle or slide means the same thing on both sides: rolling forward, going up, unscrewing, wearing.
 */
export function addRight(pack, corners) {
	for (const name of corners) {
		const left = pack.getObjectByName(name);
		const right = left.clone();
		const copies = new Map();
		const skinned = [];
		right.traverse((node) => {
			copies.set(node.name, node);
			if (node.userData.same) node.scale.z *= -1;
			if (node.userData.side) node.visible = node.userData.side === 'right';
			if (node.isSkinnedMesh) skinned.push(node);
		});
		// A boot hangs between two nodes: the copy's, not the left side's.
		for (const mesh of skinned) {
			const skeleton = mesh.skeleton.clone();
			skeleton.bones = skeleton.bones.map((bone) => copies.get(bone.name) ?? bone);
			mesh.bind(skeleton, mesh.bindMatrix);
		}
		for (const [own, node] of copies) node.name = node === right ? name.replace('left', 'right') : `${own}@right`;
		right.scale.x *= -1;
		right.position.x *= -1;
		left.parent.add(right);
	}
}
