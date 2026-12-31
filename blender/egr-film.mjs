/**
 * The film of the exhaust gas that goes back into the engine, into private/videos/egr.mp4 and egr-hu.mp4:
 *
 *   node web/scripts/journey-film.mjs         # first: its opening, from the whole car to the EGR, out of the lesson's journey. Needs `pnpm prepare-data` in web/
 *   node blender/egr-film.mjs                 # then the rest, and both joined: about three minutes
 *   node blender/egr-film.mjs --look 3 0.5    # one picture: scene 3, half way through, into .out/films/
 *
 * Where the gas goes and how much: gas-way.mjs, as in the site's lesson. Someone has to judge the motion by eye.
 */
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { withPage } from './browser.mjs';
import { gasOf } from './gas-way.mjs';
import { assembly } from './stills.mjs';

const FPS = 30, WIDE = 1920, HIGH = 1080, out = join(import.meta.dirname, '.out/films');
// Also from a worktree, into the main clone's.
const main = dirname(execFileSync('git', ['rev-parse', '--path-format=absolute', '--git-common-dir'], { cwd: import.meta.dirname, encoding: 'utf8' }).trim());
const videos = join(main, 'private/videos');

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { dress } from '/materials/dress.mjs';
import { light } from '/materials/lights.mjs';
import { COLD, DISC, HOT, WAYS } from '/gas-way.mjs';
const renderer = new T.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(${WIDE}, ${HIGH});
renderer.toneMapping = T.NeutralToneMapping;
renderer.toneMappingExposure = 1.35;
renderer.autoClear = false;
const { environment, sun } = light(T, renderer, 'studio', { size: 512 });
const [scene, over] = [new T.Scene(), new T.Scene()];
scene.background = new T.Color('#0e151c');
scene.environment = environment;
sun.position.set(3, 5, 4); sun.castShadow = false;
scene.add(sun, sun.target);
const camera = new T.PerspectiveCamera(24, ${WIDE / HIGH}, 0.03, 30), car = new T.Group();
scene.add(car);
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const library = (await loader.loadAsync('/materials/light.glb')).scene;
for (const name of ['intake', 'exhaust']) { const one = (await loader.loadAsync('/m-' + name + '.glb')).scene; dress(one, library); car.add(one); }
const OFF = /^(air-|crankcase|mount-(air|crankcase|front|tail|heat|exhaust-manifold-(shield|stay))|front-pipe|tail-pipe|heat-recovery|exhaust-hanger|exhaust-manifold-(shield|stay))/;
car.traverse((one) => { if (OFF.test(one.name)) one.visible = false; });
const both = new Set();
car.traverse((one) => { if (one.isMesh) for (const m of [one.material].flat()) both.add(m); });
for (const m of both) m.side = T.DoubleSide;
car.updateMatrixWorld(true);
const plunger = car.getObjectByName('egr-valve-plunger'), rotor = car.getObjectByName('egr-valve-rotor'), rest = plunger.position.clone();
const dice = (k) => { const v = Math.sin(k * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
const beside = ([x, y, z], k, wall) => { const turn = dice(k + 31) * Math.PI * 2, r = 0.0065 * (wall || Math.sqrt(dice(k + 57))); return [x + r * Math.cos(turn), y + r * Math.sin(turn), z + r * Math.sin(turn * 3) * 0.7]; };
const MANY = 420, WAIT = 60, SOOT = 650, balls = (r, n, color) => { const one = new T.InstancedMesh(new T.SphereGeometry(r, 12, 9), new T.MeshBasicMaterial(color ? { color } : {}), n); one.frustumCulled = false; over.add(one); return one; };
const soot = balls(0.0037, SOOT, '#15110e'), still = balls(0.003, WAIT), gas = balls(0.003, MANY), spot = new T.Matrix4(), tint = new T.Color(), hot = new T.Color('#ff8a4c'), cool = new T.Color('#ffc59b');
for (let k = 0; k < SOOT; k++) { const way = WAYS[k % 4], s = 0.6 + dice(k + 77); soot.setMatrixAt(k, spot.makeTranslation(...beside(way.at(HOT + dice(k + 900) * (way.long - HOT - 0.06)), k, 1)).scale(new T.Vector3(s, s, s))); }
const far = Array.from({ length: MANY }, (_, k) => dice(k));
const flat = Object.assign(document.createElement('canvas'), { width: ${WIDE}, height: ${HIGH} }), pen = flat.getContext('2d');
const print = (text, x, y, size, color = '#ffffff', weight = 500) => { pen.font = weight + ' ' + size + 'px system-ui'; pen.fillStyle = color; pen.fillText(text, x, y); };
const round = (x, y, w, h, r, fill) => { pen.beginPath(); pen.roundRect(x, y, w, h, r); pen.fillStyle = fill; pen.fill(); };
/** One cylinder, by eye: a hundred dots, and as many orange ones as the share is. */
function cylinder({ share, heat, pull, on }, words) {
	pen.save(); pen.globalAlpha = on;
	const X = 1130, Y = 300;
	round(X - 40, Y - 50, 770, 500, 28, 'rgba(8,12,16,.86)');
	const burn = 'hsl(' + (46 - 34 * heat) + ' 100% ' + (66 - 12 * heat) + '%)', g = pen.createRadialGradient(X + 160, Y, 0, X + 160, Y, 330);
	g.addColorStop(0, burn); g.addColorStop(1, 'rgba(0,0,0,0)');
	pen.globalAlpha = on * (0.2 + 0.75 * heat); round(X + 14, Y + 10, 292, 290, 20, g); pen.globalAlpha = on;
	pen.strokeStyle = '#a1aab2'; pen.lineWidth = 10; pen.lineCap = 'round'; pen.beginPath(); pen.moveTo(X, Y + 420); pen.lineTo(X, Y + 50); pen.quadraticCurveTo(X, Y, X + 60, Y); pen.lineTo(X + 260, Y); pen.quadraticCurveTo(X + 320, Y, X + 320, Y + 50); pen.lineTo(X + 320, Y + 420); pen.stroke();
	for (let k = 0; k < 100; k++) { pen.beginPath(); pen.arc(X + 32 + ((k * 0.618034 + 0.09 * Math.sin(k * 12.9)) % 1 + 1) % 1 * 256, Y + 36 + ((k * 0.754878 + 0.09 * Math.sin(k * 78.2)) % 1 + 1) % 1 * 240, 7.5, 0, 7); pen.fillStyle = k < share ? '#ff8a4c' : '#5aa8ff'; pen.fill(); }
	round(X + 10, Y + 310, 300, 96, 12, '#5d666f'); pen.fillStyle = '#2b3137'; pen.fillRect(X + 10, Y + 330, 300, 7); pen.fillRect(X + 10, Y + 350, 300, 7);
	print(Math.round(share) + '%', X + 370, Y + 60, 76, '#ffffff', 700); print(words[0], X + 370, Y + 104, 28, '#dbe2e8');
	[[words[1], heat, burn], [words[2], pull, '#f3f5f6']].forEach(([name, by, color], k) => { const y = Y + 200 + 120 * k; print(name, X + 370, y, 28, '#dbe2e8'); round(X + 370, y + 18, 300, 18, 9, '#2b3137'); round(X + 370, y + 18, Math.max(18, 300 * by), 18, 9, color); });
	pen.restore();
}
window.frame = ({ open, flow, dirt, seconds, view, panel, texts }) => {
	plunger.position.copy(rest).add(new T.Vector3(0, -0.005 * open, 0));
	rotor.rotation.y = 2 * Math.PI * open;
	const away = view.hide && new RegExp(view.hide), until = view.until ? DISC + view.until : 9;
	car.traverse((one) => { if (one.name) one.visible = !OFF.test(one.name) && !away?.test(one.name); });
	const plane = view.cut ? [new T.Plane(new T.Vector3(-1, 0, 0), view.cut)] : [];
	gas.count = Math.round((MANY * flow) / 15);
	for (let k = 0; k < gas.count; k++) {
		const way = WAYS[k % 4];
		far[k] = (far[k] + (seconds / 6) * (0.8 + 0.4 * dice(k + 5))) % 1;
		const by = far[k] * way.long > until ? 0 : far[k] * way.long;
		gas.setMatrixAt(k, spot.makeTranslation(...beside(way.at(by), k)));
		gas.setColorAt(k, tint.copy(hot).lerp(cool, Math.min(Math.max((by - HOT) / (COLD - HOT), 0), 1)));
	}
	still.count = Math.round(WAIT * Math.max(0, 1 - flow));
	for (let k = 0; k < still.count; k++) { const by = dice(k + 400) * (DISC - 0.012); still.setMatrixAt(k, spot.makeTranslation(...beside(WAYS[0].at(by), k))); still.setColorAt(k, tint.copy(hot).lerp(cool, by > HOT ? 0.35 : 0)); }
	soot.count = Math.round(SOOT * dirt);
	for (const one of [gas, still]) { one.instanceMatrix.needsUpdate = true; if (one.instanceColor) one.instanceColor.needsUpdate = true; }
	camera.position.set(...view.from); camera.fov = view.fov; camera.updateProjectionMatrix(); camera.lookAt(...view.at);
	renderer.clear(); renderer.clippingPlanes = plane; renderer.render(scene, camera); renderer.clippingPlanes = []; renderer.clearDepth(); renderer.render(over, camera);
	return texts.map(({ title, line, foot, words }) => {
		pen.drawImage(c, 0, 0);
		for (const [y, h, from, to] of [[0, 230, 0.8, 0], [${HIGH} - 130, 130, 0, 0.8]]) { const g = pen.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, 'rgba(8,12,16,' + from + ')'); g.addColorStop(1, 'rgba(8,12,16,' + to + ')'); pen.fillStyle = g; pen.fillRect(0, y, ${WIDE}, h); }
		if (panel.on > 0) cylinder(panel, words);
		print(title, 64, 98, 52, '#ffffff', 700);
		print(line, 64, 160, 38, '#dbe2e8');
		print(foot, 64, ${HIGH} - 40, 28, '#a9b5be');
		return flat.toDataURL('image/jpeg', 0.95).slice(23);
	});
};
window.ready = true;
</script>`;

const VIEWS = {
	all: { from: [1.25, 1.2, 2.45], at: [0, 0.68, 1.47], fov: 22 },
	cooler: { from: [0.78, 0.98, 1.42], at: [0.128, 0.75, 1.375], fov: 24, cut: 0.131, hide: '^(intake-manifold|throttle|egr-pipe|mount-(intake|throttle|egr-pipe)|egr-inlet)', until: 0.16 },
	valve: { from: [0.56, 0.9, 1.44], at: [0.128, 0.775, 1.492], fov: 23, cut: 0.131, hide: '^(intake-manifold|throttle|egr-pipe|mount-(intake|throttle|egr-pipe)|egr-inlet|exhaust-manifold)', until: 0.16 },
	manifold: { from: [0.25, 1.1, 0.95], at: [-0.1, 0.73, 1.64], fov: 26, hide: '^exhaust-manifold' },
	beside: { from: [1.25, 1.2, 2.45], at: [0.17, 0.68, 1.29], fov: 26 }
};
const WORDS = { en: ['exhaust gas in the cylinder', 'Heat of the burn', 'Effort lost to suction'], hu: ['kipufogógáz a hengerben', 'Az égés hője', 'Amennyit a szívás elvisz'] };
const HARD = { load: 90, temp: 90, soot: 0 };
/** Seconds, a view, what the engine does at the start and the end, and what it says. */
const STORY = [
	{ view: 'cooler', s: 6.5, from: HARD, en: ['First, the cooler cools the gas', 'Orange is exhaust gas, and paler where it has cooled. Coolant flows around these flat ways'], hu: ['Először a hűtő lehűti a gázt', 'Narancssárga a kipufogógáz, és ahol halványabb, ott már lehűlt. A járatok körül hűtővíz folyik'] },
	{ view: 'valve', s: 4.5, from: { ...HARD, temp: 20 }, en: ['The valve is shut in a cold engine', 'And when it idles: exhaust gas would make the burn stumble'], hu: ['Hideg motornál zárva a szelep', 'Alapjáraton is, mert a kipufogógáztól akadozna az égés'] },
	{ view: 'valve', s: 5.5, from: { ...HARD, temp: 58 }, to: { ...HARD, temp: 82 }, en: ['Warm and at work, it opens', 'A small step motor pushes the disc off its seat'], hu: ['Ha meleg a motor, és dolgozik, kinyit', 'Egy kis léptetőmotor tolja ki a tányért a helyéről'] },
	{ view: 'manifold', s: 6, from: HARD, en: ['Each cylinder gets the same', 'In the intake manifold the way splits in two, and in two again'], hu: ['Minden henger ugyanannyit kap', 'A szívósorban kétfelé ágazik az út, aztán megint kétfelé'] },
	{ view: 'beside', s: 8, panel: true, from: { ...HARD, load: 60, temp: 58 }, to: { ...HARD, load: 60 }, en: ['What it’s good for', 'A cooler burn, no knocking, and the engine breathes more easily'], hu: ['Mire jó ez?', 'Hűvösebb az égés, nem kopog a motor, és könnyebben is szív'] },
	{ view: 'beside', s: 7, panel: true, from: { ...HARD, load: 60 }, to: { ...HARD, load: 60, soot: 100 }, en: ['Over the years, soot builds up', 'The valve opens farther, but less and less gets through'], hu: ['Az évek alatt lerakódik a korom', 'A szelep hiába nyit ki jobban, egyre kevesebb gáz jut át'] },
	{ view: 'all', s: 6, from: { ...HARD, soot: 85 }, to: { ...HARD, soot: 85 }, en: ['Measure before you take it apart', 'The car tests the flow by itself, and a good OBD app shows the number'], hu: ['Előbb mérni, aztán szétszedni', 'Az autó magától teszteli, mennyi gáz jut át. Egy jobb OBD-alkalmazás ki is írja'] }
];
const FOOT = { en: 'Simplified, and much slower than real. The valve’s inside and the ways in the manifold are partly guessed', hu: 'Egyszerűsített, és a valóságosnál sokkal lassabb. A szelep belseje és a szívósor járatai részben becslések' };
const smooth = (t) => { const x = Math.min(Math.max(t, 0), 1); return x * x * (3 - 2 * x); };

function shot({ view, from, to = from, panel, s, en, hu }, by, seconds) {
	const t = smooth((by - 0.2) / 0.6), now = Object.fromEntries(Object.keys(from).map((key) => [key, from[key] + (to[key] - from[key]) * t]));
	const { open, share, heat, pull } = gasOf(now), one = VIEWS[view], turn = (view === 'all' ? 0.5 : 0.12) * (by - 0.5), [x, z] = [one.from[0] - one.at[0], one.from[2] - one.at[2]];
	const seen = [one.at[0] + x * Math.cos(turn) + z * Math.sin(turn), one.from[1], one.at[2] - x * Math.sin(turn) + z * Math.cos(turn)];
	return { open, flow: share, dirt: now.soot / 100, seconds, view: { ...one, from: seen }, panel: panel ? { on: 1, share, heat, pull } : { on: 0 }, texts: [['en', en], ['hu', hu]].map(([lang, [title, line]]) => ({ title, line, foot: FOOT[lang], words: WORDS[lang] })) };
}
const files = () => { mkdirSync(out, { recursive: true }); return { ...Object.fromEntries(['intake', 'exhaust'].map((name) => [`/m-${name}.glb`, assembly(name).file])), '/gas-way.mjs': join(import.meta.dirname, 'gas-way.mjs') }; };

const [, , flag, which, when] = process.argv;
if (flag === '--look') {
	await withPage(page, files(), async (tab) => {
		for (const k of which === 'all' ? STORY.keys() : [+which]) {
			const pictures = await tab.evaluate((one) => window.frame(one), shot(STORY[k], +(when ?? 0.5), 0.1));
			pictures.forEach((data, n) => writeFileSync(join(out, `egr-${k}-${['en', 'hu'][n]}.jpg`), Buffer.from(data, 'base64')));
		}
	});
} else {
	mkdirSync(videos, { recursive: true });
	mkdirSync(out, { recursive: true });
	const names = ['egr', 'egr-hu'].map((name) => join(out, `${name}-rest.mp4`));
	const makers = names.map((file) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-threads', '4', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', file], { stdio: ['pipe', 'inherit', 'inherit'] }));
	await withPage(page, files(), async (tab) => {
		for (const scene of STORY) {
			const many = Math.round(scene.s * FPS);
			for (let k = 0; k < many; k++) {
				const pictures = await tab.evaluate((one) => window.frame(one), shot(scene, k / many, 1 / FPS));
				for (const [n, data] of pictures.entries()) if (!makers[n].stdin.write(Buffer.from(data, 'base64'))) await once(makers[n].stdin, 'drain');
			}
		}
	});
	for (const maker of makers) { maker.stdin.end(); await once(maker, 'exit'); }
	// The opening melts into the rest within half a second.
	for (const [k, name] of ['egr', 'egr-hu'].entries()) {
		const opening = join(out, `${name}-opening.mp4`), film = join(videos, `${name}.mp4`);
		const long = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', opening], { encoding: 'utf8' });
		execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', opening, '-i', names[k], '-filter_complex', `[0:v][1:v]xfade=transition=fade:duration=0.5:offset=${long - 0.5}`, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', film]);
		console.log(`${(long - 0.5 + STORY.reduce((sum, { s }) => sum + s, 0)).toFixed(1)} seconds: ${film}`);
	}
}
