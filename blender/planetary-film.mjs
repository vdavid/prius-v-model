/**
 * A film for people about the power split: who sits on which gear, and how the same gears turn in four situations. Captions are Hungarian.
 * It also draws four pictures. All goes to private/videos/bolygomu/.
 *
 *   node blender/planetary-film.mjs --part 1/8      # one piece of the film, under two minutes. Do all, then:
 *   node blender/planetary-film.mjs --join          # one file from the pieces
 *   node blender/planetary-film.mjs --at 9.5,31     # single frames to look at, in .out/planetary/
 *   node blender/planetary-film.mjs --stills        # the pictures. `--stills 2` draws only the second
 *   node blender/planetary-film.mjs --numbers       # the speeds it shows, checked by the teeth
 *
 * Every angle and number comes from couplings.mjs. All situations are slowed down by the same `SLOW`, which is chosen so that no gear
 * moves by more than a third of a tooth between two frames: beyond a half it would seem to turn backward.
 */
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { withPage } from './browser.mjs';
import { couplings, follow } from './couplings.mjs';
import { motions, nodesOf, poseOf, readId } from './motions.mjs';
import { SHOTS as ENGINE } from '../assemblies/engine-core/shots.mjs';

const root = join(import.meta.dirname, '..');
const videos = join(root, 'private/videos/bolygomu'), out = join(import.meta.dirname, '.out/planetary');
const FPS = 30, WIDE = 1920, HIGH = 1080, SLOW = 300, FADE = 0.4;

// ---------------------------------------------------------------- Who is who

/** One color each, the same throughout. */
const COLORS = { mg1: '#3d9bff', ice: '#ff8a1f', wheels: '#2fce7c', mg2: '#c07bff', planets: '#ffd9a6', still: '#8b979f', metal: '#a9b2b9' };
const numbered = (name, many) => Array.from({ length: many }, (_, k) => `${name}-${k + 1}`);
const GROUPS = {
	mg1: ['power-split-sun'],
	ice: ['power-split-carrier', 'input-damper', 'oil-pump-shaft'],
	planets: numbered('power-split-planet', 4),
	wheels: ['ring-gear', 'counter-gear', 'differential', 'side-gear-left', 'side-gear-right'],
	mg2: ['motor-sun'],
	still: ['reduction-carrier'],
	idlers: numbered('motor-planet', 5)
};
const covers = ['lower', 'generator', 'motor'].map((one) => `transaxle-coolant-cover-${one}`);
const housing = ['transaxle-housing', 'transaxle-case', 'transaxle-rear-cover', ...covers];
const bolts = ['transaxle-case-bolts', 'transaxle-cover-bolts', ...covers.map((one) => `mount-${one}-bolt`)];
const stators = ['generator-stator', 'motor-stator'];
const bearings = ['generator-right', 'generator-left', 'ring-right', 'ring-left', 'motor-right', 'motor-left', 'counter-right', 'counter-left', 'differential-right', 'differential-left'].map((one) => `bearing-${one}`);
const small = ['input-shaft-seal', 'differential-seal-left', 'differential-seal-right', 'input-damper-bolts', 'parking-pawl', 'parking-pawl-shaft', 'oil-pump-cover', 'oil-pump-rotor-outer'];
/** Only the gears: for the views along the shaft. */
const BARE = [...housing, ...bolts, ...stators, ...bearings, ...small, 'input-damper', 'oil-pump-shaft'];
const TRAIN = ['counter-gear', 'differential', 'side-gear-left', 'side-gear-right'];

// ---------------------------------------------------------------- Speeds

/** km/h to the wheels' rpm: 50 km/h is 420, as everywhere in this repo (205/60R16, a little flat under load). */
const wheel = (kmh) => (kmh * 420) / 50;
/** Every speed in rpm, from how fast the car and the engine go. */
export const speeds = (kmh, engine) => {
	const all = follow({ 'differential-turn': wheel(kmh), 'crankshaft-turn': engine }, { speeds: true });
	return { mg1: all['power-split-sun-turn'], ice: all['crankshaft-turn'], ring: all['ring-gear-turn'], mg2: all['motor-sun-turn'], planet: all['power-split-planet-turn'], idler: all['motor-planet-turn'], wheels: all['differential-turn'] };
};
const ease = (x) => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => (Array.isArray(a) ? a.map((one, k) => one + (b[k] - one) * t) : a + (b - a) * t);
/** From a to b between two moments. */
const ramp = (t, from, to, a = 0, b = 1) => mix(a, b, ease((t - from) / (to - from)));

