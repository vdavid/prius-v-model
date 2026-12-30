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
// Black belts on black seats: the driver's is marked, as long as it's what the film is about.
const webbing = [];
for (const name of ['chest', 'lap', 'shoulder', 'upper', 'lower', 'low']) car.getObjectByName('front-belt-left-' + name)?.traverse((mesh) => mesh.isMesh && webbing.push([mesh, mesh.material]));
car.traverse((mesh) => mesh.isSkinnedMesh && /front-belt-left/.test(mesh.name + mesh.parent?.name) && webbing.push([mesh, mesh.material]));
const violet = new T.MeshStandardMaterial({ color: '#b9a2ff', roughness: 0.7, side: T.DoubleSide });
window.belt = (on) => webbing.forEach(([mesh, own]) => (mesh.material = on ? violet : own));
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
		values[`front-belt-${side}-lap-turn`] = 96 - 26 * tight;
		values[`front-belt-${side}-upper-turn`] = 55 - 25 * tight;
		values[`front-belt-${side}-lower-turn`] = 88 - 38 * tight;
		values[`front-belt-${side}-reel-spool-turn`] -= 220 * tight;
	}
	return poseOf(Object.fromEntries(Object.entries(values).filter(([id]) => id.startsWith('front-belt') && nodesOf(all.get(readId(id).name) ?? {}).length)), all);
}

const FAR = { belt: { from: [0.95, 1.4, 0.95], at: [0.36, 0.86, -0.02], fov: 40 }, front: { from: [-1.7, 1.75, -0.8], at: [0.02, 1.0, 0.5], fov: 36 }, side: { from: [1.95, 1.55, 1.15], at: [0.42, 1.0, -0.3], fov: 46 }, all: { from: [-2.6, 3.1, -2.9], at: [0, 0.85, -0.35], fov: 33 }, wheel: { from: [0.98, 1.36, -0.02], at: [0.36, 1.0, 0.5], fov: 44 }, seat: { from: [0.37, 1.27, -0.1], at: [0.37, 0.95, 0.9], fov: 62 } };
/** Whatever stands between the camera and the bags. The shell is one piece, so it goes as a whole. */
const OPEN = 'body-shell|curtain-airbag|^(look-)?(middle|front)-belt-(center|roof)|grip|coat-hook|roof-pad|glass-on-tailgate|rear-window';
const HIDE = { front: `${OPEN}|(front|rear)-door.*-right|headlining|visor|lamp|pillar-.*-right|quarter-.*-right|front-pane-right|front-belt-right|middle-belt|glass-right|sill-plate.*right|kick-panel-right`, side: `${OPEN}|(front|rear)-door.*-left|headlining|visor|pillar-.*-left|quarter-.*-left|front-pane-left|middle-belt|sill-plate|front-belt-left-(reel|guide|adjuster)|room-lamp|map-lamp` };
HIDE.all = `${HIDE.front}|windshield|(front|rear)-door`; HIDE.wheel = HIDE.belt = HIDE.side; HIDE.seat = '^$';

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

const smooth = (t) => t * t * (3 - 2 * t);
/** Seconds of film, from and to which ms, and what it says. `ids`: which bags open. */
const STORY = [
	{ view: 'all', s: 6.5, mark: true, en: ['Seven airbags', 'Folded away: driver, passenger, the driver’s knees, two in the seats, two above the windows'], hu: ['Hét légzsák', 'Összehajtva: a vezetőé, az utasé, egy a vezető térdénél, kettő az ülésekben, kettő az ablakok fölött'] },
	{ view: 'belt', s: 3.5, ms: [0, 10], en: ['A hit from the front', 'Like 25 km/h into a wall. Sensors watch how fast the car loses speed'], hu: ['Ütközés elölről', 'Mintha 25 km/h-val falnak menne. Az érzékelők azt figyelik, milyen gyorsan lassul az autó'] },
	{ view: 'belt', s: 4, ms: [10, 17], tight: true, en: ['The belts go first', 'A small charge winds in their slack. The airbags only help them'], hu: ['Először az övek', 'Egy kis töltet feltekeri, ami laza belőlük. A légzsák csak segít nekik'] },
	{ view: 'front', s: 6.5, ms: [14, 30], ids: FRONT, en: ['The covers tear', 'Tablets burn in a steel can, and their gas unfolds the bag'], hu: ['Felszakadnak a burkolatok', 'Tabletták égnek el egy acéldobozban, és a gázuk kihajtja a zsákot'] },
	{ view: 'front', s: 7, ms: [30, 62], ids: FRONT, en: ['Full in 30 milliseconds', 'The passenger’s starts later, since it’s farther away. A blink takes 100 or more'], hu: ['30 ezredmásodperc alatt tele', 'Az utasé később indul, mert messzebb van. Egy pislogás legalább 100'] },
	{ view: 'wheel', s: 5, ms: [62, 260], ids: FRONT, en: ['And soft right away', 'Vents at the back let the gas out. That’s what makes it a cushion, and no ball'], hu: ['És rögtön puha', 'Hátul nyílások engedik ki a gázt. Ettől lesz párna, és nem labda'] },
	{ view: 'seat', s: 5, ms: [260, 3800], ids: FRONT, en: ['Then it hangs down', 'So one can see again'], hu: ['Aztán lelóg', 'Így megint ki lehet látni'] },
	{ view: 'side', s: 7.5, ms: [2, 30], ids: SIDE, en: ['A hit from the side', 'There’s only a hand’s width of room, so these are full in half the time'], hu: ['Ütközés oldalról', 'Itt csak tenyérnyi a hely, ezért ezek fele annyi idő alatt telnek meg'] },
	{ view: 'side', s: 4.5, ms: [30, 3800], ids: SIDE, en: ['The curtain stays full', 'It has no vents, and reaches past the third row'], hu: ['A függöny tele marad', 'Nincs rajta nyílás, és a harmadik sor mögé ér'] },
	{ view: 'all', s: 5, ms: [3800, 3900], ids: [...FRONT, ...SIDE, 'side-right', 'curtain-right'], en: ['Each opens only once', 'And only the ones that help: a hit from behind opens none'], hu: ['Mindegyik csak egyszer nyílik', 'És csak az, amelyik segít: hátulról jövő ütközésnél egyik sem'] }
];
const FOOT = { en: 'An illustration, no crash simulation. Times as published for ordinary cars, shapes and tear lines partly guessed', hu: 'Szemléltetés, nem ütközési szimuláció. Az idők átlagos autók közzétett adatai, az alakok és a szakadási vonalak részben becslések' };
const slow = (rate) => +(1 / rate).toPrecision(2);
const clock = (t, hu) => { const text = t < 1000 ? `${Math.floor(t)} ms` : `${(t / 1000).toFixed(1)} s`; return hu ? text.replace('.', ',') : text; };

