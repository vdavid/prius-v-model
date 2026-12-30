/**
 * What to redo first for looks, by what people see: `node blender/seen.mjs` draws the finished car from the 22 VIEWS below, counts each part's
 * pixels there, writes docs/redo.md, and prints its top. `--pictures` puts the views into blender/.out/seen/, to check a camera. Run it with
 * each land.
 *
 * - **The whole car**: every assembly's file, hung on each other by all joins.json, both sides, with the library's bolts, and with the hood, a
 *   door, or the tailgate open by their joints. So what a neighbor covers doesn't count, and what's in no assembly isn't there.
 * - **Seen**: a part's share of each picture, times how much that view is looked at. Through glass and clear covers one sees what's behind, so that
 *   counts in full, and the pane a fifth.
 * - **Plain**: a reviewer's or builder's grade when there is one. Else how many details of its kind it lacks (`go run ./cmd/parts looks -json`).
 *   A part that nobody compared with a photo counts as somewhat plain, since nobody knows.
 */
import { execFileSync } from 'node:child_process';
import { globSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { withPage } from './browser.mjs';
import { follow } from './couplings.mjs';
import { motions, nodesOf, poseOf, readId } from './motions.mjs';

const root = join(import.meta.dirname, '..');

const HOOD = { 'hood-turn': 42, 'hood-prop-rod-turn': 70.5 };
const BOOT = { 'tailgate-turn': 80 };
/** `weight`: how much people look from there. By eye: first the outside, then the seat one drives from, the open hood, doors, and boot, and least the car on a lift. */
export const VIEWS = [
	{ name: 'outside, from the front left', from: [3.4, 1.6, 4.6], at: [0, 0.7, 0.2], fov: 30, weight: 3 },
	{ name: 'outside, from the front right', from: [-3.4, 1.6, 4.6], at: [0, 0.7, 0.2], fov: 30, weight: 2 },
	{ name: 'outside, from the front', from: [0, 1.5, 5.6], at: [0, 0.75, 1], fov: 24, weight: 2 },
	{ name: 'outside, from the left', from: [5.6, 1.5, 0], at: [0, 0.75, 0], fov: 34, weight: 2 },
	{ name: 'outside, from the rear left', from: [3.4, 1.6, -4.6], at: [0, 0.75, -0.2], fov: 30, weight: 2 },
	{ name: 'outside, from the rear right', from: [-3.4, 1.6, -4.6], at: [0, 0.75, -0.2], fov: 30, weight: 2, winter: true },
	{ name: 'hood open, from the front', from: [0, 1.75, 2.75], at: [0, 0.8, 1.4], fov: 48, pose: HOOD, weight: 3 },
	{ name: 'hood open, from the left fender', from: [1.25, 1.6, 1.75], at: [0, 0.75, 1.45], fov: 62, pose: HOOD, weight: 2 },
	{ name: 'driver’s door open', from: [1.9, 1.55, -0.7], at: [0.3, 0.75, 0.35], fov: 60, pose: { 'front-door-turn/front-door-left': 58 }, weight: 2 },
	{ name: 'rear left door open', from: [1.9, 1.55, -1.75], at: [0.3, 0.75, -0.6], fov: 60, pose: { 'rear-door-turn/rear-door-left': 58 }, weight: 1.5 },
	{ name: 'passenger’s door open', from: [-1.9, 1.55, -0.7], at: [-0.3, 0.75, 0.35], fov: 60, pose: { 'front-door-turn/front-door-right': 58 }, weight: 1.5 },
	{ name: 'boot open', from: [0, 1.6, -3.3], at: [0, 0.85, -1.9], fov: 60, pose: BOOT, weight: 2 },
	{ name: 'open tailgate, from below it', from: [0.3, 1.45, -3.1], at: [0, 1.9, -2.2], fov: 70, pose: BOOT, weight: 0.5 },
	{ name: 'driver’s seat, ahead', from: [0.37, 1.18, -0.15], at: [0.25, 1, 0.8], fov: 75, weight: 3 },
	{ name: 'driver’s seat, to the console', from: [0.37, 1.18, -0.15], at: [-0.05, 0.75, 0.45], fov: 65, weight: 2 },
	{ name: 'driver’s seat, into the footwell', from: [0.4, 1.1, 0], at: [0.37, 0.45, 0.85], fov: 65, weight: 1 },
	{ name: 'driver’s seat, up', from: [0.37, 1.1, -0.2], at: [0.1, 1.45, 0.25], fov: 75, weight: 0.7 },
	{ name: 'middle row, ahead', from: [0.4, 1.2, -1], at: [0.1, 0.9, 0], fov: 75, weight: 1.5 },
	{ name: 'middle row, to the right', from: [0.4, 1.2, -1], at: [-0.7, 0.8, -0.9], fov: 75, weight: 1 },
	{ name: 'on a lift, under the front', from: [0, -1.1, 1.4], at: [0, 0.3, 1.35], up: [0, 0, 1], fov: 75, weight: 1 },
	{ name: 'on a lift, under the middle', from: [0, -1.1, 0], at: [0, 0.3, 0], up: [0, 0, 1], fov: 75, weight: 0.7 },
	{ name: 'on a lift, under the rear', from: [0, -1.1, -1.5], at: [0, 0.3, -1.5], up: [0, 0, 1], fov: 75, weight: 0.7 }
];
const GRADES = { 'like-photo': 0.02, good: 0.15, plain: 0.7, wrong: 1.2 };

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { attach } from '/attach.mjs';
import { addRight } from '/blender/right.mjs';
import { dress } from '/materials/dress.mjs';
const [wide, tall] = [960, 640];
// How much of a clear thing one notices while looking through it.
const PANE = 0.2;
const renderer = new T.WebGLRenderer({ canvas: c, antialias: false, preserveDrawingBuffer: true });
renderer.setSize(wide, tall);
renderer.outputColorSpace = T.LinearSRGBColorSpace;
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const load = async (url) => (await loader.loadAsync(url)).scene;
const scene = new T.Scene();
const car = new T.Group();
scene.add(car);
let owners, ids, fasteners, clear = [], rest = [];

window.build = async (files, joins, battery, given) => {
	owners = given;
	ids = [...new Set(Object.values(owners))];
	for (const { name, url } of files) {
		const pack = await load(url);
		if (name === 'hybrid-battery') pack.position.set(...battery);
		car.add(pack);
	}
	car.updateWorldMatrix(true, true);
	const lost = [];
	for (const [node, onto] of joins) {
		const [one, other] = [car.getObjectByName(node), car.getObjectByName(onto)];
		if (one && other) other.attach(one); else lost.push(node + ' on ' + onto);
	}
	addRight(car, ['front-left-side', 'rear-left-side']);
	const [library, hardware] = [await load('/materials/light.glb'), await load('/hardware.glb')];
	dress(car, library);
	fasteners = attach(T, car, hardware);
	const idOf = (node) => { let up = node; while (up && !owners[up.name.replace(/@right$/, '')]) up = up.parent; return up ? ids.indexOf(owners[up.name.replace(/@right$/, '')]) + 1 : 0; };
	const colorOf = (id) => new T.Color((id & 255) / 255, (id >> 8) / 255, 1);
	car.traverse((node) => {
		if (!node.isMesh) return;
		const real = node.material;
		if (real.transparent || real.transmission > 0) clear.push(node);
		if (node.isInstancedMesh) for (let i = 0; i < node.count; i++) node.setColorAt(i, colorOf(idOf(fasteners.find({ object: node, instanceId: i }))));
		node.userData.real = real;
		node.userData.flat = new T.MeshBasicMaterial({ color: node.isInstancedMesh ? 0xffffff : colorOf(idOf(node)), side: T.DoubleSide, toneMapped: false });
	});
	car.traverse((node) => rest.push([node, node.position.clone(), node.quaternion.clone(), node.scale.clone()]));
	return { lost, clear: clear.length };
};

window.look = ({ from, at, up = [0, 1, 0], fov, pose, winter }, picture) => {
	for (const [node, position, quaternion, scale] of rest) { node.position.copy(position); node.quaternion.copy(quaternion); node.scale.copy(scale); }
	car.traverse((node) => {
		const move = pose[node.name];
		if (move) {
			const { turn = 0, about = [1, 0, 0], slide = [0, 0, 0], scale = [1, 1, 1] } = move;
			node.scale.multiply(new T.Vector3(...scale));
			node.quaternion.setFromAxisAngle(new T.Vector3(...about), (turn * Math.PI) / 180);
			node.position.add(new T.Vector3(...slide));
		}
		if (node.userData.season) node.visible = node.userData.season === (winter ? 'winter' : 'summer');
	});
	fasteners.update();
	const camera = new T.PerspectiveCamera(fov, wide / tall, 0.05, 40);
	camera.position.set(...from);
	camera.up.set(...up);
	camera.lookAt(...at);
	const gl = renderer.getContext();
	const read = () => { const pixels = new Uint8Array(wide * tall * 4); renderer.render(scene, camera); gl.readPixels(0, 0, wide, tall, gl.RGBA, gl.UNSIGNED_BYTE, pixels); return pixels; };
	const idAt = (pixels, i) => (pixels[i + 2] > 128 ? pixels[i] + pixels[i + 1] * 256 : 0);
	scene.background = new T.Color(0, 0, 0);
	car.traverse((node) => node.isMesh && (node.material = node.userData.flat));
	const whole = read();
	for (const mesh of clear) mesh.layers.disableAll();
	const through = read();
	for (const mesh of clear) mesh.layers.enable(0);
	const sums = {};
	for (let i = 0; i < whole.length; i += 4) {
		const [front, behind] = [idAt(whole, i), idAt(through, i)];
		if (behind) sums[ids[behind - 1]] = (sums[ids[behind - 1]] ?? 0) + 1 / (wide * tall);
		if (front && front !== behind) sums[ids[front - 1]] = (sums[ids[front - 1]] ?? 0) + PANE / (wide * tall);
	}
	let shot = null;
	if (picture) {
		// The library's bolts are colored one by one, which would tint them here.
		const tints = [];
		car.traverse((node) => {
			if (node.isMesh) node.material = node.userData.real;
			if (node.instanceColor) { tints.push([node, node.instanceColor]); node.instanceColor = null; }
		});
		scene.background = new T.Color('#8d9093');
		const light = new T.HemisphereLight(0xffffff, 0x777777, 4);
		scene.add(light);
		renderer.outputColorSpace = T.SRGBColorSpace;
		renderer.render(scene, camera);
		renderer.outputColorSpace = T.LinearSRGBColorSpace;
		scene.remove(light);
		for (const [node, color] of tints) node.instanceColor = color;
		shot = c.toDataURL('image/webp', 0.8).split(',')[1];
	}
	return { sums, shot };
};
window.ready = true;
</script>`;

/** Where a view's joints put the nodes, and all that follows them. */
function posed(joints) {
	const all = motions();
	const values = Object.entries(follow(joints)).filter(([id]) => nodesOf(all.get(readId(id).name) ?? {}).length);
	return { ...poseOf(Object.fromEntries(values), all), ...poseOf(joints, all) };
}

async function main() {
	const pictures = process.argv.includes('--pictures');
	const outdir = join(import.meta.dirname, '.out/seen');
	if (pictures) mkdirSync(outdir, { recursive: true });
	const findings = JSON.parse(execFileSync('go', ['run', './cmd/parts', 'looks', '-json'], { cwd: root, encoding: 'utf8', maxBuffer: 1e9 }));
	const files = globSync(join(root, 'assemblies/*/*.glb')).filter((file) => !/\/(details|hardware)\//.test(file) && !basename(file).startsWith('.')).sort().map((file, k) => ({ file, name: basename(dirname(file)), url: `/model-${k}.glb` }));
	const joins = new Map(globSync(join(root, 'assemblies/*/joins.json')).flatMap((file) => Object.values(JSON.parse(readFileSync(file, 'utf8'))).flatMap(Object.entries)).filter(([node]) => !files.some(({ name }) => name === node)));
	const battery = JSON.parse(readFileSync(join(root, 'frame/points.json'), 'utf8')).points.find(({ id }) => id === 'hybrid-battery-floor').at.map((v) => v / 1000);
	const owners = Object.fromEntries(findings.flatMap((one) => one.nodes.map((node) => [node, one.id])));
	const urls = { ...Object.fromEntries(files.map(({ url, file }) => [url, file])), '/hardware.glb': join(root, 'assemblies/hardware/hardware.glb'), '/attach.mjs': join(root, 'factory/attach.mjs'), '/blender/right.mjs': join(import.meta.dirname, 'right.mjs') };
	const seen = [];
	await withPage(page, urls, async (tab) => {
		const { lost } = await tab.evaluate((...given) => window.build(...given), files.map(({ name, url }) => ({ name, url })), [...joins], battery, owners);
		if (lost.length) console.log('Not joined, since a node is missing:', lost.join(', '));
		for (const view of VIEWS) {
			const { sums, shot } = await tab.evaluate((v, p) => window.look(v, p), { ...view, pose: posed(view.pose ?? {}) }, pictures);
			seen.push(sums);
			if (shot) writeFileSync(join(outdir, `${view.name}.webp`), Buffer.from(shot, 'base64'));
		}
	});
	const weights = VIEWS.reduce((sum, { weight }) => sum + weight, 0);
	const rows = findings.map((one) => {
		const shares = VIEWS.map(({ weight }, k) => (100 * weight * (seen[k][one.id] ?? 0)) / weights);
		const area = shares.reduce((sum, share) => sum + share, 0);
		const plain = one.grade ? GRADES[one.grade] : one.old ? 0.6 : 0.3 + (one.asked ? (0.5 * one.missing.length) / one.asked : 0);
		return { ...one, assembly: basename(dirname(one.file)), area, view: VIEWS[shares.indexOf(Math.max(...shares))].name, score: 100 * area * plain };
	}).sort((a, b) => b.score - a.score || (a.id < b.id ? -1 : 1));
	const share = (area) => (area >= 0.1 ? area.toFixed(1) : area.toFixed(2));
	const line = (one, k) => `${k + 1}. **${one.id}** (${one.assembly}): ${share(one.area)}% of what one sees, most in "${one.view}". ${one.grade ? `Graded ${one.grade}` : 'Not graded'}${one.old ? ', details not noted yet' : one.missing.length ? `, lacks ${one.missing.map((m) => m.split('|').join(' or ')).join('; ')}` : ''}`;
	const by = {};
	for (const one of rows) {
		const all = (by[one.assembly] ??= { score: 0, area: 0, parts: 0, graded: 0, first: one.id });
		all.score += one.score; all.area += one.area; all.parts++; all.graded += Boolean(one.grade);
	}
	const score = new Map(rows.map((one) => [one.id, one]));
	const views = VIEWS.map(({ name }, k) => {
		const top = Object.entries(seen[k]).sort((a, b) => b[1] * score.get(b[0]).score / score.get(b[0]).area - a[1] * score.get(a[0]).score / score.get(a[0]).area).slice(0, 6);
		return `- **${name}**: ${top.map(([id, part]) => `${id} ${(100 * part).toFixed(0)}%`).join(', ')}`;
	});
	const never = rows.filter((one) => !one.area).length;
	writeFileSync(join(root, 'docs/redo.md'), `# What to redo first for its looks

Written by \`node blender/seen.mjs\`, so don't edit it: run it again after each land. It draws the finished car from ${VIEWS.length} views (outside, hood, doors, and boot open, driver's seat, middle row, on a lift) and counts each part's pixels, so the order is what people see, times how plain it is. How it counts is on top of that script, and how to redo a part is in [looks.md](looks.md). It doesn't know whether the shape itself is right. ${never} of ${rows.length} parts show in no view.

## By part

${rows.slice(0, 60).map(line).join('\n')}

## By view

The six that gain most in each, with their share of the picture:

${views.join('\n')}

## By assembly

${Object.entries(by).sort((a, b) => b[1].score - a[1].score).map(([name, one], k) => `${k + 1}. **${name}**: ${share(one.area)}% of what one sees, ${one.graded} of ${one.parts} parts graded, score ${Math.round(one.score)}. First: ${one.first}`).join('\n')}
`);
	console.log(rows.slice(0, 15).map(line).join('\n'));
}
if (import.meta.filename === process.argv[1]) await main();