const CRUISE = () => [50, 1300];
const CASES = [
	{ long: 5.2, title: 'Állunk', drive: (t) => [0, ramp(t, 0.9, 3, 0, 1000)], says: ['Az MG1 megpörgeti', 'és beindítja a benzinmotort.'], roles: ['önindítóként dolgozik', 'beindul', 'áll', 'áll'] },
	{ long: 5.2, title: '50 km/h, csak árammal', drive: () => [50, 0], says: ['Az MG2 hajt, a benzinmotor áll.', 'Az MG1 üresen pörög, hátrafelé.'], roles: ['üresen pörög, hátrafelé', 'áll', 'viszi az autót', 'motor: hajt'] },
	{ long: 7.2, title: '50 km/h, benzinnel', drive: (t) => [50, ramp(t, 1.8, 5.2, 1300, 2500)], says: ['Az MG1 fordulata szabja meg a benzinmotorét.', 'Az autó közben végig 50-nel megy. Ez a „váltó”!'], roles: ['generátor: áramot termel', 'hajt', 'viszi az autót', 'motor: rásegít'] },
	{ long: 5.2, title: 'Fékezünk', drive: (t) => [ramp(t, 0.6, 4.8, 50, 20), 0], says: ['Az MG2 most generátorként tölti az akkut.', 'Ez a rekuperáció.'], roles: ['üresen pörög, hátrafelé', 'áll', 'lassul', 'generátor: tölt'], reduction: true }
];

// ---------------------------------------------------------------- Pose

const all = motions();
/** Where all shafts stand after `t` seconds of `drive`, in degrees, slowed down. The angles are summed up, so that speeds may change. */
function turned(drive, t) {
	let [ring, engine] = [0, 0];
	const step = 1 / FPS;
	for (let k = 0; k * step < t - 1e-6; k++) {
		const now = speeds(...drive((k + 0.5) * step)), by = (Math.min(step, t - k * step) * 6) / SLOW;
		ring += now.ring * by;
		engine += now.ice * by;
	}
	return posed(follow({ 'ring-gear-turn': ring, 'crankshaft-turn': engine }));
}
const posed = (values) => poseOf(Object.fromEntries(Object.entries(values).filter(([id]) => !readId(id).right && nodesOf(all.get(readId(id).name) ?? {}).length)), all);

// ---------------------------------------------------------------- Places, in meters

const [Y, Z] = [0.422, 1.569];
/** Where the power split and the motor's reduction are cut, along the shaft: right in front of the planets, behind the plate that holds them. */
const SPLIT = 0.2180, REDUCTION = 0.2634;
/** From the engine's side, a little from above and from the front. So whatever drives the car forward turns clockwise. */
const along = (far, x, { up = 0.27, side = 0.3, y = Y, z = Z } = {}) => ({ from: [x - far, y + far * up, z + far * side], at: [x, y, z] });
const FRONT = { from: [0.02, 0.72, 2.95], at: [0.235, 0.405, 1.50] };

/** A white dot on each gear, which shows how it turns: on the cut's face. */
const DOTS = {
	split: [['power-split-sun', 0.0166, 0.4, 0.0016], ['ring-gear', 0.052, 1.1, 0.0032], ['power-split-carrier', 0.0365, Math.PI / 4, 0.0026], ...GROUPS.planets.map((name) => [name, 0.0105, 0, 0.0014])].map((one) => [...one, SPLIT]),
	reduction: [['motor-sun', 0.0162, 0.4, 0.0016], ['ring-gear', 0.0555, 1.1, 0.0032], ...GROUPS.idlers.map((name) => [name, 0.0098, 0, 0.0014])].map((one) => [...one, REDUCTION])
};

// ---------------------------------------------------------------- Scenes

const LIT = { mg1: 1, ice: 1, planets: 1, wheels: 1, mg2: 1, still: 1, idlers: 1 };
const only = (names, t, before = {}) => Object.fromEntries(Object.keys(LIT).map((name) => [name, names.includes(name) ? 1 : mix(before[name] ?? 1, 0.1, t)]));
const orbit = ({ from, at }, by) => {
	const [x, z] = [from[0] - at[0], from[2] - at[2]], [c, s] = [Math.cos(by), Math.sin(by)];
	return { from: [at[0] + x * c + z * s, from[1], at[2] - x * s + z * c], at };
};
const between = (a, b, t) => ({ from: mix(a.from, b.from, t), at: mix(a.at, b.at, t), fov: mix(a.fov, b.fov, t), aside: mix(a.aside, b.aside, t) });
const ASIDE = [0, -95];
const fromFront = { ...FRONT, fov: 17.5, aside: ASIDE };
const cutHousing = [...housing, ...stators, 'power-split-sun', 'motor-sun', 'power-split-carrier', 'ring-gear', 'input-damper', 'oil-pump-cover', 'reduction-carrier', ...GROUPS.planets, ...GROUPS.idlers, ...bearings.slice(0, 6), 'input-shaft-seal', 'oil-pump-shaft', 'oil-pump-rotor-outer'];
const shapes = [...bolts, 'input-damper-bolts'];

