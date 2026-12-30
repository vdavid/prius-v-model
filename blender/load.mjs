/**
 * How fast assemblies load and draw, as an app would show them: `node blender/load.mjs [assembly …]`, or all of them. In headless Chrome
 * here, or with `--serve` on a phone: it prints an address, `adb reverse tcp:<port> tcp:<port>` makes it reachable there, and the page
 * shows the same numbers. It draws the light materials, at a phone's size, without a shadow.
 */
import { readdirSync } from 'node:fs';
import { join } from 'node:path';
import { withPage } from './browser.mjs';
import { assembly } from './stills.mjs';

const root = join(import.meta.dirname, '..');
const args = process.argv.slice(2);
const serve = args.includes('--serve');
const asked = args.filter((one) => one !== '--serve');
const names = asked.length ? asked : readdirSync(join(root, 'assemblies')).filter((name) => name !== 'hardware' && readdirSync(join(root, 'assemblies', name)).some((file) => file.endsWith('.glb')));

const page = `<!doctype html><meta name=viewport content="width=device-width"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><pre id=out></pre><script type="module">
import * as T from 'three';
import { attach } from '/attach.mjs';
import { light } from '/materials/lights.mjs';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const renderer = new T.WebGLRenderer({ canvas: c, antialias: true });
renderer.setPixelRatio(2);
renderer.setSize(412, 500);
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const middle = (list) => list.sort((a, b) => a - b)[list.length >> 1];
const read = () => renderer.getContext().readPixels(0, 0, 1, 1, 6408, 5121, new Uint8Array(4));
const hardware = (await loader.loadAsync('/hardware.glb')).scene;
const { environment, sun } = light(T, renderer, 'studio');
window.rows = [];
for (const name of ${JSON.stringify(names)}) {
	const bytes = await (await fetch('/' + name + '.glb')).arrayBuffer();
	const parsed = [];
	let model;
	for (let k = 0; k < 5; k++) {
		const start = performance.now();
		model = (await loader.parseAsync(bytes.slice(0), '')).scene;
		parsed.push(performance.now() - start);
	}
	const scene = new T.Scene().add(model, sun, sun.target);
	scene.environment = environment;
	attach(T, model, hardware);
	const { center, radius } = new T.Box3().setFromObject(model).getBoundingSphere(new T.Sphere());
	const camera = new T.PerspectiveCamera(30, 412 / 500, radius / 10, radius * 10);
	const times = [];
	for (let k = 0; k < 60; k++) {
		camera.position.set(Math.sin(k / 10), 0.4, Math.cos(k / 10)).multiplyScalar(radius * 4).add(center);
		camera.lookAt(center);
		const start = performance.now();
		renderer.render(scene, camera);
		read();
		if (k > 5) times.push(performance.now() - start);
	}
	const { triangles, calls } = renderer.info.render;
	rows.push(name + ': ' + (bytes.byteLength / 1024).toFixed(0) + ' KB, unpacked in ' + middle(parsed).toFixed(0) + ' ms, drawn in ' + middle(times).toFixed(1) + ' ms: ' + triangles + ' triangles, ' + calls + ' draws in view');
	out.textContent = rows.join('\\n');
}
window.ready = true;
</script>`;

const files = { '/attach.mjs': join(root, 'factory/attach.mjs'), '/hardware.glb': assembly('hardware').file, ...Object.fromEntries(names.map((name) => [`/${name}.glb`, assembly(name).file])) };
await withPage(page, files, async (tab) => {
	console.log((await tab.evaluate(() => window.rows)).join('\n'));
	if (!serve) return;
	console.log(`${tab.url()} is open until you press Ctrl+C`);
	await new Promise(() => {});
});