async function film() {
	mkdirSync(videos, { recursive: true });
	const names = ['airbags', 'airbags-hu'].map((name) => join(videos, `${name}.mp4`));
	const makers = names.map((file) => { const maker = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-threads', '4', '-preset', 'medium', '-crf', '19', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] }); return { maker, done: once(maker, 'exit') }; });
	let made = 0;
	await withPage(page, files(), async (tab) => {
		for (const { view, s, ms, ids = [], mark, tight, en, hu } of STORY) {
			await tab.evaluate((one, on) => (window.hide(one), window.belt(on)), HIDE[view], view === 'belt');
			const many = Math.round(s * FPS), { from, at, fov } = FAR[view];
			for (let k = 0; k < many; k++) {
				const by = k / many, range = ms && ms[1] / Math.max(ms[0], 1) > 8 && ms[1] > 1000;
				// Milliseconds go by evenly, and seconds ever faster.
				const t = ms ? (range ? ms[0] * (ms[1] / ms[0]) ** by : ms[0] + (ms[1] - ms[0]) * by) : 0;
				const turn = (view === 'all' ? 0.5 : 0.07) * (by - 0.5), [x, z] = [from[0] - at[0], from[2] - at[2]];
				const seen = view === 'seat' ? from : [at[0] + x * Math.cos(turn) + z * Math.sin(turn), from[1], at[2] - x * Math.sin(turn) + z * Math.cos(turn)];
				const rate = ms ? ((ms[1] - ms[0]) / 1000 / s) * (range ? 0 : 1) : 0;
				const texts = [en, hu].map(([title, line], n) => ({ title, line, clock: ms && !(view === 'all') ? clock(t, n) : '', small: rate ? (n ? `${slow(rate)}× lassítás` : `slowed down ${slow(rate)}×`) : range ? (n ? 'gyorsítva' : 'speeding up') : '', foot: FOOT[n ? 'hu' : 'en'] }));
				const both = await tab.evaluate((one) => window.frame(one), { ms: since(ids, t), pose: belts(tight ? smooth(Math.min(by * 1.6, 1)) : t > 14 ? 1 : 0), view: { from: seen, at, fov }, mark: mark ? smooth(Math.min(by * 6, 1)) * (0.75 + 0.25 * Math.sin(by * 14)) : 0, texts });
				for (const [n, { maker }] of makers.entries()) {
					const jpg = Buffer.from(both[n], 'base64');
					if (n === 1 && k === Math.floor(many * 0.7)) writeFileSync(join(out, `airbags-hu-${made}.jpg`), jpg);
					if (!maker.stdin.write(jpg)) await once(maker.stdin, 'drain');
				}
			}
			made++;
		}
	});
	for (const [n, { maker, done }] of makers.entries()) {
		maker.stdin.end();
		if ((await done)[0]) throw new Error('ffmpeg failed');
		console.log(`${names[n]}: ${STORY.reduce((sum, { s }) => sum + s, 0)} seconds`);
	}
}

if (process.argv[2] !== '--look') await film();
else {
	const shots = process.argv.slice(3), list = [];
	for (let k = 0; k < shots.length; k += 3) list.push(shots.slice(k, k + 3));
	await withPage(page, files(), async (tab) => {
		for (const [name, which, at] of list) {
			await tab.evaluate((one, on) => (window.hide(one), window.belt(on)), HIDE[name], name === 'belt');
			const ids = which === 'front' ? FRONT : which === 'side' ? SIDE : which === 'all' ? [...FRONT, ...SIDE, 'side-right', 'curtain-right'] : which.split('+');
			const [jpg] = await tab.evaluate((one) => window.frame(one), { ms: since(ids, +at), pose: belts(1), view: FAR[name], mark: +at === 0 ? 1 : 0, texts: [{ title: name, line: '', clock: `${at} ms`, small: '', foot: '' }] });
			writeFileSync(join(out, `look-${name}-${which}-${at}.jpg`), Buffer.from(jpg, 'base64'));
		}
	});
}