const SCENES = [
	{
		long: 3.2,
		draw: (t) => ({ view: { ...orbit({ from: [1.15, 0.78, 2.45], at: [0.24, 0.40, 1.50] }, -0.13 * t), fov: 25, aside: [0, -115] }, hide: [], pose: {}, lit: LIT, says: ['Ez a Prius Plus hibrid hajtóműve.', 'Nézzünk bele!'] })
	},
	{
		long: 4.8,
		draw: (t) => {
			const start = { ...orbit({ from: [1.15, 0.78, 2.45], at: [0.24, 0.40, 1.50] }, -0.13 * 3.2), fov: 25, aside: [0, -115] }, end = { from: [0.10, 0.60, 2.70], at: [0.262, 0.395, 1.569], fov: 21, aside: [0, -95] };
			const open = t > 0.3, seen = ramp(t, 2.6, 3.1);
			return {
				view: between(start, end, ease((t - 0.2) / 2.8)), cut: { z: ramp(t, 0.3, 2.2, 1.80, Z), nodes: cutHousing }, hide: open ? shapes : [], pose: turned(CRUISE, t), lit: LIT, slow: t > 2.2,
				says: ['Két villanymotor van benne,', 'és köztük a bolygómű.'],
				labels: [['MG1', 'mg1', [0.152, Y + 0.062, Z], [330, 120]], ['bolygómű', 'ice', [0.229, Y + 0.042, Z], [800, 120]], ['MG2', 'mg2', [0.364, Y + 0.068, Z], [1320, 120]]].map((one) => [...one, seen])
			};
		}
	},
	{
		long: 13.4,
		draw: (t) => {
			const near = { ...along(0.86, SPLIT), fov: 14.4, aside: ASIDE }, wide = { ...along(0.86, SPLIT, { z: 1.475, y: 0.395 }), fov: 25, aside: ASIDE }, back = { ...along(0.86, REDUCTION), fov: 15, aside: ASIDE };
			const first = { ...near, fov: 18 };
			const [toSun, toPlanets, toRing, toMotor] = [1.6, 3.4, 6.5, 9.4];
			let view = between(first, near, ease((t - 0.8) / 1.6));
			if (t > toRing) view = between(near, wide, ease((t - toRing) / 0.9));
			if (t > toMotor - 0.5) view = between(wide, back, ease((t - toMotor + 0.5) / 1.4));
			const step = t < toPlanets ? 0 : t < toRing ? 1 : t < toMotor ? 2 : 3;
			const x = t < toMotor ? ramp(t, 0.7, 2, 0.13, SPLIT) : ramp(t, toMotor + 0.1, toMotor + 1.3, SPLIT, REDUCTION);
			const lit = [only(['mg1'], 1), only(['ice', 'planets'], 1), only(['wheels'], 1), only(['mg2', 'wheels', 'still', 'idlers'], 1)];
			const since = t - [0, toPlanets, toRing, toMotor][step], k = ease(since / 0.4);
			const now = step ? Object.fromEntries(Object.keys(LIT).map((name) => [name, mix(lit[step - 1][name], lit[step][name], k)])) : lit[0];
			const labels = [
				[['napkerék = MG1', 'mg1', [SPLIT, Y + 0.0175, Z], [200, 150], ramp(t, 2, 2.4)]],
				[['bolygókerekek', 'planets', [SPLIT, Y + 0.02, Z + 0.036], [1380, 150], k], ['tartójuk = benzinmotor', 'ice', [SPLIT, Y - 0.025, Z + 0.026], [1290, 780], k]],
				[['gyűrűkerék', 'wheels', [SPLIT, Y + 0.045, Z + 0.025], [1290, 150], ramp(since, 0.6, 1)], ['a kerekek felé', 'wheels', [0.2, 0.40, 1.37], [140, 150], ramp(since, 0.8, 1.2)]],
				[['MG2', 'mg2', [REDUCTION, Y + 0.0165, Z], [330, 150], ramp(since, 1.3, 1.7)], ['ugyanaz a gyűrű', 'wheels', [REDUCTION, Y + 0.04, Z + 0.038], [1330, 150], ramp(since, 1.3, 1.7)]]
			][step];
			const says = [['Középen a napkerék.', 'Ez az MG1-gyel forog együtt.'], ['Körülötte a bolygókerekek.', 'A tartójuk a benzinmotorral együtt forog.'], ['Kívül a gyűrűkerék.', 'Ez hajtja az autó kerekeit.'], ['Az MG2 is ezt a gyűrűt hajtja, saját áttétellel:', '2,6-szer gyorsabban forog, ellenkező irányba.']][step];
			return { view, cut: { x, nodes: ['power-split-sun', 'power-split-carrier', 'ring-gear', 'motor-sun', 'reduction-carrier', ...GROUPS.planets, ...GROUPS.idlers] }, hide: BARE, pose: turned(CRUISE, t), lit: now, slow: true, dots: t > 2 && step < 3 ? 'split' : t > toMotor + 1.3 ? 'reduction' : null, labels, says };
		}
	},
	...CASES.map(({ long, title, drive, says, roles, reduction }) => ({
		long,
		draw: (t) => {
			const x = reduction ? REDUCTION : SPLIT, [kmh, engine] = drive(t), now = speeds(kmh, engine);
			return {
				view: { ...along(0.86, x), fov: 17, aside: [-400, 31] }, cut: { x, nodes: ['power-split-sun', 'power-split-carrier', 'ring-gear', 'motor-sun', 'reduction-carrier', ...GROUPS.planets, ...GROUPS.idlers] },
				hide: [...BARE, ...TRAIN], pose: turned(drive, t), lit: LIT, slow: true, dots: reduction ? 'reduction' : 'split', says, title: title === 'Fékezünk' ? `Fékezünk: ${Math.round(kmh)} km/h` : title,
				rows: [['MG1', 'mg1', now.mg1, roles[0]], ['Benzinmotor', 'ice', now.ice, roles[1]], ['Gyűrűkerék', 'wheels', now.ring, roles[2]], ['MG2', 'mg2', null, roles[3]]],
				labels: reduction ? [['MG2 napkereke', 'mg2', [x, Y + 0.0165, Z], [70, 835], 1], ['gyűrűkerék', 'wheels', [x, Y - 0.04, Z + 0.038], [830, 835], 1]] : []
			};
		}
	})),
	{
		long: 5.2,
		draw: (t) => ({
			view: { ...orbit({ from: [0.10, 0.62, 2.75], at: [0.262, 0.395, 1.569] }, -0.05 + 0.03 * t), fov: 21, aside: [0, -105] }, cut: { z: Z, nodes: cutHousing }, hide: shapes, pose: turned(CRUISE, t), lit: LIT, slow: true,
			says: ['Nincs kuplung, nincs szíj, nincs fokozatváltás:', 'ezek a fogaskerekek mindig kapcsolódnak.'],
			note: 'A fogak adatai a harmadik generációs Prius azonos típusú hajtóművéből valók. Néhány alkatrész formája közelítő.'
		})
	}
];
const starts = SCENES.reduce((list, { long }) => [...list, list.at(-1) + long], [0]);
const LONG = starts.at(-1), COUNT = Math.round(LONG * FPS);

