/**
 * What to redo first for looks: `node blender/seen.mjs` writes docs/redo.md, and prints its top. A part's score is how much of it one
 * sees, times how much that place is looked at, times how plain it is.
 *
 * - **Seen**: each assembly is drawn alone from 14 sides, every part in a color of its own, and its pixels are counted, in cm². What's inside
 *   something counts little by itself. Neighbors of other assemblies aren't there, so a part that another one covers scores too high.
 * - **Looked at**: ZONES below, by assembly.
 * - **Plain**: a reviewer's grade when there is one. Else how many details of its kind it lacks (`go run ./cmd/parts looks -json`).
 */
import { execFileSync } from 'node:child_process';
import { globSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { withPage } from './browser.mjs';

const root = join(import.meta.dirname, '..');
/** How much a place is looked at. What David named first: outside, underside, engine bay, wheels, battery, cabin. */
const ZONES = {
	outside: [1, ['body', 'lamps', 'glass']], wheels: [0.9, ['brakes-and-wheels']], underside: [0.8, ['under-covers', 'exhaust', 'fuel', 'steering-and-suspension', 'brake-lines']],
	'engine bay': [0.8, ['spark-plug-area', 'intake', 'inverter', 'cooling', 'bay-electrics-and-fluids', 'battery-12v', 'oil', 'transaxle']], battery: [0.7, ['hybrid-battery']],
	cabin: [0.6, ['front-seats', 'middle-row', 'rear-row', 'load-floor', 'pedals', 'doors', 'tailgate']], 'inside other things': [0.25, ['engine-core', 'body-shell']]
};
const zoneOf = (name) => Object.entries(ZONES).find(([, [, names]]) => names.includes(name)) ?? ['other', [0.5]];
const GRADES = { 'like-photo': 0.02, good: 0.15, plain: 0.7, wrong: 1.2 };

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const size = 512;
const renderer = new T.WebGLRenderer({ canvas: c, antialias: false, preserveDrawingBuffer: true });
renderer.setSize(size, size);
renderer.outputColorSpace = T.LinearSRGBColorSpace;
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
window.count = async (url, owners) => {
	const { scene: pack } = await loader.loadAsync(url);
	const ids = [...new Set(Object.values(owners))];
	pack.traverse((node) => {
		if (!node.isMesh) return;
		let up = node;
		while (up && !owners[up.name]) up = up.parent;
		const id = up ? ids.indexOf(owners[up.name]) + 1 : 0;
		node.material = new T.MeshBasicMaterial({ color: new T.Color((id & 255) / 255, (id >> 8) / 255, 1), side: T.DoubleSide, toneMapped: false });
	});
	pack.updateWorldMatrix(true, true);
	const { center, radius } = new T.Box3().setFromObject(pack).getBoundingSphere(new T.Sphere());
	const scene = new T.Scene();
	scene.background = new T.Color(0, 0, 0);
	scene.add(pack);
	const sums = {};
	const pixels = new Uint8Array(size * size * 4);
	const gl = renderer.getContext();
	const sides = [];
	for (const x of [-1, 0, 1]) for (const y of [-1, 0, 1]) for (const z of [-1, 0, 1]) if ([1, 3].includes(Math.abs(x) + Math.abs(y) + Math.abs(z))) sides.push([x, y, z]);
	for (const [x, y, z] of sides) {
		const camera = new T.OrthographicCamera(-radius, radius, radius, -radius, radius * 0.5, radius * 5);
		camera.position.set(x, y, z).normalize().multiplyScalar(radius * 2.5).add(center);
		if (!x && !z) camera.up.set(0, 0, 1);
		camera.lookAt(center);
		renderer.render(scene, camera);
		gl.readPixels(0, 0, size, size, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
		for (let i = 0; i < pixels.length; i += 4) {
			const id = pixels[i + 2] > 128 ? pixels[i] + pixels[i + 1] * 256 : 0;
			if (id) sums[ids[id - 1]] = (sums[ids[id - 1]] ?? 0) + 1;
		}
	}
	const each = ((radius * 200) / size) ** 2 / sides.length;
	return Object.fromEntries(Object.entries(sums).map(([id, n]) => [id, n * each]));
};
window.ready = true;
</script>`;

const findings = JSON.parse(execFileSync('go', ['run', './cmd/parts', 'looks', '-json'], { cwd: root, encoding: 'utf8', maxBuffer: 1e9 }));
const files = globSync(join(root, 'assemblies/*/*.glb')).filter((file) => !/\/(details|hardware)\//.test(file)).sort();
const urls = Object.fromEntries(files.map((file, k) => [`/model-${k}.glb`, file]));
const rows = [];
await withPage(page, urls, async (tab) => {
	for (const [url, file] of Object.entries(urls)) {
		const assembly = basename(dirname(file));
		const mine = findings.filter((one) => one.file === file || join(root, one.file) === file);
		if (!mine.length) continue;
		const owners = Object.fromEntries(mine.flatMap((one) => one.nodes.map((node) => [node, one.id])));
		const seen = await tab.evaluate((u, o) => window.count(u, o), url, owners);
		const [zone, [weight]] = zoneOf(assembly);
		for (const one of mine) {
			const area = seen[one.id] ?? 0;
			const plain = one.grade ? GRADES[one.grade] : one.old ? 0.6 : one.asked ? 0.15 + (0.85 * one.missing.length) / one.asked : 0.15;
			rows.push({ ...one, assembly, zone, area, score: area * weight * plain });
		}
	}
});
rows.sort((a, b) => b.score - a.score);
const top = rows.slice(0, 60);
const line = (one, k) => `${k + 1}. **${one.id}** (${one.assembly}, ${one.zone}): ${Math.round(one.area)} cm² seen, ${one.grade ? `graded ${one.grade}` : 'not graded'}${one.old ? ', details not noted yet' : one.missing.length ? `, lacks ${one.missing.map((m) => m.split('|').join(' or ')).join('; ')}` : ''}`;
const by = {};
for (const one of rows) (by[one.assembly] ??= { score: 0, old: one.old, zone: one.zone, lacking: 0, parts: 0 }, by[one.assembly].score += one.score, by[one.assembly].parts++, by[one.assembly].lacking += one.missing.length > 0);
writeFileSync(join(root, 'docs/redo.md'), `# What to redo first for its looks

Written by \`node blender/seen.mjs\`, so don't edit it: run it again. How it counts is on top of that script, and how to redo a part is in [looks.md](looks.md). It ranks what a program can see: how much of a part shows, how much its place is looked at, and which details it lacks. It doesn't know whether the shape itself is right.

## By assembly

${Object.entries(by).sort((a, b) => b[1].score - a[1].score).map(([name, one], k) => `${k + 1}. **${name}** (${one.zone}): ${one.old ? `${one.parts} parts, built before models noted their details` : `${one.lacking} of ${one.parts} parts lack a detail`}, score ${Math.round(one.score)}`).join('\n')}

## By part

${top.map(line).join('\n')}
`);
console.log(top.slice(0, 15).map(line).join('\n'));
