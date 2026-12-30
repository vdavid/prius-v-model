/**
 * Films of the physical tests, for people, in English and Hungarian, into private/videos/:
 *
 *   node blender/physics-films.mjs door-rain        # rain runs into the rear door, fills it, and leaves through a hole
 *   node blender/physics-films.mjs tailgate         # the struts' push against the tailgate's weight while it opens
 *
 * Six frames of each also go to .out/films/ to look at. Someone has to judge the motion by eye.
 */
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { lid, tailgate } from './balance.mjs';
import { withPage } from './browser.mjs';
import { follow } from './couplings.mjs';
import { falls, pools, rims, run } from './flow.mjs';
import { motions, nodesOf, poseOf, readId } from './motions.mjs';
import { opened, rain } from './rain.mjs';
import { assembly } from './stills.mjs';
import { skin } from './voxels.mjs';

const FPS = 30, WIDE = 1920, HIGH = 1080, out = join(import.meta.dirname, '.out/films'), videos = join(import.meta.dirname, '../private/videos');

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
sun.position.set(3, 3, -2);
scene.add(sun);
const camera = new T.PerspectiveCamera(24, ${WIDE / HIGH}, 0.05, 60);
const flat = Object.assign(document.createElement('canvas'), { width: ${WIDE}, height: ${HIGH} }), pen = flat.getContext('2d');
const ghost = (color, strength) => new T.ShaderMaterial({
	uniforms: { color: { value: new T.Color(color) }, strength: { value: strength } }, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide,
	vertexShader: 'varying vec3 n; varying vec3 v; void main() { n = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.0); v = -p.xyz; gl_Position = projectionMatrix * p; }',
	fragmentShader: 'uniform vec3 color; uniform float strength; varying vec3 n; varying vec3 v; void main() { float edge = 1.0 - abs(dot(normalize(n), normalize(v))); gl_FragColor = vec4(color, strength * (0.12 + pow(edge, 2.5))); }'
});
const root = new T.Group(), rest = new Map();
scene.add(root);
const find = (name) => root.getObjectByName(name);
/** looks: [[start of a node's name, color, strength]], the first that fits. What fits none isn't drawn. solid: drawn as metal. */
window.load = async ({ files, joins, looks, solid }) => {
	const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
	for (const file of files) root.add((await loader.loadAsync(file)).scene);
	root.updateMatrixWorld(true);
	for (const [node, onto] of joins) find(onto).attach(find(node));
	const title = (one) => { while (one && !one.name) one = one.parent; return (one?.name ?? '').replace(/^look-/, ''); };
	root.traverse((one) => {
		if (!one.isMesh) return;
		let name = one, fits;
		for (; name && !fits; name = name.parent) { const own = (name.name ?? '').replace(/^look-/, ''); fits = own && looks.find(([start]) => own.startsWith(start)); }
		if (!fits) { one.visible = false; return; }
		one.material = solid.some((start) => title(one).startsWith(start)) ? new T.MeshStandardMaterial({ color: fits[1], metalness: 0.5, roughness: 0.4 }) : ghost(fits[1], fits[2]);
	});
};
const plane = new T.Plane(new T.Vector3(0, -1, 0), -10);
let dots, big;
const spot = () => { const one = Object.assign(document.createElement('canvas'), { width: 64, height: 64 }), p = one.getContext('2d'), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(0.5, 'rgba(255,255,255,.9)'); g.addColorStop(1, 'rgba(255,255,255,0)'); p.fillStyle = g; p.fillRect(0, 0, 64, 64); return new T.CanvasTexture(one); };
window.water = async (color) => {
	const raw = await (await fetch('/pool')).arrayBuffer(), [n, m] = new Uint32Array(raw, 0, 2), shape = new T.BufferGeometry();
	shape.setAttribute('position', new T.BufferAttribute(new Float32Array(raw, 8, n), 3));
	shape.setIndex(new T.BufferAttribute(new Uint32Array(raw, 8 + n * 4, m), 1));
	shape.computeVertexNormals();
	scene.add(new T.Mesh(shape, new T.MeshPhysicalMaterial({ color, roughness: 0.25, clearcoat: 0.6, clippingPlanes: [plane], emissive: color, emissiveIntensity: 0.3 })));
	scene.add(new T.Mesh(shape, new T.MeshBasicMaterial({ color: new T.Color(color).lerp(new T.Color('#fff'), 0.45), side: T.BackSide, clippingPlanes: [plane] })));
	dots = new T.Points(new T.BufferGeometry(), new T.PointsMaterial({ size: 0.02, map: spot(), color: '#9fdcff', transparent: true, depthTest: false, depthWrite: false }));
	scene.add(dots);
};
const width = (text, size, weight = 500) => { pen.font = weight + ' ' + size + 'px system-ui'; return pen.measureText(text).width; };
const print = (text, x, y, size, color = '#ffffff', weight = 500) => { pen.font = weight + ' ' + size + 'px system-ui'; pen.fillStyle = color; pen.fillText(text, x, y); };
/** Draws once, and writes over it in each language. */
window.frame = ({ level, points, pose = {}, view, turn = 0, texts, bars }) => {
	if (level !== undefined) plane.constant = level;
	if (points) { dots.geometry.dispose(); dots.geometry = new T.BufferGeometry(); dots.geometry.setAttribute('position', new T.BufferAttribute(Float32Array.from(points), 3)); dots.frustumCulled = false; }
	for (const [name, { turn: by, about = [1, 0, 0], slide = [0, 0, 0] }] of Object.entries(pose)) {
		const node = find(name);
		if (!node) continue;
		if (!rest.has(name)) rest.set(name, [node.position.clone(), node.quaternion.clone()]);
		const [p, q] = rest.get(name);
		node.position.copy(p).add(new T.Vector3(...slide));
		if (by === undefined) node.quaternion.copy(q); else node.quaternion.setFromAxisAngle(new T.Vector3(...about), (by * Math.PI) / 180);
	}
	camera.fov = view.fov;
	camera.setViewOffset(${WIDE}, ${HIGH}, -(view.aside?.[0] ?? 0), -(view.aside?.[1] ?? 40), ${WIDE}, ${HIGH});
	camera.updateProjectionMatrix();
	camera.position.copy(new T.Vector3(...view.from).sub(new T.Vector3(...view.at)).applyAxisAngle(new T.Vector3(0, 1, 0), turn).add(new T.Vector3(...view.at)));
	camera.lookAt(...view.at);
	renderer.render(scene, camera);
	return texts.map(({ title, step, big, small, foot, labels = [] }) => {
		pen.drawImage(c, 0, 0);
		print(title, 64, 100, 54, '#ffffff', 700);
		print(step, 64, 162, 38, '#c4ced6');
		print(big, ${WIDE} - 64 - width(big, 64, 700), 104, 64, '#ffffff', 700);
		print(small, ${WIDE} - 64 - width(small, 30), 152, 30, '#c4ced6');
		(bars ?? []).forEach(({ share, color }, k) => {
			const y = 820 + k * 90;
			print(labels[k], 64, y - 14, 30);
			pen.fillStyle = '#26323c'; pen.fillRect(64, y, 520, 26);
			pen.fillStyle = color; pen.fillRect(64, y, 520 * Math.min(1, share), 26);
		});
		print(foot, 64, ${HIGH} - 44, 28, '#93a1ac');
		return flat.toDataURL('image/jpeg', 0.95).slice(23);
	});
};
window.ready = true;
</script>`;

/** One picture per frame and language straight into ffmpeg. The second language's file ends in `-hu`. */
async function filmed(name, files, setup, frames) {
	[out, videos].forEach((folder) => mkdirSync(folder, { recursive: true }));
	const made = ['', '-hu'].map((end) => { const file = join(videos, `${name}${end}.mp4`); const maker = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-threads', '4', '-preset', 'medium', '-crf', '19', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] }); return { file, maker, done: once(maker, 'exit') }; });
	await withPage(page, files, async (tab) => {
		await setup(tab);
		for (const [k, frame] of frames.entries()) {
			const both = await tab.evaluate((one) => window.frame(one), frame);
			for (const [n, { maker }] of made.entries()) {
				const jpg = Buffer.from(both[n], 'base64');
				if (k % Math.ceil(frames.length / 6) === Math.ceil(frames.length / 12)) writeFileSync(join(out, `${name}${n ? '-hu' : ''}-${k}.jpg`), jpg);
				if (!maker.stdin.write(jpg)) await once(maker.stdin, 'drain');
			}
		}
	});
	for (const { file, maker, done } of made) {
		maker.stdin.end();
		if ((await done)[0]) throw new Error('ffmpeg failed');
		console.log(`${file}: ${(frames.length / FPS).toFixed(1)} seconds`);
	}
}

const models = (names) => Object.fromEntries(names.map((name) => [`/m-${name}.glb`, assembly(name).file]));
const liters = (v, comma) => { const text = v.toFixed(1); return `${comma ? text.replace('.', ',') : text} l`; };

async function doorRain() {
	const { grid, flow, rim, sources, standing: [pool] } = await rain('rear-door-slot', { mesh: true });
	if (!pool || pool.liters < 1) throw new Error("The door doesn't hold water any more: this film's story is over");
	const row = (i) => grid.middle(i)[1], low = pool.low[1], top = pool.rim;
	const { points, index } = skin(grid, pool.cubes, 2);
	mkdirSync(out, { recursive: true });
	const file = join(out, 'pool.bin');
	writeFileSync(file, Buffer.concat([new Uint8Array(Uint32Array.of(points.length, index.length).buffer), new Uint8Array(points.map((v) => v / 1000).buffer), new Uint8Array(index.buffer)]));
	// How high it stands with a share of its water.
	const heights = Float32Array.from(pool.cubes, row).sort(), level = (share) => (share <= 0 ? low - 5 : heights[Math.min(heights.length - 1, Math.floor(share * heights.length))] + 1);
	const glass = grid.names.indexOf('rear-door-window-left');
	/** The way down the outside of the glass, above a source. */
	const above = (i) => {
		const c = grid.cell(grid.middle(i)), way = [];
		for (let y = c[1]; y < grid.n[1]; y += 3) { let x = grid.n[0] - 1; while (x > 0 && !(grid.kind[grid.index(x, y, c[2])] && grid.part[grid.index(x, y, c[2])] === glass)) x--; if (x <= 0) break; way.unshift(grid.middle(grid.index(x + 1, y, c[2]))); }
		// Above the box the glass goes on as straight as it ends.
		if (way.length > 2) { const [a, b] = [way[0], way[Math.min(6, way.length - 1)]], lean = (a[0] - b[0]) / (a[1] - b[1]); for (let y = a[1] + 8; y < 1440; y += 8) way.unshift([a[0] + lean * (y - a[1]), y, a[2]]); }
		return way;
	};
	const ways = (from, ends, many) => Array.from({ length: many }, (_, n) => {
		let i = ends[Math.floor(ends.length * ((n * 0.6180339887) % 1))];
		const way = [];
		for (; from[i] !== i; i = from[i]) way.push(grid.middle(i));
		way.push(grid.middle(i));
		way.reverse();
		const whole = [...above(i), ...way];
		for (let r = 0; r < 3; r++) for (let k = 1; k < whole.length - 1; k++) whole[k] = whole[k].map((v, j) => (whole[k - 1][j] + v + whole[k + 1][j]) / 3);
		return whole;
	});
	const first = ways(flow.from, pool.cubes.filter((i) => row(i) < low + 12), 260);
	opened(grid, pool.low);
	const after = run(grid, rims(grid), sources.filter((i) => !grid.kind[i])), below = grid.cell([0, 280, 0])[1];
	const leaving = Array.from(after.wet).filter((i) => grid.cell(grid.middle(i))[1] === below && Math.hypot(grid.middle(i)[0] - pool.low[0], grid.middle(i)[2] - pool.low[2]) < 25);
	if (!leaving.length) throw new Error('The hole leads nowhere');
	const second = ways(after.from, leaving, 260);
	const RUN = 2.2, FILL = 9, HOLD = 2.5, EMPTY = 6, END = 2.5, total = RUN + FILL + HOLD + EMPTY + END, frames = [];
	const words = (now, water) => [
		{ title: 'Why a car door has holes in its lowest edge', step: now < RUN ? 'Rain runs down the glass, and into the door' : now < RUN + FILL ? 'Without a way out, the door fills up' : now < RUN + FILL + HOLD ? 'Now it would spill over the inner frame, toward the cabin' : 'With one hole of 10 mm in the lowest place, it all runs out', big: liters(water), small: 'of water in the door', foot: 'From a 3D model. Shows where water gets by gravity. Time and drops are only for show.' },
		{ title: 'Miért van lyuk az autóajtó legalján?', step: now < RUN ? 'Az eső lefolyik az üvegen, be az ajtóba' : now < RUN + FILL ? 'Ha nincs hol kifolynia, megtelik az ajtó' : now < RUN + FILL + HOLD ? 'Innen már a belső lemezen át folyna, az utastér felé' : 'Egyetlen 10 mm-es lyuk a legalján, és mind kifolyik', big: liters(water, true), small: 'víz az ajtóban', foot: '3D modellből. Azt mutatja, hová jut a víz a súlyától. Az idő és a cseppek csak szemléltetnek.' }
	];
	for (let k = 0; k < total * FPS; k++) {
		const now = k / FPS, full = RUN + FILL, open = full + HOLD;
		const share = now < RUN ? 0 : now < full ? (now - RUN) / FILL : now < open ? 1 : Math.max(0, 1 - (now - open) / EMPTY) ** 1.5, y = level(share), dots = [];
		for (const [way, n, set] of [...first.map((way, n) => [way, n, 0]), ...second.map((way, n) => [way, n, 1])]) {
			// Drops set off at their own times, each again and again.
			const start = ((n * 0.7548776662) % 1) * 1.6, t = now - start;
			if (t < 0) continue;
			const turn = Math.floor(t / 1.6), at = (t / 1.6) % 1, born = start + turn * 1.6;
			if (set !== (born >= open - 0.6 ? 1 : 0)) continue;
			const p = way[Math.min(way.length - 1, Math.floor(at ** 1.3 * way.length))];
			if (share > 0 && p[1] < y && p[1] > low - 4) continue;
			dots.push(...p.map((v) => v / 1000));
		}
		// Below the hole they fall on.
		if (now > open) for (let n = 0; n < 24; n++) { const t = ((now - open) * 1.4 + n / 24) % 1; if (now - open > t / 1.4) dots.push(pool.low[0] / 1000 + 0.004 * Math.sin(n * 9), (low - 20) / 1000 - 0.28 * t * t, pool.low[2] / 1000 + 0.004 * Math.cos(n * 7)); }
		frames.push({ level: y / 1000, points: dots, view: { from: [3.1, 1.25, -2.15], at: [0.74, 0.76, -0.7], fov: 27, aside: [160, 0] }, turn: (now / total - 0.5) * 0.5, texts: words(now, pool.liters * share) });
	}
	const names = ['body', 'doors', 'glass'];
	await filmed('door-rain', { ...models(names), '/pool': file }, async (tab) => {
		await tab.evaluate((all) => window.load(all), { files: Object.keys(models(names)), joins: [], solid: [], looks: [['rear-door-window-left', '#8fd0e8', 0.5], ['rear-door-inner-frame-left', '#9fb4c2', 0.6], ['rear-door-left', '#8fc3e6', 0.6], ['rear-door-seal-left', '#5f7f96', 0.12]] });
		await tab.evaluate((color) => window.water(color), '#2f9bff');
	}, frames);
}

async function tailgateFilm() {
	const given = await tailgate(), { wide } = given, all = motions();
	const start = Array.from({ length: 90 }, (_, a) => a).find((a) => { const one = lid(given, a); return one.gives > one.needs; });
	if (start === undefined) throw new Error("The struts don't hold it any more: this film's story is over");
	const steps = [];
	// A hand lifts it to where the struts win, and from there they do, held back by their oil.
	const HAND = 2.5;
	for (let k = 0; k < HAND * FPS; k++) steps.push({ a: ((start + 3) * (1 - Math.cos((Math.PI * k) / (HAND * FPS)))) / 2, hand: true });
	for (let a = start + 3, k = 0; a < wide && k < 9 * FPS; k++) { const one = lid(given, a); a += Math.max(3, Math.min(24, 2.2 * (one.gives - one.needs) + 4)) / FPS; steps.push({ a: Math.min(a, wide) }); }
	const still = Array.from({ length: 1.2 * FPS }, () => ({ a: 0, wait: true })), end = Array.from({ length: 2.5 * FPS }, () => ({ a: wide, done: true }));
	const list = [...still, ...steps, ...end];
	const frames = list.map(({ a, hand, wait, done }, k) => {
		const one = lid(given, a), known = Object.fromEntries(Object.entries(follow({ 'tailgate-turn': a })).filter(([id]) => nodesOf(all.get(readId(id).name) ?? {}).length));
		const [needs, gives] = [Math.round(one.needs), Math.round(one.gives)];
		return {
			pose: poseOf(known, all), view: { from: [4.6, 2.0, -5.4], at: [0, 1.2, -2.05], fov: 24, aside: [230, 40] }, turn: (k / list.length - 0.5) * 0.35, bars: [{ share: gives / 200, color: '#ffa23f' }, { share: needs / 200, color: '#5fb2ff' }],
			texts: [
				{ title: 'What holds the tailgate up', step: wait ? 'Closed: its weight pulls harder than the struts push' : hand ? 'So a hand has to help at first' : done ? 'And it stays up by itself' : 'From here, the two gas struts are stronger', big: `${Math.round(a)}°`, small: `about ${Math.round(given.kg)} kg on two struts of 555 N`, foot: 'From a 3D model. The weight is an estimate, ± 25%. Speed is only for show.', labels: [`Struts lift: ${gives} Nm`, `Weight pulls: ${needs} Nm`] },
				{ title: 'Mi tartja fenn a csomagtérajtót?', step: wait ? 'Csukva a súlya erősebb, mint a teleszkópok' : hand ? 'Ezért eleinte kézzel kell segíteni' : done ? 'És magától fent is marad' : 'Innen a két gázteleszkóp az erősebb', big: `${Math.round(a)}°`, small: `kb. ${Math.round(given.kg)} kg két 555 N-os teleszkópon`, foot: '3D modellből. A súly becslés, ± 25%. A sebesség csak szemléltet.', labels: [`A teleszkópok emelik: ${gives} Nm`, `A súlya húzza: ${needs} Nm`] }
			]
		};
	});
	const names = ['body', 'glass', 'tailgate', 'lamps'];
	await filmed('tailgate', models(names), (tab) => tab.evaluate((all) => window.load(all), { files: Object.keys(models(names)), joins: [['tailgate-insides', 'tailgate'], ['glass-on-tailgate', 'tailgate'], ['lamps-on-tailgate', 'tailgate']], solid: ['tailgate-strut'], looks: [['tailgate-strut', '#ffa23f', 1], ['tailgate-seal', '#5f7f96', 0.1], ['tailgate', '#8fc3e6', 0.3], ['rear-window', '#8fd0e8', 0.25], ['roof', '#5f7f96', 0.14], ['side-panel', '#5f7f96', 0.14], ['rear-door', '#5f7f96', 0.08], ['quarter-window', '#5f7f96', 0.1], ['rear-bumper', '#5f7f96', 0.14], ['tail-lamp', '#e06a5a', 0.15], ['spoiler', '#8fc3e6', 0.2]] }), frames);
}

const FILMS = { 'door-rain': doorRain, tailgate: tailgateFilm };
for (const name of process.argv.slice(2)) await (FILMS[name] ?? (() => { throw new Error(`Films: ${Object.keys(FILMS).join(', ')}`); }))();