/** What's on screen at a moment: one scene, or two while one fades into the next. */
function moment(time) {
	const k = Math.max(0, starts.findIndex((from, n) => time >= from && time < (starts[n + 1] ?? Infinity)));
	const t = time - starts[k], shown = [SCENES[Math.min(k, SCENES.length - 1)].draw(t)];
	// The second scene goes on where the first one stops, so there's nothing to fade.
	if (k > 1 && t < FADE) shown.unshift(SCENES[k - 1].draw(SCENES[k - 1].long + t));
	return shown.map((state, n) => ({ ...state, alpha: n ? ease(t / FADE) : 1 }));
}

// ---------------------------------------------------------------- Pictures

const engineShot = ENGINE.find(({ name }) => name === 'with the transaxle, cut open');
const [engineCut] = engineShot.cut;
const still = { aside: [0, 0], still: true, pose: posed(follow({ 'crankshaft-turn': 40 })) };
const PICTURES = [
	{
		name: '1-hajtomu-felvagva', wide: 2000, high: 1400,
		state: { ...still, view: { from: [0.0, 0.70, 2.95], at: [0.245, 0.385, 1.50], fov: 18, aside: [0, 30] }, cut: { z: Z, nodes: cutHousing }, hide: shapes, lit: LIT, title: 'A Prius Plus hajtóműve, felvágva', labels: [['MG1', 'mg1', [0.152, Y + 0.07, Z], [330, 215], 1], ['bolygómű', 'ice', [0.229, Y + 0.04, Z], [720, 215], 1], ['MG2 áttétele', 'wheels', [0.279, Y + 0.05, Z], [1090, 215], 1], ['MG2', 'mg2', [0.364, Y + 0.075, Z], [1560, 215], 1], ['a benzinmotor felől', 'ice', [0.09, Y - 0.06, Z], [110, 1290], 1]] }
	},
	{
		name: '2-bolygomu', wide: 2000, high: 1500,
		state: { ...still, view: { ...along(0.86, SPLIT), fov: 11.4, aside: [0, 50] }, cut: { x: SPLIT, nodes: ['power-split-sun', 'power-split-carrier', 'ring-gear', ...GROUPS.planets] }, hide: [...BARE, ...TRAIN, 'motor-sun', 'reduction-carrier'], lit: LIT, title: 'A bolygómű', labels: [['napkerék = MG1', 'mg1', [SPLIT, Y + 0.0175, Z], [110, 250], 1], ['bolygókerekek', 'planets', [SPLIT, Y + 0.022, Z + 0.036], [1450, 250], 1], ['tartójuk = benzinmotor', 'ice', [SPLIT, Y - 0.025, Z + 0.026], [1250, 1410], 1], ['gyűrűkerék = kerekek', 'wheels', [SPLIT, Y - 0.036, Z - 0.037], [110, 1410], 1]] }
	},
	{
		name: '3-mg2-attetele', wide: 2000, high: 1500,
		state: { ...still, view: { ...along(0.86, REDUCTION), fov: 13.2, aside: [0, 50] }, cut: { x: REDUCTION, nodes: ['ring-gear', 'motor-sun', 'reduction-carrier', ...GROUPS.idlers] }, hide: [...BARE, ...TRAIN, 'power-split-sun', 'power-split-carrier'], lit: LIT, title: 'Az MG2 áttétele: 2,636 az 1-hez', labels: [['napkerék = MG2', 'mg2', [REDUCTION, Y + 0.0165, Z], [110, 250], 1], ['helyben forgó bolygókerekek', 'metal', [REDUCTION, Y + 0.011, Z + 0.043], [1080, 250], 1], ['álló tartó', 'still', [REDUCTION, Y - 0.030, Z + 0.0218], [1500, 1410], 1], ['ugyanaz a gyűrűkerék', 'wheels', [REDUCTION, Y - 0.04, Z - 0.040], [110, 1410], 1]] }
	},
	{
		name: '4-motor-es-hajtomu', wide: 2200, high: 1400, engine: true,
		state: { ...still, view: { from: [0.05, 1.05, 3.5], at: [0.05, 0.545, 1.5], fov: 21, aside: [0, 40] }, cut: { z: Z, nodes: cutHousing, lean: engineCut.away[0], leaning: engineCut.nodes }, hide: shapes, lit: LIT, title: 'A benzinmotor és a hajtómű, felvágva', labels: [['benzinmotor', 'ice', [-0.166, 0.455, 1.60], [250, 1290], 1], ['MG1', 'mg1', [0.152, Y + 0.07, Z], [1190, 330], 1], ['bolygómű', 'ice', [0.229, Y + 0.04, Z], [1430, 330], 1], ['MG2', 'mg2', [0.364, Y + 0.075, Z], [1790, 330], 1]] }
	}
];

