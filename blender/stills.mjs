/**
 * Draws an assembly's shots with three.js, the way an app would load it, into one contact sheet:
 *
 *   node blender/stills.mjs hybrid-battery              # all shots, and renders/hybrid-battery.webp with all of them (in git)
 *   node blender/stills.mjs hybrid-battery nose rear    # only these, bigger
 *
 * The single pictures go to blender/.out/<assembly>/ (not in git). The shots are in assemblies/<assembly>/shots.mjs, `SHOTS`:
 * `{ name, from, at?, roll?, fov?, hide?: [nodes], fade?: { node: opacity }, apart?: 0..1, color?: { node: color },
 * joints?: { joint id: deg or mm } (from the parts list), width?, height?, background? }`.
 * Places are the file's own, in meters. `apart` moves each part along its `extras.out`.
 */
import { mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { withPage } from './browser.mjs';
import { poseOf } from './motions.mjs';

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const renderer = new T.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true });
renderer.toneMapping = T.ACESFilmicToneMapping;
const environment = new T.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const file = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/model.glb');
const find = (pack, name) => {
	const node = pack.getObjectByName(name);
	if (!node) throw new Error('No node named ' + name);
	return node;
};
const kept = [];
const encode = async (canvas) => new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.9 })).arrayBuffer()).toBase64();
window.shoot = async ({ name, from, at = [0, 0, 0], roll = 0, fov = 26, hide = [], fade = {}, apart = 0, color = {}, pose = {}, width = 1100, height = 700, background = '#0b0d10' }) => {
	const pack = file.scene.clone();
	const scene = new T.Scene();
	scene.background = new T.Color(background);
	scene.environment = environment;
	scene.environmentIntensity = 0.75;
	const key = new T.DirectionalLight('#ffffff', 1.6);
	key.position.set(1.5, 3, 2);
	scene.add(pack, key);
	for (const one of hide) find(pack, one).visible = false;
	pack.traverse((node) => node.userData.out && node.position.addScaledVector(new T.Vector3(...node.userData.out), apart));
	for (const [one, { turn = 0, about = [1, 0, 0], slide = [0, 0, 0] }] of Object.entries(pose)) {
		const node = find(pack, one);
		node.quaternion.setFromAxisAngle(new T.Vector3(...about), (turn * Math.PI) / 180);
		node.position.add(new T.Vector3(...slide));
	}
	const each = (one, change) => find(pack, one).traverse((node) => node.isMesh && change((node.material = node.material.clone())));
	for (const [one, opacity] of Object.entries(fade)) each(one, (m) => Object.assign(m, { transparent: true, opacity, depthWrite: false }));
	for (const [one, value] of Object.entries(color)) each(one, (m) => (m.color.set(value), (m.metalness = 0.2)));
	const camera = new T.PerspectiveCamera(fov, width / height, 0.05, 60);
	camera.position.set(...from);
	camera.lookAt(...at);
	camera.rotateZ(roll);
	renderer.setPixelRatio(width < 600 ? 2 : 1);
	renderer.setSize(width, height);
	renderer.render(scene, camera);
	const copy = new OffscreenCanvas(c.width, c.height);
	copy.getContext('2d').drawImage(c, 0, 0);
	kept.push([name, copy]);
	return encode(copy);
};
/** Everything drawn so far, in columns. */
window.sheet = (columns, wide) => {
	// Each row is as tall as its tallest picture, and none is taller than wide.
	const scale = ([, one]) => Math.min(wide / one.width, wide / one.height);
	const rows = Math.ceil(kept.length / columns);
	const talls = Array.from({ length: rows }, (_, r) => Math.max(...kept.slice(r * columns, (r + 1) * columns).map((one) => one[1].height * scale(one))));
	const all = new OffscreenCanvas(columns * wide, talls.reduce((sum, tall) => sum + tall, 0));
	const pen = all.getContext('2d');
	pen.fillStyle = '#0b0d10';
	pen.fillRect(0, 0, all.width, all.height);
	kept.forEach(([name, one], k) => {
		const row = Math.floor(k / columns);
		const [x, y, by] = [(k % columns) * wide, talls.slice(0, row).reduce((sum, tall) => sum + tall, 0), scale(kept[k])];
		pen.drawImage(one, x, y, one.width * by, one.height * by);
		pen.font = '600 18px system-ui';
		pen.fillStyle = '#98a1a9';
		pen.fillText(name, x + 14, y + 26);
	});
	return encode(all);
};
window.ready = true;
</script>`;

const save = (path, data) => writeFileSync(path, Buffer.from(data, 'base64'));

/** Draws `shots` of the .glb `file` into `outdir`, and all of them into the picture `sheet`. */
export async function stills(file, shots, outdir, { sheet, columns = shots.length > 4 ? 3 : 2 } = {}) {
	mkdirSync(outdir, { recursive: true });
	await withPage(page, { '/model.glb': file }, async (tab) => {
		for (const { joints = {}, ...shot } of shots) save(join(outdir, `${shot.name}.webp`), await tab.evaluate((s) => window.shoot(s), { ...shot, pose: poseOf(joints) }));
		if (sheet) save(sheet, await tab.evaluate((n, w) => window.sheet(n, w), columns, columns === 3 ? 640 : 960));
	});
}

export const assembly = (name) => {
	const folder = resolve(import.meta.dirname, '../assemblies', name);
	return { folder, file: join(folder, readdirSync(folder).find((f) => f.endsWith('.glb'))) };
};

if (import.meta.filename === process.argv[1]) {
	const [name, ...only] = process.argv.slice(2);
	const { folder, file } = assembly(name);
	const { SHOTS } = await import(join(folder, 'shots.mjs'));
	const outdir = join(import.meta.dirname, '.out', name);
	const shots = SHOTS.filter((shot) => !only.length || only.includes(shot.name));
	// A partial run leaves the picture in git alone.
	const renders = join(import.meta.dirname, '../renders');
	mkdirSync(renders, { recursive: true });
	const sheet = only.length ? join(outdir, 'some.webp') : join(renders, `${name}.webp`);
	await stills(file, shots, outdir, { sheet });
	console.log(`${shots.length} pictures, side by side in ${sheet}`);
}
