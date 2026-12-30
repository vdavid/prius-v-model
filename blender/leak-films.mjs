/**
 * Films of what leaks.mjs found, for people: `node blender/leaks.mjs engine-coolant cylinders --video`. They go to private/videos/.
 *
* `--public` makes them for people outside: captions in Hungarian, in private/videos/hu/.
 *
 * A system with a `flow` fills from its pump on, in the order in which the fluid gets everywhere, and then stripes run along the same way.
 * Any other system's film fills its rooms one after the other in order of use, each from its lowest place up with a level surface. A cylinder's
 * film turns the crank twice, and colors what the fluid reaches from the middle of the cylinder in each pose. Both show what's
 * connected, and no speed of a real flow.
 */
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { withPage } from './browser.mjs';
import { follow } from './couplings.mjs';
import { drawn } from './leak-pictures.mjs';
import { CYLINDERS, SYSTEMS } from './leak-systems.mjs';
import { cylinderParts, out, wanted } from './leaks.mjs';
import { motions, nodesOf, poseOf, readId } from './motions.mjs';
import { scene } from './scene.mjs';
import { assembly } from './stills.mjs';
import { Grid, KIND, skin } from './voxels.mjs';

const videos = join(import.meta.dirname, '../private/videos');
let hu = false;
export const speak = (lang) => (hu = lang === 'hu');
const say = (en, magyar) => (hu ? magyar : en);
const number = (v, digits) => (hu ? v.toFixed(digits).replace('.', ',') : v.toFixed(digits));
const FPS = 30, WIDE = 1920, HIGH = 1080;

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const renderer = new T.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(${WIDE}, ${HIGH});
renderer.localClippingEnabled = true;
renderer.toneMapping = T.NeutralToneMapping;
const scene = new T.Scene();
scene.background = new T.Color('#0e151c');
scene.environment = new T.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const sun = new T.DirectionalLight('#ffffff', 2);
sun.position.set(-1, 3, 2);
scene.add(sun);
const camera = new T.PerspectiveCamera(24, ${WIDE / HIGH}, 0.05, 60);
const pack = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/model.glb')).scene;
scene.add(pack);
const flat = document.createElement('canvas');
Object.assign(flat, { width: ${WIDE}, height: ${HIGH} });
const pen = flat.getContext('2d');
/** See-through, brighter where one looks along the surface, as on an x-ray. */
const ghost = (color, strength) => new T.ShaderMaterial({
	uniforms: { color: { value: new T.Color(color) }, strength: { value: strength } }, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, clipping: true,
	vertexShader: '#include <common>\\n#include <skinning_pars_vertex>\\n#include <clipping_planes_pars_vertex>\\nvarying vec3 n; varying vec3 v; void main() { vec3 transformed = position; vec3 objectNormal = normal;\\n#include <skinbase_vertex>\\n#include <skinnormal_vertex>\\n#include <skinning_vertex>\\nn = normalMatrix * objectNormal; vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0); v = -mvPosition.xyz; gl_Position = projectionMatrix * mvPosition;\\n#include <clipping_planes_vertex>\\n}',
	fragmentShader: '#include <clipping_planes_pars_fragment>\\nuniform vec3 color; uniform float strength; varying vec3 n; varying vec3 v; void main() {\\n#include <clipping_planes_fragment>\\nfloat edge = 1.0 - abs(dot(normalize(n), normalize(v))); gl_FragColor = vec4(color, strength * (0.12 + pow(edge, 2.5))); }'
});
const each = (name, change) => { const all = []; pack.getObjectByName(name)?.traverse((one) => one.isMesh && all.push(one)); all.forEach(change); };
const wide = (text, size, weight = 500) => { pen.font = weight + ' ' + size + 'px system-ui'; return pen.measureText(text).width; };
const print = (text, x, y, size, color = '#ffffff', weight = 500) => { pen.font = weight + ' ' + size + 'px system-ui'; pen.fillStyle = color; pen.fillText(text, x, y); };
const words = ({ title, step, side, big, small, keys, foot }) => {
	pen.drawImage(c, 0, 0);
	print(title, 64, 100, 54, '#ffffff', 700);
	print(step, 64, 160, 36, side ?? '#c4ced6');
	print(big, ${WIDE} - 64 - wide(big, 64, 700), 104, 64, '#ffffff', 700);
	print(small, ${WIDE} - 64 - wide(small, 30), 152, 30, '#c4ced6');
	let x = 64;
	for (const [color, text] of keys) {
		pen.fillStyle = color;
		pen.beginPath();
		pen.arc(x + 12, ${HIGH} - 107, 12, 0, 7);
		pen.fill();
		print(text, x + 36, ${HIGH} - 96, 30);
		x += 76 + wide(text, 30);
	}
	print(foot, 64, ${HIGH} - 44, 28, '#93a1ac');
	return flat.toDataURL('image/jpeg', 0.95).slice(23);
};
/** aside: how far right and down of the middle it's drawn, in pixels, so that it stays clear of the words. */
const look = ({ from, at, fov, aside = [150, 70] }, turn) => {
	camera.fov = fov;
	camera.setViewOffset(${WIDE}, ${HIGH}, -aside[0], -aside[1], ${WIDE}, ${HIGH});
	camera.updateProjectionMatrix();
	const way = new T.Vector3(...from).sub(new T.Vector3(...at)).applyAxisAngle(new T.Vector3(0, 1, 0), turn);
	camera.position.copy(way.add(new T.Vector3(...at)));
	camera.lookAt(...at);
};