// ---------------------------------------------------------------- Drawing

const page = `<!doctype html><meta charset=utf-8><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as T from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const COLORS = ${JSON.stringify(COLORS)}, GROUPS = ${JSON.stringify(GROUPS)}, DOTS = ${JSON.stringify(DOTS)}, SLOW = ${SLOW};
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.localClippingEnabled = true;
renderer.toneMapping = T.NeutralToneMapping;
const scene = new T.Scene();
scene.background = new T.Color('#0e151c');
scene.environment = new T.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.7;
const light = new T.DirectionalLight('#ffffff', 1.7);
light.position.set(-1.5, 3, 2.5);
scene.add(light);
const camera = new T.PerspectiveCamera(20, 1, 0.05, 60);
const flat = document.createElement('canvas'), pen = flat.getContext('2d');
let W, H;
const resize = (w, h) => { if (w === W && h === H) return; [W, H] = [w, h]; Object.assign(flat, { width: w, height: h }); renderer.setSize(w * 2, h * 2, false); camera.aspect = w / h; pen.imageSmoothingQuality = 'high'; };

// ---- The model: each mesh gets its group's color, and a flat one on its inside, which is what one sees where it's cut.
const root = new T.Group();
scene.add(root);
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
for (const url of ['/transaxle.glb', '/engine.glb']) { const one = await loader.loadAsync(url).catch(() => null); if (one) root.add(one.scene); }
const groupOf = new Map(Object.entries(GROUPS).flatMap(([group, names]) => names.map((name) => [name, group])));
const colorOf = { ...COLORS, idlers: COLORS.metal };
const FAR = [new T.Plane(new T.Vector3(1, 0, 0), 90), new T.Plane(new T.Vector3(1, 0, 0), 90)];
const cuts = { x: new T.Plane(new T.Vector3(1, 0, 0), 0), z: new T.Plane(new T.Vector3(0, 0, -1), 0), lean: new T.Plane(new T.Vector3(0, -1, 0), 0) };
const dull = new T.Color('#36414a');
const meshes = [];
root.traverse((one) => {
	if (!one.isMesh) return;
	let group;
	const names = [];
	for (let up = one; up; up = up.parent) { names.push(up.name); group ??= groupOf.get(up.name); }
	if (names.includes('crankshaft')) group = 'ice';
	meshes.push({ one, group, names });
});
for (const mesh of meshes) {
	const { one, group } = mesh, old = one.material;
	mesh.full = group ? new T.Color(colorOf[group]) : old.color.clone();
	// Bright castings would outshine the gears.
	if (/cast/.test(old.name)) mesh.full.multiplyScalar(0.5);
	one.material = group ? new T.MeshStandardMaterial({ metalness: 0.35, roughness: 0.42 }) : old.clone();
	one.material.clippingPlanes = FAR;
	mesh.inside = new T.MeshBasicMaterial({ side: T.BackSide, clippingPlanes: FAR });
	const cap = new T.Mesh(one.geometry, mesh.inside);
	mesh.cap = cap;
	one.add(cap);
	if (one.name && groupOf.has(one.name)) throw new Error(one.name + ' has a mesh of its own');
}
const dots = {};
for (const [kind, list] of Object.entries(DOTS)) dots[kind] = list.map(([name, r, turn, size, x]) => {
	const node = root.getObjectByName(name), dot = new T.Mesh(new T.CircleGeometry(size, 28).rotateY(-Math.PI / 2), new T.MeshBasicMaterial({ color: '#ffffff', toneMapped: false }));
	root.updateWorldMatrix(true, true);
	dot.position.set(x - 0.0004 - node.getWorldPosition(new T.Vector3()).x, r * Math.cos(turn), r * Math.sin(turn));
	node.add(dot);
	return dot;
});

const rest = new Map();
const place = (pose) => {
	for (const [name, { turn, about = [1, 0, 0], slide = [0, 0, 0], scale = [1, 1, 1] }] of Object.entries(pose)) {
		const node = root.getObjectByName(name);
		if (!node) continue;
		if (!rest.has(name)) rest.set(name, [node.position.clone(), node.quaternion.clone(), node.scale.clone()]);
		const [p, q, s] = rest.get(name);
		node.position.copy(p).add(new T.Vector3(...slide));
		if (turn === undefined) node.quaternion.copy(q); else node.quaternion.setFromAxisAngle(new T.Vector3(...about), (turn * Math.PI) / 180);
		node.scale.copy(s).multiply(new T.Vector3(...scale));
	}
};
const look = ({ from, at, fov, aside }) => {
	camera.fov = fov;
	camera.setViewOffset(W, H, -aside[0], -aside[1], W, H);
	camera.position.set(...from);
	camera.lookAt(...at);
	camera.updateProjectionMatrix();
	camera.updateMatrixWorld();
};

// ---- Words
const font = (size, weight = 600) => (pen.font = weight + ' ' + size + 'px system-ui');
const wide = (text, size, weight) => (font(size, weight), pen.measureText(text).width);
const print = (text, x, y, size, color = '#ffffff', weight = 600) => { font(size, weight); pen.fillStyle = color; pen.fillText(text, x, y); };
/** Text on a dark plate, with a line to what it names. */
const label = ([text, color, at, [x, y], shown], size) => {
	if (shown <= 0) return;
	const spot = new T.Vector3(...at).project(camera), [px, py] = [((spot.x + 1) / 2) * W, ((1 - spot.y) / 2) * H];
	const long = wide(text, size, 700), before = pen.globalAlpha;
	pen.globalAlpha = before * shown;
	const above = y < py;
	pen.strokeStyle = COLORS[color];
	const line = (thick, tint) => { pen.lineWidth = thick; pen.strokeStyle = tint; pen.beginPath(); pen.moveTo(Math.min(x + long, Math.max(x, px)), above ? y + size * 0.42 : y - size * 1.05); pen.lineTo(px, py); pen.stroke(); };
	line(9, '#0e151c'); line(4, '#ffffff');
	pen.fillStyle = '#0e151c'; pen.beginPath(); pen.arc(px, py, 11, 0, 7); pen.fill();
	pen.fillStyle = '#ffffff'; pen.beginPath(); pen.arc(px, py, 7.5, 0, 7); pen.fill();
	pen.fillStyle = 'rgba(14,21,28,0.86)';
	pen.beginPath(); pen.roundRect(x - 22, y - size * 1.05, long + 44, size * 1.47, 14); pen.fill();
	print(text, x, y, size, COLORS[color], 700);
	pen.globalAlpha = before;
};
/** Which way it turns, seen from here: an arrow around a circle, or a bar for "stands still". */
const way = (x, y, r, rpm, color) => {
	pen.strokeStyle = pen.fillStyle = color;
	pen.lineWidth = 9;
	if (Math.abs(rpm) < 5) { pen.beginPath(); pen.roundRect(x - r * 0.7, y - 5, r * 1.4, 10, 5); pen.fill(); return; }
	const back = rpm < 0 ? -1 : 1;
	pen.save(); pen.translate(x, y); pen.scale(back, 1);
	pen.beginPath(); pen.arc(0, 0, r, -2.6, 1.6); pen.stroke();
	pen.translate(r * Math.cos(1.6), r * Math.sin(1.6)); pen.rotate(1.6 + Math.PI / 2 + 0.15);
	pen.beginPath(); pen.moveTo(24, 0); pen.lineTo(-4, -18); pen.lineTo(-4, 18); pen.fill();
	pen.restore();
};
const number = (rpm) => { const n = Math.round(rpm / 10) * 10; return n < 0 ? '−' + -n : String(n); };
const words = ({ title, says, labels = [], rows, slow, note, still }) => {
	for (const one of labels) label(one, still ? 54 : 50);
	if (title) print(title, still ? 70 : 64, still ? 112 : 104, still ? 72 : 66, '#ffffff', 700);
	if (rows) {
		print('fordulat / perc', W - 64 - wide('fordulat / perc', 38, 500), 100, 38, '#c4ced6', 500);
		rows.forEach(([name, color, rpm, role], k) => {
			const y = 150 + k * 178, x = 1170;
			pen.fillStyle = 'rgba(255,255,255,0.05)';
			pen.beginPath(); pen.roundRect(x, y, W - 64 - x, 162, 18); pen.fill();
			pen.fillStyle = COLORS[color]; pen.fillRect(x, y + 14, 9, 134);
			if (rpm === null) { print(name, x + 40, y + 68, 48, COLORS[color], 700); print(role, x + 40, y + 126, 48, '#ffffff', 600); return; }
			way(x + 72, y + 81, 34, rpm, COLORS[color]);
			print(name, x + 136, y + 66, 42, COLORS[color], 700);
			print(role, x + 136, y + 126, 38, '#dbe2e7', 500);
			const text = number(rpm);
			print(text, W - 88 - wide(text, 80, 700), y + 78, 80, '#ffffff', 700);
		});
	}
	if (slow) print(SLOW + '-szor lassítva', rows ? 64 : W - 64 - wide(SLOW + '-szor lassítva', 38, 500), rows ? 160 : 76, 38, '#c4ced6', 500);
	if (says) {
		const low = H - (note ? 232 : 206);
		pen.fillStyle = 'rgba(6,10,14,0.88)';
		pen.fillRect(0, low, W, H - low);
		says.forEach((line, k) => print(line, (W - wide(line, 62, 650)) / 2, low + 82 + k * 80, 62, '#ffffff', 650));
		if (note) print(note, (W - wide(note, 32, 500)) / 2, H - 22, 32, '#b4c0c9', 500);
	}
};

const shade = ({ lit, cut = {}, hide }) => {
	if (cut.x !== undefined) cuts.x.constant = -cut.x;
	if (cut.z !== undefined) cuts.z.constant = cut.z;
	if (cut.lean) { cuts.lean.normal.set(-cut.lean[0], -cut.lean[1], -cut.lean[2]); cuts.lean.constant = cut.lean[3]; }
	const [gone, open, leaning] = [new Set(hide), new Set(cut.nodes), new Set(cut.leaning)];
	for (const { one, group, names, full, inside, cap } of meshes) {
		one.visible = !names.some((name) => gone.has(name));
		if (!one.visible) continue;
		const plane = names.some((name) => leaning.has(name)) ? cuts.lean : names.some((name) => open.has(name)) ? (cut.x !== undefined ? cuts.x : cuts.z) : null;
		const planes = plane ? [plane, FAR[1]] : FAR;
		one.material.clippingPlanes = inside.clippingPlanes = planes;
		cap.visible = !!plane;
		if (!group) one.material.color.copy(full);
		else one.material.color.copy(dull).lerp(full, lit[group]);
		inside.color.copy(one.material.color).multiplyScalar(group ? 0.86 : 0.42);
	}
};
window.frame = ({ width, height, states, png }) => {
	resize(width, height);
	for (const state of states) {
		place(state.pose);
		shade(state);
		for (const [kind, list] of Object.entries(dots)) for (const dot of list) dot.visible = state.dots === kind;
		look(state.view);
		renderer.render(scene, camera);
		pen.globalAlpha = state.alpha ?? 1;
		pen.drawImage(renderer.domElement, 0, 0, W, H);
		words(state);
		pen.globalAlpha = 1;
	}
	return flat.toDataURL(png ? 'image/png' : 'image/jpeg', 0.96).split(',')[1];
};
window.ready = true;
</script>`;

