/**
 * The right corners, made from the left ones in the file. For apps too: it needs only three.js objects.
 *
 * Calipers, pads, shields, and shoes are mirrored, as their part numbers are. Wheels, tires, discs, hubs, and nuts are the
 * same parts on both sides, so they are turned around instead: nodes with `extras.same` flip back in the mirrored copy. That
 * also keeps right-hand threads right-handed, and `front-hub-turn` still means rolling forward.
 */
export function addRight(pack, corners = ['front-left', 'rear-left']) {
	for (const name of corners) {
		const left = pack.getObjectByName(name);
		const right = left.clone();
		right.traverse((node) => {
			if (node.userData.same) node.scale.z *= -1;
			node.name = node === right ? name.replace('left', 'right') : `${node.name}@right`;
		});
		right.scale.x *= -1;
		right.position.x *= -1;
		left.parent.add(right);
	}
}