// ---- A system: rooms with a level that rises.
const planes = {}, drops = [];
const run = { value: 0 }, clock = { value: 0 }, going = { value: 0 };
/** Shows its cubes up to a share of the way, bright at the front, and stripes that go along it. uv: that share, and how far it has come in m. */
const running = (color, wave) => new T.ShaderMaterial({
	uniforms: { run, clock, going, color: { value: new T.Color(color) }, wave: { value: wave } }, side: T.DoubleSide,
	vertexShader: 'varying vec2 at; varying vec3 n; void main() { at = uv; n = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
	fragmentShader: 'uniform float run, clock, going, wave; uniform vec3 color; varying vec2 at; varying vec3 n; void main() { if (at.x > run) discard; float front = smoothstep(run - 0.018, run, at.x) * step(run, 0.9999); float stripe = going * pow(0.5 + 0.5 * sin(6.2832 * (at.y / wave - clock * 0.9)), 5.0); float light = 0.45 + 0.6 * abs(n.y * 0.55 + n.z * 0.75); gl_FragColor = vec4(mix(color * light, vec3(1.0), clamp(0.85 * front + 0.6 * stripe, 0.0, 0.9)), 1.0);\\n#include <colorspace_fragment>\\n}'
});
window.system = ({ rooms, spots, hide, ours, others, blocks, color, size, drips, flow, wave, level }) => {
	glowSize = size;
	pack.traverse((one) => { if (one.isMesh) one.material = ghost('#5f7f96', 0.05); });
	for (const name of ours) each(name, (one) => (one.material = ghost('#8fc3e6', 0.28)));
	for (const name of blocks) { const material = ghost('#9fb4c2', 0.3); each(name, (one) => (one.material = material)); pack.getObjectByName(name).userData.block = material; }
	for (const name of hide) each(name, (one) => (one.visible = false));
	if (flow) each('leak-flow', (one) => (one.material = running(color, wave)));
	if (flow && !level) { for (const room of rooms) each('leak-room-' + room, (one) => (one.visible = false)); rooms = []; }
	for (const room of rooms) {
		planes[room] = new T.Plane(new T.Vector3(0, -1, 0), -10);
		const clippingPlanes = [planes[room]];
		each('leak-room-' + room, (one) => {
			one.material = new T.MeshPhysicalMaterial({ color, roughness: 0.25, clearcoat: 0.6, clippingPlanes, emissive: color, emissiveIntensity: 0.25 });
			// The inner side of what's cut off is where one sees the surface from above.
			one.parent.add(Object.assign(new T.Mesh(one.geometry, new T.MeshBasicMaterial({ color: new T.Color(color).lerp(new T.Color('#ffffff'), 0.45), side: T.BackSide, clippingPlanes }))));
		});
	}
	spots.forEach(({ at }, k) => {
		each('leak-spot-' + k, (one) => { one.material = new T.MeshBasicMaterial({ color: '#ff1408', depthTest: false, transparent: true }); one.renderOrder = 10; one.visible = false; });
		const halo = new T.Sprite(new T.SpriteMaterial({ map: glow(), blending: T.AdditiveBlending, depthTest: false, transparent: true }));
		halo.renderOrder = 9;
		halo.position.set(...at);
		halo.visible = false;
		scene.add(halo);
		const set = Array.from({ length: drips ? 5 : 0 }, () => { const one = new T.Mesh(new T.SphereGeometry(0.004, 10, 8), new T.MeshBasicMaterial({ color })); one.visible = false; scene.add(one); return one; });
		drops.push({ halo, set, at });
	});
};
let glowing, glowSize = 0.1;
const glow = () => {
	if (glowing) return glowing;
	const one = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), p = one.getContext('2d'), g = p.createRadialGradient(64, 64, 0, 64, 64, 64);
	g.addColorStop(0, 'rgba(255,90,60,1)'); g.addColorStop(0.3, 'rgba(255,40,20,0.5)'); g.addColorStop(1, 'rgba(255,0,0,0)');
	p.fillStyle = g; p.fillRect(0, 0, 128, 128);
	return (glowing = new T.CanvasTexture(one));
};
window.systemFrame = ({ levels, leaking, blocked, now, view, turn, time, text, flowed = [0, 0] }) => {
	[run.value, going.value] = flowed;
	clock.value = time;
	for (const [room, y] of Object.entries(levels)) if (planes[room]) planes[room].constant = y;
	for (const [name, state] of Object.entries(blocked)) {
		const material = pack.getObjectByName(name)?.userData.block;
		if (material) (material.uniforms.color.value.set('#ff8a1f'), (material.uniforms.strength.value = now.includes(name) ? 0.75 + 0.35 * Math.sin(time * 9) : 0.2 * state));
	}
	drops.forEach(({ halo, set, at }, k) => {
		const since = leaking[k];
		halo.visible = since !== undefined;
		each('leak-spot-' + k, (one) => (one.visible = halo.visible));
		if (halo.visible) halo.scale.setScalar(glowSize * (1 + 0.2 * Math.sin(time * 6 + k)));
		set.forEach((one, n) => {
			const t = halo.visible ? time - since - n * 0.16 : -1;
			const u = ((t % 0.8) + 0.8) % 0.8;
			one.visible = t > 0;
			one.position.set(at[0], at[1] - 0.6 * u * u, at[2]);
		});
	});
	look(view, turn);
	renderer.render(scene, camera);
	return words(text);
};