const drawing = (work, engine = false) => withPage(page, { '/transaxle.glb': join(root, 'assemblies/transaxle/transaxle.glb'), ...(engine && { '/engine.glb': join(root, 'assemblies/engine-core/engine-core.glb') }) }, (tab) => work(async (job) => Buffer.from(await tab.evaluate((one) => window.frame(one), job), 'base64')));
const X264 = ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'];
const piece = (k) => join(out, `piece-${k}.mp4`);

async function filmPart(k, many) {
	const [from, to] = [Math.round((COUNT * (k - 1)) / many), Math.round((COUNT * k) / many)];
	const maker = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-threads', '4', '-preset', 'veryfast', '-crf', '8', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', ...X264, piece(k)], { stdio: ['pipe', 'inherit', 'inherit'] });
	const done = once(maker, 'exit');
	await drawing(async (draw) => {
		for (let n = from; n < to; n++) if (!maker.stdin.write(await draw({ width: WIDE, height: HIGH, states: moment(n / FPS) }))) await once(maker.stdin, 'drain');
	});
	maker.stdin.end();
	if ((await done)[0]) throw new Error('ffmpeg failed');
	console.log(`${piece(k)}: frames ${from} to ${to - 1} of ${COUNT}`);
}

async function join_() {
	const list = [];
	for (let k = 1; existsSync(piece(k)); k++) list.push(`file '${piece(k)}'`);
	writeFileSync(join(out, 'pieces.txt'), list.join('\n'));
	const file = join(videos, 'bolygomu.mp4');
	const maker = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', join(out, 'pieces.txt'), '-c:v', 'libx264', '-threads', '4', '-profile:v', 'high', '-level', '4.1', '-preset', 'medium', '-crf', '18', ...X264, '-movflags', '+faststart', file], { stdio: 'inherit' });
	if ((await once(maker, 'exit'))[0]) throw new Error('ffmpeg failed');
	console.log(`${file}: ${LONG.toFixed(1)} seconds`);
}

