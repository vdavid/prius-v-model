/**
 * Gives a loaded model the shared materials, by name. The .glb files hold the light ones already, so this is for the full
 * version, or to bring an older file up to date:
 *
 *   const [model, full] = await Promise.all([loader.loadAsync('battery.glb'), loader.loadAsync('full.glb')]);
 *   dress(model.scene, full.scene);
 *
 * All models then share one copy of each material and texture. Clone a material before coloring or fading one part.
 */
export function dress(model, library) {
	const materials = new Map();
	library.traverse((node) => node.isMesh && materials.set(node.material.name, node.material));
	const unknown = new Set();
	model.updateWorldMatrix(true, true);
	model.traverse((node) => {
		if (!node.isMesh) return;
		// A label brings its own picture, and looks the same in both versions. Seen from the side it blurs without this.
		if (node.material.name.startsWith('label:')) return void (node.material.map && (node.material.map.anisotropy = 8));
		const found = materials.get(node.material.name);
		if (!found) return unknown.add(node.material.name);
		node.material = found;
		if ((found.normalMap ?? found.roughnessMap) && !node.geometry.attributes.uv) lay(node.geometry, node.matrixWorld.getMaxScaleOnAxis());
	});
	return [...unknown];
}

/**
 * Texture coordinates in meters: each triangle gets them from the side that it faces most. Files don't hold them, since they'd be
 * a third of their size. Where neighbors face different sides, the corner is doubled. `scale`: packed shapes are scaled by their node.
 */
export function lay(geometry, scale = 1) {
	const { position, normal } = geometry.attributes;
	const index = geometry.index.array;
	const side = new Int8Array(position.count).fill(-1);
	const [from, sides, twins, out] = [[], [], new Map(), new Array(index.length)];
	for (let i = 0; i < index.length; i += 3) {
		const [x, y, z] = ['getX', 'getY', 'getZ'].map((get) => Math.abs(normal[get](index[i]) + normal[get](index[i + 1]) + normal[get](index[i + 2])));
		const most = x >= y && x >= z ? 0 : y >= z ? 1 : 2;
		for (let k = i; k < i + 3; k++) {
			const v = index[k];
			if (side[v] < 0) side[v] = most;
			if (side[v] === most) {
				out[k] = v;
				continue;
			}
			const key = v * 3 + most;
			if (!twins.has(key)) {
				twins.set(key, position.count + from.length);
				from.push(v);
				sides.push(most);
			}
			out[k] = twins.get(key);
		}
	}
	const count = position.count + from.length;
	const at = (v) => (v < position.count ? v : from[v - position.count]);
	// `index` is a plain BufferAttribute, so its class makes the others: this file imports nothing.
	const Plain = geometry.index.constructor;
	const uv = new Plain(new Float32Array(count * 2), 2);
	for (let v = 0; v < count; v++) {
		const most = v < position.count ? side[v] : sides[v - position.count];
		uv.setXY(v, position.getComponent(at(v), most === 0 ? 1 : 0) * scale, position.getComponent(at(v), most === 2 ? 1 : 2) * scale);
	}
	if (from.length) {
		for (const [name, old] of Object.entries(geometry.attributes)) {
			const grown = new Plain(new Float32Array(count * old.itemSize), old.itemSize);
			for (let v = 0; v < count; v++) for (let k = 0; k < old.itemSize; k++) grown.setComponent(v, k, old.getComponent(at(v), k));
			geometry.setAttribute(name, grown);
		}
		geometry.setIndex(new Plain(count > 65535 ? new Uint32Array(out) : new Uint16Array(out), 1));
	}
	geometry.setAttribute('uv', uv);
}
