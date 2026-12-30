/**
 * What each full material costs against its light one, in drawing time per pixel: `node blender/cost.mjs`. It fills a 1024 x 1024 picture
 * 60 times over with each. The ratio on this Mac's graphics chip is a hint for a phone, no more: a phone's is slower with textures.
 */
import { withPage } from './browser.mjs';
import { DATA } from './materials.mjs';

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { light } from '/materials/lights.mjs';
const renderer = new T.WebGLRenderer({ canvas: c });
renderer.setSize(1024, 1024);
const { environment, sun } = light(T, renderer, 'studio');
const libraries = await Promise.all(['full', 'light'].map((name) => new GLTFLoader().loadAsync('/materials/' + name + '.glb')));
const camera = new T.PerspectiveCamera(40, 1, 0.1, 10);
camera.position.z = 2;
const wait = () => renderer.getContext().readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4));
window.measure = (name) => libraries.map(({ scene: library }) => {
	const scene = new T.Scene();
	scene.environment = environment;
	scene.add(sun);
	library.traverse((node) => {
		if (node.material?.name !== name) return;
		// Blended, since a graphics chip that draws in tiles skips what an opaque layer hides.
		const material = Object.assign(node.material.clone(), { depthTest: false, depthWrite: false, transparent: true, opacity: 0.5 });
		for (let k = 0; k < 60; k++) scene.add(new T.Mesh(new T.PlaneGeometry(2, 2), material));
	});
	const times = [];
	for (let k = 0; k < 9; k++) {
		const start = performance.now();
		renderer.render(scene, camera);
		wait();
		times.push(performance.now() - start);
	}
	return times.sort((a, b) => a - b)[4];
});
window.ready = true;
</script>`;

await withPage(page, {}, async (tab) => {
	for (const name of Object.keys(DATA.materials)) {
		await tab.evaluate((one) => window.measure(one), name);
		const [full, light] = await tab.evaluate((one) => window.measure(one), name);
		console.log(`${name.padEnd(23)} full ${full.toFixed(1)} ms, light ${light.toFixed(1)} ms: x${(full / light).toFixed(1)}`);
	}
});
