/**
 * The film of the airbags, in slow motion with a clock, into private/videos/airbags.mp4 and airbags-hu.mp4:
 *
 *   node blender/airbag-film.mjs                      # about five minutes
 *   node blender/airbag-film.mjs --look front 30      # one picture of a scene at that many ms, into .out/films/, to look at
 *
 * What opens comes from assemblies/airbags/open.bin, by airbag-cloth.mjs. Someone has to judge the motion by eye.
 */
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { FILE } from './airbags-open.mjs';
import { withPage } from './browser.mjs';
import { follow } from './couplings.mjs';
import { motions, nodesOf, poseOf, readId } from './motions.mjs';
import { assembly } from './stills.mjs';

const FPS = 30, WIDE = 1920, HIGH = 1080, root = join(import.meta.dirname, '..'), out = join(import.meta.dirname, '.out/films'), videos = join(root, 'private/videos');
const CAR = ['steering-and-suspension', 'steering-wheel', 'dashboard', 'console', 'front-seats', 'middle-row', 'rear-row', 'cabin-trim', 'glass', 'doors', 'body-shell', 'pedals', 'computers'];
const model = (name) => assembly(name).file;

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { dress } from '/materials/dress.mjs';
import { light } from '/materials/lights.mjs';
import { cloth, flaps, read, weave, TEARS } from '/airbag-cloth.mjs';
const renderer = new T.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(${WIDE}, ${HIGH});
renderer.toneMapping = T.NeutralToneMapping;
renderer.toneMappingExposure = 1.25;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.VSMShadowMap;
const { environment, sun } = light(T, renderer, 'studio', { size: 512 });
const scene = new T.Scene();
scene.background = new T.Color('#0e151c');
scene.environment = environment;
scene.add(sun, sun.target);
sun.position.set(1.6, 4, -2.4); sun.target.position.set(0, 1, 0);
sun.castShadow = true;
Object.assign(sun.shadow.camera, { left: -2.4, right: 2.4, top: 2.4, bottom: -2.4, near: 1, far: 9 });
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow, { radius: 5, blurSamples: 16, bias: -0.0004, normalBias: 0.004 });
const camera = new T.PerspectiveCamera(30, ${WIDE / HIGH}, 0.03, 60), car = new T.Group(), rest = new Map();
scene.add(car);
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), names = ${JSON.stringify(CAR)};
const library = (await loader.loadAsync('/materials/light.glb')).scene;
for (const name of names) { const one = (await loader.loadAsync('/m-' + name + '.glb')).scene; one.name = 'file-' + name; dress(one, library); car.add(one); }
car.updateMatrixWorld(true);
for (const pairs of await (await fetch('/joins.json')).json()) for (const [node, onto] of pairs) { const [a, b] = [car.getObjectByName(node), car.getObjectByName(onto)]; if (a && b) b.attach(a); }
car.traverse((one) => { if (one.isMesh) { const clear = one.material.transparent || one.material.transmission; one.castShadow = one.receiveShadow = !clear; one.frustumCulled = !one.isSkinnedMesh; } });
car.updateMatrixWorld(true);
const bags = read(await (await fetch('/open.bin')).arrayBuffer());
const nylon = new T.MeshPhysicalMaterial({ map: weave(T, (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h })), roughness: 0.85, sheen: 0.4, side: T.DoubleSide });
const all = {};
for (const [id, right] of [['driver'], ['passenger'], ['knee'], ['side'], ['side', true], ['curtain'], ['curtain', true]]) {
	const one = cloth(T, bags[id], nylon, { mirrored: right });
	one.mesh.castShadow = one.mesh.receiveShadow = true;
	scene.add(one.mesh);
	const parts = [one];
	if (TEARS[id]) {
		const node = car.getObjectByName(TEARS[id].node), list = [];
		node.traverse((mesh) => { if (!mesh.isMesh) return; for (let up = mesh; up !== node.parent; up = up.parent) if (up !== node && /-(bag|inflator)$/.test(up.name)) return; list.push(mesh); });
		const cover = flaps(T, list.map((mesh) => ({ geometry: mesh.geometry, matrix: mesh.matrixWorld, material: mesh.material })), id);
		cover.group.traverse((mesh) => (mesh.castShadow = mesh.receiveShadow = true));
		scene.add(cover.group);
		all[id + '-cover'] = { cover, list };
	}
	all[id + (right ? '-right' : '')] = one;
}
// White powder, from where each cover tears: soft balls that grow and fade.
const soft = (() => { const one = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), p = one.getContext('2d'), g = p.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); p.fillStyle = g; p.fillRect(0, 0, 128, 128); return new T.CanvasTexture(one); })();
const PUFFS = { driver: [0.37, 1.02, 0.36], passenger: [-0.4, 1.14, 0.88], knee: [0.3, 0.73, 0.66], side: [0.62, 0.86, 0.02], curtain: [0.56, 1.36, -0.4] };
const dust = Object.entries(PUFFS).map(([id, at]) => ({ id, at, balls: Array.from({ length: 9 }, (_, k) => { const one = new T.Sprite(new T.SpriteMaterial({ map: soft, transparent: true, depthWrite: false })); one.userData.way = [Math.sin(k * 2.4), Math.cos(k * 1.7), Math.sin(k * 4.1)]; scene.add(one); return one; }) }));
// Where the folded ones lie, over everything.
const glow = new T.MeshBasicMaterial({ color: '#c3adff', transparent: true, opacity: 0.8, depthTest: false, depthWrite: false }), marks = [];
for (const name of ['wheel-airbag-bag', 'passenger-airbag-bag', 'knee-airbag-bag', 'front-seat-left-airbag-bag', 'front-seat-right-airbag-bag', 'curtain-airbag-bag-left', 'curtain-airbag-bag-right'])
	car.getObjectByName(name)?.traverse((mesh) => { if (!mesh.isMesh) return; const one = new T.Mesh(mesh.geometry, glow); one.matrixAutoUpdate = false; one.matrix.copy(mesh.matrixWorld); one.renderOrder = 9; scene.add(one); marks.push(one); });