function numbers() {
	const teeth = couplings().find(({ id }) => id === 'power-split');
	const [s, r] = [teeth.sun_teeth.value, teeth.ring_teeth.value];
	for (const { title, long, drive } of CASES) for (const t of [0, long]) {
		const [kmh, engine] = drive(t), now = speeds(kmh, engine);
		const off = s * now.mg1 + r * now.ring - (s + r) * now.ice;
		if (Math.abs(off) > 1e-6) throw new Error(`${title}: the power split is off by ${off}`);
		// Teeth that pass per frame, for the gear that comes closest to standing still on film.
		const perFrame = Math.max(...[[now.mg1, s], [now.ring, r], [now.mg2, 22], [now.planet + now.ice, 23], [now.idler, 18], [now.ring, 54]].map(([rpm, many]) => (Math.abs(rpm) * many) / 60 / SLOW / FPS));
		console.log(`${title.padEnd(24)} ${kmh} km/h: MG1 ${now.mg1.toFixed(0)}, engine ${now.ice.toFixed(0)}, ring ${now.ring.toFixed(0)}, MG2 ${now.mg2.toFixed(0)}, wheels ${now.wheels.toFixed(0)}; ${perFrame.toFixed(2)} teeth per frame`);
	}
}

const [task, value] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
mkdirSync(videos, { recursive: true });
if (task === '--part') await filmPart(...value.split('/').map(Number));
else if (task === '--join') await join_();
else if (task === '--numbers') numbers();
else if (task === '--at') await drawing(async (draw) => { for (const t of value.split(',').map(Number)) { writeFileSync(join(out, `at-${t}.jpg`), await draw({ width: WIDE, height: HIGH, states: moment(t) })); console.log(join(out, `at-${t}.jpg`)); } });
else if (task === '--stills') {
	for (const { name, wide, high, state, engine } of PICTURES.filter(({ name }) => !value || name.startsWith(value))) await drawing(async (draw) => { writeFileSync(join(videos, `${name}.png`), await draw({ width: wide, height: high, states: [state], png: true })); console.log(join(videos, `${name}.png`)); }, engine);
} else console.log(`${LONG.toFixed(1)} seconds, scenes from ${starts.map((one) => one.toFixed(1)).join(', ')}`);
