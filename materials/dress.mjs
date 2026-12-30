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
	model.traverse((node) => {
		if (!node.isMesh) return;
		const found = materials.get(node.material.name);
		if (found) node.material = found;
		else unknown.add(node.material.name);
	});
	return [...unknown];
}