window.hide = (list) => { const test = new RegExp(list); car.traverse((one) => { if (one.name) one.visible = !test.test(one.name); }); };
const flat = Object.assign(document.createElement('canvas'), { width: ${WIDE}, height: ${HIGH} }), pen = flat.getContext('2d');
const wide = (text, size, weight) => { pen.font = weight + ' ' + size + 'px system-ui'; return pen.measureText(text).width; };
const print = (text, x, y, size, color = '#ffffff', weight = 500) => { pen.font = weight + ' ' + size + 'px system-ui'; pen.fillStyle = color; pen.fillText(text, x, y); };
/** ms: { bag: since its spark }, and whichever isn't named stays folded. */
window.frame = ({ ms = {}, pose = {}, view, mark = 0, texts }) => {
	for (const [name, one] of Object.entries(all)) {
		if (one.cover) { const t = ms[name.replace('-cover', '')] ?? -1, on = t > 0; one.cover.group.visible = on; one.cover.set(t); one.list.forEach((mesh) => mesh.layers.set(on ? 5 : 0)); }
		else one.set(ms[name] ?? -1);
	}
	for (const { id, at, balls } of dust) balls.forEach((one, k) => {
		const t = ms[id] ?? -1, grow = 1 - Math.exp(-Math.max(t, 0) / 90);
		one.visible = t > 4;
		one.position.set(...at.map((v, a) => v + one.userData.way[a] * 0.26 * grow + (a === 1 ? 0.05 * grow : 0)));
		one.scale.setScalar(0.08 + 0.5 * grow);
		one.material.opacity = 0.34 * Math.min(Math.max(t - 4, 0) / 12, 1) * Math.exp(-Math.max(t - 40, 0) / 900) * (id === 'curtain' ? 0.35 : 1);
	});
	for (const one of marks) one.visible = mark > 0;
	glow.opacity = 0.85 * mark;
	for (const [name, { turn, about = [1, 0, 0], slide = [0, 0, 0] }] of Object.entries(pose)) {
		const node = car.getObjectByName(name);
		if (!node) continue;
		if (!rest.has(name)) rest.set(name, [node.position.clone(), node.quaternion.clone()]);
		const [p, q] = rest.get(name);
		node.position.copy(p).add(new T.Vector3(...slide));
		if (turn === undefined) node.quaternion.copy(q); else node.quaternion.setFromAxisAngle(new T.Vector3(...about), (turn * Math.PI) / 180);
	}
	camera.fov = view.fov;
	camera.updateProjectionMatrix();
	camera.position.set(...view.from);
	camera.lookAt(...view.at);
	renderer.render(scene, camera);
	return texts.map(({ title, line, clock, small, foot }) => {
		pen.drawImage(c, 0, 0);
		for (const [y, h, from, to] of [[0, 230, 0.8, 0], [${HIGH} - 130, 130, 0, 0.8]]) { const g = pen.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, 'rgba(8,12,16,' + from + ')'); g.addColorStop(1, 'rgba(8,12,16,' + to + ')'); pen.fillStyle = g; pen.fillRect(0, y, ${WIDE}, h); }
		print(title, 64, 98, 52, '#ffffff', 700);
		print(line, 64, 160, 38, '#dbe2e8');
		if (clock) { print(clock, ${WIDE} - 64 - wide(clock, 72, 700), 108, 72, '#ffffff', 700); print(small, ${WIDE} - 64 - wide(small, 30, 500), 156, 30, '#c4ced6'); }
		print(foot, 64, ${HIGH} - 40, 28, '#a9b5be');
		return flat.toDataURL('image/jpeg', 0.95).slice(23);
	});
};
window.ready = true;
</script>`;

/** Belts around whoever would sit there. \`tight\`: 0 to 1. What bows over a lap goes flat, and the reel winds back. */
const BUCKLED = 647;
function belts(tight) {
	const all = motions(), given = {};
	for (const side of ['left', 'right']) given[`front-belt-${side}-pull`] = BUCKLED;
	const values = follow(given);
	for (const side of ['left', 'right']) {
		values[`front-belt-${side}-lap-turn`] = 96 - 46 * tight;
		values[`front-belt-${side}-upper-turn`] = 55 - 25 * tight;
		values[`front-belt-${side}-lower-turn`] = 88 - 38 * tight;
		values[`front-belt-${side}-reel-spool-turn`] -= 220 * tight;
	}
	return poseOf(Object.fromEntries(Object.entries(values).filter(([id]) => id.startsWith('front-belt') && nodesOf(all.get(readId(id).name) ?? {}).length)), all);
}

const FAR = { front: { from: [-1.75, 1.72, -0.95], at: [0.02, 0.98, 0.42], fov: 40 }, side: { from: [1.95, 1.55, 1.15], at: [0.42, 1.0, -0.3], fov: 46 }, all: { from: [-2.6, 3.1, -2.9], at: [0, 0.85, -0.35], fov: 33 }, wheel: { from: [0.98, 1.36, -0.02], at: [0.36, 1.0, 0.5], fov: 44 }, seat: { from: [0.37, 1.27, -0.1], at: [0.37, 0.95, 0.9], fov: 62 } };
/** Whatever stands between the camera and the bags. The shell is one piece, so it goes as a whole. */
const OPEN = 'body-shell|curtain-airbag|^(look-)?(middle|front)-belt-(center|roof)|grip|coat-hook|roof-pad|glass-on-tailgate|rear-window';
const HIDE = { front: `${OPEN}|(front|rear)-door.*-right|headlining|visor|lamp|pillar-.*-right|quarter-.*-right|front-pane-right|front-belt-right|middle-belt|glass-right|sill-plate.*right|kick-panel-right`, side: `${OPEN}|(front|rear)-door.*-left|headlining|visor|pillar-.*-left|quarter-.*-left|front-pane-left|middle-belt|sill-plate|front-belt-left-(reel|guide|adjuster)|room-lamp|map-lamp` };
HIDE.all = `${HIDE.front}|windshield|(front|rear)-door`; HIDE.wheel = HIDE.side; HIDE.seat = '^$';

const spark = Object.fromEntries(['driver', 'passenger', 'knee', 'side', 'curtain'].map((id) => [id, 0]));
const files = () => {
	mkdirSync(out, { recursive: true });
	const raw = gunzipSync(readFileSync(FILE)), bin = join(out, 'open.bin');
	writeFileSync(bin, raw);
	for (const { id, spark: at } of JSON.parse(raw.subarray(4, 4 + raw.readUInt32LE(0)).toString())) spark[id] = at;
	const joins = join(out, 'airbag-joins.json');
	writeFileSync(joins, JSON.stringify(CAR.flatMap((name) => { const file = join(assembly(name).folder, 'joins.json'); return existsSync(file) ? Object.values(JSON.parse(readFileSync(file, 'utf8'))).map((pairs) => Object.entries(pairs)) : []; })));
	return { ...Object.fromEntries(CAR.map((name) => [`/m-${name}.glb`, model(name)])), '/airbag-cloth.mjs': join(import.meta.dirname, 'airbag-cloth.mjs'), '/open.bin': bin, '/joins.json': joins };
};
const since = (ids, t) => Object.fromEntries(ids.flatMap((id) => (t > spark[id.replace('-right', '')] ? [[id, t - spark[id.replace('-right', '')]]] : [])));
const FRONT = ['driver', 'passenger', 'knee'], SIDE = ['side', 'curtain'];

if (process.argv[2] === '--look') {
	const shots = process.argv.slice(3), list = [];
	for (let k = 0; k < shots.length; k += 3) list.push(shots.slice(k, k + 3));
	await withPage(page, files(), async (tab) => {
		for (const [name, which, at] of list) {
			await tab.evaluate((one) => window.hide(one), HIDE[name]);
			const ids = which === 'front' ? FRONT : which === 'side' ? SIDE : which === 'all' ? [...FRONT, ...SIDE, 'side-right', 'curtain-right'] : which.split('+');
			const [jpg] = await tab.evaluate((one) => window.frame(one), { ms: since(ids, +at), pose: belts(1), view: FAR[name], mark: +at === 0 ? 1 : 0, texts: [{ title: name, line: '', clock: `${at} ms`, small: '', foot: '' }] });
			writeFileSync(join(out, `look-${name}-${which}-${at}.jpg`), Buffer.from(jpg, 'base64'));
		}
	});
}