// ---- A cylinder: metal cut through its middle, moving, and the gas in it.
let gas, gasInside, dots;
window.cylinder = ({ matrix, cut, keep, solid }) => {
	const group = new T.Group();
	group.matrixAutoUpdate = false;
	group.matrix.fromArray(matrix);
	scene.add(group);
	group.add(pack);
	const planes = [new T.Plane(new T.Vector3(1, 0, 0), -cut[0]), new T.Plane(new T.Vector3(-1, 0, 0), cut[1])];
	pack.traverse((one) => { if (one.isMesh) one.visible = false; });
	for (const [name, color] of Object.entries(keep)) each(name, (one) => {
		one.visible = true;
		const sharp = solid.includes(name);
		const own = sharp ? [new T.Plane(new T.Vector3(1, 0, 0), 0.046), planes[1]] : planes;
		one.material = new T.MeshStandardMaterial({ color, metalness: sharp ? 0.75 : 0.35, roughness: 0.42, clippingPlanes: own });
		one.add(new T.Mesh(one.geometry, new T.MeshBasicMaterial({ color: new T.Color(color).multiplyScalar(0.42), side: T.BackSide, clippingPlanes: own })));
	});
	gas = new T.Mesh(new T.BufferGeometry(), new T.MeshStandardMaterial({ transparent: true, opacity: 0.5, roughness: 0.6, depthWrite: false, clippingPlanes: [planes[0]] }));
	gasInside = new T.Mesh(gas.geometry, new T.MeshBasicMaterial({ transparent: true, opacity: 0.55, side: T.BackSide, clippingPlanes: [planes[0]] }));
	dots = new T.Points(new T.BufferGeometry(), new T.PointsMaterial({ size: 0.0028, color: '#ffffff', transparent: true, opacity: 0.95, depthTest: false }));
	scene.add(gasInside, gas, dots);
};
const rest = new Map();
window.cylinderFrame = async ({ pose, mesh, color, points, view, turn, text }) => {
	for (const [name, { turn: by, about = [1, 0, 0], slide = [0, 0, 0], scale = [1, 1, 1] }] of Object.entries(pose)) {
		const node = pack.getObjectByName(name);
		if (!node) continue;
		if (!rest.has(name)) rest.set(name, [node.position.clone(), node.quaternion.clone(), node.scale.clone()]);
		const [p, q, s] = rest.get(name);
		node.position.copy(p).add(new T.Vector3(...slide));
		if (by === undefined) node.quaternion.copy(q); else node.quaternion.setFromAxisAngle(new T.Vector3(...about), (by * Math.PI) / 180);
		node.scale.copy(s).multiply(new T.Vector3(...scale));
	}
	if (mesh !== undefined) {
		const raw = await (await fetch('/gas-' + mesh)).arrayBuffer();
		const [n, m] = new Uint32Array(raw, 0, 2);
		const next = new T.BufferGeometry();
		next.setAttribute('position', new T.BufferAttribute(new Float32Array(raw, 8, n), 3));
		next.setIndex(new T.BufferAttribute(new Uint32Array(raw, 8 + n * 4, m), 1));
		next.computeVertexNormals();
		gas.geometry.dispose();
		gas.geometry = gasInside.geometry = next;
	}
	gas.material.color.set(color);
	gasInside.material.color.set(color);
	gas.material.emissive.set(color);
	gas.material.emissiveIntensity = 0.35;
	dots.geometry.dispose();
	dots.geometry = new T.BufferGeometry();
	dots.geometry.setAttribute('position', new T.BufferAttribute(Float32Array.from(points), 3));
	look(view, turn);
	renderer.render(scene, camera);
	return words(text);
};
window.ready = true;
</script>`;

/** Hands frames to ffmpeg as they come, so none lie on the disk. A few of them also go to `.out/leaks/` to look at. */
async function filmed(name, files, setup, frames) {
	const folder = hu ? join(videos, 'hu') : videos;
	mkdirSync(folder, { recursive: true });
	const file = join(folder, `${name}.mp4`);
	const maker = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-threads', '4', '-preset', 'medium', '-crf', '19', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] });
	const done = once(maker, 'exit');
	await withPage(page, files, async (tab) => {
		await setup(tab);
		let k = 0;
		for (const [method, frame] of frames) {
			const jpg = Buffer.from(await tab.evaluate((m, f) => window[m](f), method, frame), 'base64');
			if (k % Math.ceil(frames.length / 6) === Math.ceil(frames.length / 12)) writeFileSync(join(out, `${name}-frame-${k}.jpg`), jpg);
			if (!maker.stdin.write(jpg)) await once(maker.stdin, 'drain');
			k++;
		}
	});
	maker.stdin.end();
	const [code] = await done;
	if (code) throw new Error('ffmpeg failed');
	console.log(`${file}: ${(frames.length / FPS).toFixed(1)} seconds`);
}

const amount = (liters) => (liters < 0.95 ? `${Math.round(liters * 1000)} ml` : `${number(liters, 1)} l`);
const FOOT = () => say('Shows what is connected, and in which order it fills. No real flow speed.', 'Azt mutatja, hogy mi mivel van összekötve, és milyen sorrendben telik meg. Az áramlás sebessége nem valós.');
/** What's said about each system in Hungarian: its title, what flows, and its places. */
const MAGYAR = {
	'engine-coolant': ['A motor hűtőköre', 'hűtőfolyadék', {
		'pump chamber': 'vízpumpa', 'water around the cylinders': 'a hengerek körül', 'water room of the head': 'hengerfej', 'hose at the head': 'kilépés a hengerfejből', 'steel pipe': 'fémcső a hűtő felé', 'radiator, upper hose': 'felső hűtőcső', 'radiator, left tank': 'hűtő, bal oldal',
		'radiator\'s tubes': 'a hűtő csövei', 'radiator, right tank': 'hűtő, jobb oldal', 'radiator, lower hose': 'alsó hűtőcső', tank: 'kiegyenlítőtartály', 'heater core, lower tank': 'fűtőradiátor', 'heater core\'s tubes': 'fűtőradiátor', 'hose from the engine': 'cső a fűtéshez', 'steel pipe down': 'fűtéscsövek',
		'hose to the heat recovery': 'cső a kipufogóhoz', 'heat recovery in the exhaust': 'hővisszanyerő a kipufogóban', 'thermostat housing': 'termosztát', 'exhaust gas cooler': 'EGR-hűtő' }],
	'hybrid-coolant': ['A hibrid rendszer hűtőköre', 'hűtőfolyadék', {
		pump: 'elektromos vízpumpa', 'water room at the generator': 'hajtómű, az MG1-nél', 'water room at the motor': 'hajtómű, az MG2-nél', 'hose from the transaxle to the radiator': 'cső a hűtőhöz', 'radiator\'s tubes': 'a hibrid rendszer hűtője', 'hose from the radiator to the inverter': 'cső az inverterhez',
		'water plate of the inverter': 'inverter', tank: 'kiegyenlítőtartály', 'hose from the tank to the pump': 'vissza a pumpához' }],
	'engine-oil': ['A motor olajozása', 'motorolaj', { 'strainer\'s pipe': 'szívókosár az olajteknőben', 'oil pump': 'olajpumpa', filter: 'olajszűrő', 'way up to the filter': 'olajszűrő', 'main oil way in the block': 'fő olajcsatorna', 'first main bearing': 'főtengelycsapágyak', 'oil way in the head': 'fel a hengerfejbe' }],
	'intake-air': ['A levegő útja a hengerekig', 'levegő', { 'mouth of the inlet': 'levegőbeömlő', 'inlet pipe': 'szívócső', 'silencer beside the inlet': 'zajcsillapító', 'air box below the filter': 'légszűrőház, a szűrő alatt', 'air box above the filter': 'légszűrőház, a szűrő után', 'outlet with the flow sensor': 'légtömegmérő', elbow: 'könyökcső', 'small silencer': 'kis zajcsillapító', throttle: 'fojtószelep', 'manifold\'s big room': 'szívósor', 'intake port 1': 'szívószelepek' }],
	exhaust: ['A kipufogógáz útja', 'kipufogógáz', { 'exhaust port 1': 'kipufogószelepek', 'where the four pipes meet': 'leömlő', 'first can': 'első katalizátor', 'exhaust gas cooler': 'EGR-hűtő', 'pipe to the intake': 'vissza a szívósorba (EGR)', 'second can': 'második katalizátor', 'heat recovery': 'hővisszanyerő', 'middle silencer': 'középső dob', 'middle pipe': 'középső cső', 'pipe over the axle': 'a hátsó híd fölött', 'rear silencer': 'hátsó dob', 'tailpipe\'s end': 'kipufogóvég' }],
	'brake-lines': ['A fékrendszer csövei', 'fékfolyadék', { 'front block of the booster': 'fékrásegítő', 'tube to the front left': 'csövek az első kerekekhez', 'tube to the rear left': 'csövek a hátsó kerekekhez', 'front left caliper': 'első féknyereg', 'rear left caliper': 'hátsó féknyereg', 'tube to the front right': 'csövek az első kerekekhez', 'tube to the rear right': 'csövek a hátsó kerekekhez', 'front right caliper': 'első féknyereg', 'rear right caliper': 'hátsó féknyereg' }],
	'transaxle-fluid': ['A hibrid hajtómű olaja', 'hajtóműolaj', { standing: 'A hajtómű alján áll', 'sump with the strainer': 'szívókosár a hajtómű alján', 'above the drain plug': 'a leeresztőcsavar felett', 'room of the final gear': 'a differenciálmű körül', 'room of the counter gears': 'a közbenső fogaskerekek körül', 'catch tank on top': 'olajtároló felül', 'below the ring gear': 'a bolygóművek körül', 'generator\'s room': 'MG1, a generátor', 'drive motor\'s room': 'MG2, a hajtómotor', 'room of the parking lock\'s lever': 'a parkolózár karja', 'room of the motor cable\'s ends': 'az MG2 kábeleinél' }],
	fuel: ['A benzin útja a befecskendezőkig', 'benzin', { standing: 'A tankban áll', 'tube on the tank': 'cső a tank tetején', 'line below the floor': 'cső a padló alatt', 'hose at the engine': 'cső a motorhoz', rail: 'befecskendező híd' }],
	'fuel-vapor': ['A benzingőz útja a motorba', 'benzingőz', { tank: 'a tank teteje', 'canister, from below': 'aktívszén-szűrő', 'canister, below the lid': 'aktívszén-szűrő', 'filler\'s neck': 'betöltőcső', 'line below the floor': 'cső a padló alatt', 'valve at the engine': 'szelep a motornál', 'hose to the manifold': 'cső a szívósorhoz' }],
	'brake-fluid': ['Fékfolyadék: tartály és fékrásegítő', 'fékfolyadék', {}], 'washer-fluid': ['Ablakmosó', 'ablakmosó folyadék', {}]
};

/** From the pump on, in the order in which it gets everywhere, and then around. */
async function flowFilm(id) {
	const { file, system, report, rooms, hide, ours, others } = await drawn(id);
	const [title, what, spots] = hu ? MAGYAR[id] : [system.name, system.gas ? 'gas' : 'fluid', {}];
	const color = system.color ?? '#ff3f9a', { liters, reached } = report.flow;
	const view = { ...system.view, fov: system.view.fov * 1.1 }, level = !!system.partly;
	// Oil stands in the pan first, by what's published.
	const [pan, fill, around] = [level ? 3.5 : 0, 13, 6], total = pan + fill + around;
	const room = report.rooms.find((one) => one.filled < one.liters) ?? report.rooms[0];
	const small = report.published ? say(`of ${report.published.liters} l by Toyota`, `a Toyota szerint ${number(report.published.liters, 1)} l`) : say('in all these parts', 'ennyi fér bele');
	const keys = [[color, what], ['#ffffff', say('where it is now, and where it goes', 'itt jár, és erre halad')]];
	const frames = [], levels = Object.fromEntries(rooms.map((one) => [one, -10]));
	const names = reached.filter(({ name }) => !hu || spots[name]);
	for (let k = 0; k < total * FPS; k++) {
		const time = k / FPS, t = Math.min(1, Math.max(0, (time - pan) / fill));
		if (level) { const at = Math.min(1, time / (pan - 0.5)) * 20, low = Math.min(19, Math.floor(at)); levels[room.room] = (room.rise[low] + (room.rise[low + 1] - room.rise[low]) * (at - low)) / 1000; }
		const here = names.findLast(({ at }) => at <= t + 1e-6)?.name ?? names[0].name;
		const step = time < pan ? (hu ? spots.standing : system.standing) ?? say('Stands in the pan', 'Az olajteknőben áll') : t < 1 ? (hu ? spots[here][0].toUpperCase() + spots[here].slice(1) : `Now at: ${here}`) : id === 'brake-lines' ? say('It gets to all four wheels', 'Mind a négy kerékhez eljut') : report.leaks.length ? say('It gets everywhere', 'Mindenhová eljut') : system.gas ? say('It gets everywhere, and nowhere out', 'Mindenhová eljut, és sehol nem szökik ki') : say('It gets everywhere, and nothing leaks out', 'Mindenhová eljut, és sehol nem folyik ki');
		const big = level ? report.published.liters * Math.min(1, time / (pan - 0.5)) : liters * t;
		frames.push(['systemFrame', { levels: { ...levels }, leaking: {}, blocked: {}, now: [], view, turn: (time / total - 0.5) * 0.8, time, flowed: [t, t < 1 ? 0.35 : 1], text: { title, step, big: amount(big), small, keys, foot: FOOT() } }]);
	}
	await filmed(id, { '/model.glb': file }, (tab) => tab.evaluate((all) => window.system(all), { rooms, spots: [], hide, ours, others, blocks: [], color, size: 0.1, drips: false, flow: true, wave: id === 'exhaust' || id === 'brake-lines' ? 0.6 : id === 'intake-air' ? 0.4 : 0.28, level }), frames);
}

async function systemFilm(id) {
	const { file, system, report, rooms, hide, blocks, ours, others } = await drawn(id);
	const { places, links } = report;
	const room = new Map(report.rooms.map((one) => [one.room, one]));
	const steps = [], seen = new Set();
	const fill = (place) => { const one = room.get(places[place].room); if (one && !seen.has(one.room)) (seen.add(one.room), steps.push({ room: one, long: 0.9 + 1.6 * Math.sqrt(one.filled), text: `Fills: ${one.places[0]}` })); };
	for (const { from, to, state, by, what } of links) {
		fill(from);
		if (state !== 'fine') steps.push({ block: by.filter(({ mm }) => mm >= 4).map(({ part }) => blocks.filter((name) => name.replace(/^look-/, '') === part)).flat(), long: 0.5, text: state === 'missing' ? `Not built: ${from} to ${to}` : `Blocked: ${from} to ${to}` });
		fill(to);
	}
	// 10 to 20 seconds in all, with a moment at the end to look at it.
	const sum = steps.reduce((all, { long }) => all + long, 0), by = Math.min(16, Math.max(8.5, sum)) / sum;
	const frames = [], levels = Object.fromEntries(rooms.map((one) => [one, -10])), leaking = {}, blocked = {};
	let filled = 0, time = 0;
	const total = steps.length ? sum * by + 2.5 : 3;
	const keys = [[system.color ?? '#ff3f9a', 'fluid'], ['#ff2a1a', 'leaks out'], ['#ff8a1f', 'solid: nothing gets through']];
	const color = system.color ?? '#ff3f9a';
	const fine = links.filter(({ state }) => state === 'fine').length;
	const draw = (now, step, side, more = 0) => {
		frames.push(['systemFrame', { levels: { ...levels }, leaking: { ...leaking }, blocked: { ...blocked }, now, view: { ...system.view, fov: system.view.fov * 1.1 }, turn: (time / total - 0.5) * 0.7, time, text: { foot: FOOT(), title: system.name, step, side, big: amount(filled + more), small: report.published ? `of ${report.published.liters} l by Toyota` : 'no published volume', keys } }]);
		time += 1 / FPS;
	};
	for (const step of steps) {
		const count = Math.max(6, Math.round(step.long * by * FPS));
		for (let k = 1; k <= count; k++) {
			if (step.room) {
				const at = (k / count) * 20, low = Math.min(19, Math.floor(at)), { rise } = step.room;
				const y = rise[low] + (rise[low + 1] - rise[low]) * (at - low) + (k === count ? 6 : 0);
				levels[step.room.room] = y / 1000;
				report.leaks.forEach((leak, n) => { if (leaking[n] === undefined && places[leak.from].room === step.room.room && leak.at[1] <= y) leaking[n] = time; });
			} else for (const name of step.block) blocked[name] = 1;
			draw(step.block ?? [], step.text, step.block ? '#ffa04a' : undefined, step.room ? (step.room.filled * k) / count : 0);
		}
		if (step.room) filled += step.room.filled;
	}
	for (let k = 0; k < 2.5 * FPS; k++) draw([], `${fine} of ${links.length} steps of its way are open, ${report.leaks.length} leaks`);
	await filmed(id, { '/model.glb': file }, (tab) => tab.evaluate((all) => window.system(all), { rooms, spots: report.leaks.map(({ at }) => ({ at: at.map((v) => v / 1000) })), hide, ours, others, blocks, color, size: Math.min(0.12, 0.6 / Math.max(5, report.leaks.length)), drips: !system.gas }), frames);
}

const [FRESH, PRESSED, HOT, BURNT] = ['#3fa7ff', '#a06bff', '#ff7a1f', '#d8b25a'];
/** By the camshafts in assemblies/engine-core/layout.json, whose timing is a guess. */
const STROKES = [[360, 540, 'Intake: air comes in', FRESH, 'Szívás: jön a levegő'], [540, 642, 'Going up, intake still open: some air goes back', FRESH, 'Felfelé, nyitott szívószeleppel: a levegő egy része visszamegy'], [642, 720, 'Compression', PRESSED, 'Sűrítés'], [0, 130, 'Power: it burns and pushes', HOT, 'Munka: az égés lefelé nyomja a dugattyút'], [130, 360, 'Exhaust: burnt gas goes out', BURNT, 'Kipufogás: kimegy az égett gáz']];

async function cylinderFilm(number = 1) {
	const car = await scene(CYLINDERS.assemblies, { wants: wanted(CYLINDERS.parts) });
	const [lo, hi] = CYLINDERS.box(number), h = 1, spots = CYLINDERS.at(number);
	const grid = new Grid(lo, hi, h);
	for (const { name, points, index } of cylinderParts(car.parts(), number, false)) grid.add(name, points, index, { skin: true });
	// The ports end where the head does.
	const middle = 87.5 * (number - 1);
	for (let i = 0; i < grid.size; i++) { const z = grid.middle(i)[2]; if ((z > 113 || z < -80) && !grid.kind[i]) grid.kind[i] = KIND.PLUG; }
	const [kind, part] = [grid.kind.slice(), grid.part.slice()];
	const moving = (name) => /^(valve-(intake|exhaust)|piston)/.test(name) && wanted(CYLINDERS.parts)(name);
	const pose = (turn) => {
		grid.kind.set(kind);
		grid.part.set(part);
		for (const { name, points, index } of cylinderParts(car.parts({ 'crankshaft-turn': turn }, moving), number, true)) grid.add(name, points, index, { skin: true });
		const marks = new Uint8Array(grid.size);
		return { marks, cubes: grid.flood([grid.free(spots.chamber, 8)], marks, 2) };
	};
	// Ways that air takes from the intake's end into the cylinder, and from there to the exhaust's end, with the valves wide open.
	const ways = (turn, gate) => {
		const { cubes } = pose(turn);
		const from = new Map(), first = grid.free(spots[gate], 5), list = [first];
		const free = new Set(cubes);
		from.set(first, -1);
		for (let k = 0; k < list.length; k++) for (const j of grid.next(list[k])) if (free.has(j) && !from.has(j)) (from.set(j, list[k]), list.push(j));
		return Array.from({ length: 170 }, (_, n) => {
			// The same picks every time: a film has to come out the same.
			let way = [];
			for (let i = list[Math.floor(list.length * (0.15 + 0.85 * ((n * 0.6180339887) % 1)))]; i >= 0; i = from.get(i)) way.push(grid.middle(i));
			for (let r = 0; r < 14; r++) way = way.map((p, i) => p.map((v, k) => (way[Math.max(0, i - 2)][k] + v + way[Math.min(way.length - 1, i + 2)][k]) / 3));
			return way.reverse();
		});
	};
	const [inward, outward] = [ways(480, 'intake'), ways(250, 'exhaust')];
	const all = motions();
	const seconds = 18, count = seconds * FPS, files = { '/model.glb': assembly('engine-core').file }, frames = [];
	const { matrix, zero } = CYLINDERS.engine;
	let last = -1, liters = 0, tight = false;
	// With a valve open its room has no end, so then it's the smallest one and what the piston has freed.
	const least = (() => { const { marks, cubes } = pose(0); return grid.liters(cubes, marks, 2); })(), area = (Math.PI * 80.5 ** 2) / 4e6;
	for (let k = 0; k < count; k++) {
		const turn = (360 + (720 * k) / count) % 720;
		const mesh = Math.round((k / count) * 240);
		let gas;
		if (mesh !== last) {
			const { marks, cubes } = pose((360 + mesh * 3) % 720);
			const { points, index } = skin(grid, cubes, 2);
			const file = join(out, `gas-${mesh}.bin`);
			writeFileSync(file, Buffer.concat([new Uint8Array(Uint32Array.of(points.length, index.length).buffer), new Uint8Array(points.map((v) => v / 1000).buffer), new Uint8Array(index.buffer)]));
			files[`/gas-${mesh}`] = file;
			// Nothing above the head's roof, and nothing below the rings: only then it's tight.
			tight = !cubes.some((i) => grid.middle(i)[1] > -146 || i % (grid.n[0] * grid.n[1]) < grid.n[0]);
			if (tight) liters = grid.liters(cubes, marks, 2);
			[gas, last] = [mesh, mesh];
		}
		const values = follow({ 'crankshaft-turn': turn });
		const known = Object.fromEntries(Object.entries(values).filter(([id]) => nodesOf(all.get(readId(id).name) ?? {}).length));
		const [, , english, color, magyar] = STROKES.find(([from, to]) => turn >= from && turn < to), text = say(english, magyar);
		const [air, share] = turn >= 372 && turn < 642 ? [inward, (turn - 372) / 200] : turn >= 130 && turn < 364 ? [outward.map((way) => way.toReversed()), (turn - 130) / 200] : [[], 0];
		const crown = -(values[`piston-${number}-slide`] ?? 0);
		const points = [];
		air.forEach((way, n) => {
			const at = share * 1.5 - ((n * 0.7548776662) % 1);
			if (at <= 0 || at >= 1) return;
			const p = way[Math.floor(at * (way.length - 1))];
			// None below the piston's top, wherever it is now.
			if (p[1] < -164 - Math.abs(crown)) return;
			points.push(...p.map((v) => v / 1000));
		});
		const open = ['intake', 'exhaust'].map((side) => values[`valve-${side}-${number}-slide`] ?? 0);
		const lifted = open.map((v, i) => (Math.abs(v) > 0.05 ? say(`${['intake', 'exhaust'][i]} valves ${v.toFixed(1).replace('-', '')} mm open`, `${['szívó', 'kipufogó'][i]}szelepek nyitva: ${v.toFixed(1).replace('-', '').replace('.', ',')} mm`) : null)).filter(Boolean);
		frames.push(['cylinderFrame', {
			pose: poseOf(known, all), mesh: gas, color, points, view: { from: [-0.62, 0.02, 0.2], at: [middle / 1000, -0.205, 0.02], fov: 48, aside: [330, 85] }, turn: (k / count - 0.5) * 0.7,
			text: { foot: say('Shows what is connected, by the shapes of all parts. The timing of the valves is a guess.', 'A modell alkatrészei alapján. A szelepek időzítése becslés.'), title: say(`Cylinder ${number}, two turns of the crank`, 'Egy henger, két fordulat'), step: text, side: color, big: `${Math.round((lifted.length ? least + area * Math.abs(crown) : liters) * 1000)} cm³`, small: `${Math.floor(turn)}°, ${lifted.length ? lifted.join(', ') : tight ? say('all valves shut, no leak', 'minden szelep zárva') : 'all valves shut, but it leaks'}`, keys: [[FRESH, say('fresh air', 'friss levegő')], [PRESSED, say('compressed', 'összenyomva')], [HOT, say('burning', 'égés')], [BURNT, say('exhaust gas', 'kipufogógáz')]] }
		}]);
	}
	const metal = '#aeb6bd';
	const keep = { 'cylinder-block': '#7c8891', 'cylinder-head': '#8b979f', 'head-gasket': '#444c52', [`piston-${number}`]: '#d5dade', [`connecting-rod-${number}`]: metal, crankshaft: '#87919a', ...Object.fromEntries(['intake', 'exhaust'].flatMap((side) => ['a', 'b'].flatMap((q) => [[`valve-${side}-${number}${q}`, side === 'intake' ? '#7fb8e8' : '#e0a27c'], [`valve-spring-${side}-${number}${q}`, metal]]))), 'camshaft-intake': '#87919a', 'camshaft-exhaust': '#87919a', ...Object.fromEntries(['intake', 'exhaust'].flatMap((side) => ['a', 'b'].map((q) => [`rocker-${side}-${number}${q}`, metal]))) };
	// The car's axes into the engine's, for the whole model.
	const m = matrix, t = [0, 1, 2].map((r) => -(m[r][0] * zero[0] + m[r][1] * zero[1] + m[r][2] * zero[2]) / 1000);
	const columns = [m[0][0], m[1][0], m[2][0], 0, m[0][1], m[1][1], m[2][1], 0, m[0][2], m[1][2], m[2][2], 0, ...t, 1];
	await filmed(`cylinder-${number}`, files, (tab) => tab.evaluate((all) => window.cylinder(all), { matrix: columns, cut: [middle / 1000, middle / 1000 + 0.046], keep, solid: Object.keys(keep).filter((name) => !/^cylinder|gasket/.test(name)) }), frames);
	for (const [name, file] of Object.entries(files)) if (name.startsWith('/gas-')) rmSync(file);
}

export const film = (name) => (SYSTEMS[name]?.flow ? flowFilm(name) : SYSTEMS[name] ? systemFilm(name) : cylinderFilm(+name.split('-')[1] || 1));
