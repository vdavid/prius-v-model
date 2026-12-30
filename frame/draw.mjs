/**
 * Draws the hard points with their errors over the see-through car, from the side, top, and front, into renders/frame.webp:
 *
 *   node frame/draw.mjs [<car-logger's prius-plus.glb>]
 *
 * The car is only for finding one's way: car-logger's drawn one, pulled to the real wheelbase, overhangs, width, and height.
 */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { withPage } from '../blender/browser.mjs';

const root = resolve(import.meta.dirname, '..');
const car = resolve(process.argv[2] ?? join(root, '../car-logger/ui/model/prius-plus.glb'));
if (!existsSync(car)) throw new Error(`No car at ${car}. Say where car-logger's prius-plus.glb is`);
const { points, regions } = JSON.parse(readFileSync(join(import.meta.dirname, 'points.json'), 'utf8'));

const page = `<!doctype html><meta charset="utf8"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module">
import * as T from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const S = 0.46;
// Each view: what goes right and what goes up, as [axis, sign], and the middle of the picture in mm.
const VIEWS = {
	side: { title: 'From the left', right: [2, -1], up: [1, 1], middle: [0, 800, 0], size: [2230, 860], at: [0, 90], eye: [1, 0, 0] },
	top: { title: 'From above (the car\\'s left is below)', right: [2, -1], up: [0, -1], middle: [0, 800, 0], size: [2230, 960], at: [0, 950], eye: [0, 1, 0] },
	front: { title: 'From the front', right: [0, 1], up: [1, 1], middle: [0, 800, 0], size: [960, 860], at: [2230, 90], eye: [0, 0, 1] }
};
const COLOR = { close: '#0a7d4f', rough: '#b86a00', loose: '#c02a2a' };
const grade = ({ error }) => { const e = Math.max(...error.filter((v) => v !== null)); return e <= 30 ? 'close' : e <= 60 ? 'rough' : 'loose'; };
const real = ([x, y, z]) => [x / 0.98, (y - 342) * 0.96 + 326, z > 1422 ? 1390 + (z - 1422) * 1.03 : z < -1460 ? -1390 + (z + 1460) * 1.086 : -1390 + ((z + 1460) * 2780) / 2882];
const file = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/car.glb');
file.scene.updateWorldMatrix(true, true);
const scene = new T.Scene();
const skin = new T.MeshBasicMaterial({ color: '#4a6078', transparent: true, opacity: 0.045, depthWrite: false, side: T.DoubleSide });
const line = new T.LineBasicMaterial({ color: '#33475b', transparent: true, opacity: 0.2, depthWrite: false });
file.scene.traverse((node) => {
	if (!node.isMesh) return;
	for (let up = node; up; up = up.parent) if (/^(workshop|person|trim-floor|inner|opening|brake)/.test(up.name)) return;
	const from = node.geometry.getAttribute('position');
	const to = new Float32Array(from.count * 3);
	const v = new T.Vector3();
	for (let i = 0; i < from.count; i++) to.set(real(v.fromBufferAttribute(from, i).applyMatrix4(node.matrixWorld).multiplyScalar(1000).toArray()), i * 3);
	const shape = new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(to, 3)).setIndex(node.geometry.index);
	scene.add(new T.Mesh(shape, skin), new T.LineSegments(new T.EdgesGeometry(shape, 40), line));
});
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true });
window.draw = async (points, regions) => {
	const [W, rows] = [3190, Math.ceil(points.length / 4)];
	const canvas = new OffscreenCanvas(W, 1950 + rows * 25 + 60);
	const pen = canvas.getContext('2d');
	const text = (words, x, y, font = '20px sans-serif', color = '#1b2733') => { pen.font = font; pen.fillStyle = color; pen.fillText(words, x, y); };
	pen.fillStyle = '#fbfaf7';
	pen.fillRect(0, 0, W, canvas.height);
	text('The frame of hard points', 30, 50, 'bold 34px sans-serif');
	text('Bars show how far off each point may be, nine times out of ten. Numbers are listed below. Points on both sides are numbered on the left only.', 470, 48, '22px sans-serif');
	for (const { title, right, up, middle, size: [w, h], at: [left, top], eye } of Object.values(VIEWS)) {
		renderer.setSize(w, h, false);
		const camera = new T.OrthographicCamera(-w / 2 / S, w / 2 / S, h / 2 / S, -h / 2 / S, 10, 20000);
		camera.position.fromArray(middle).addScaledVector(new T.Vector3(...eye), 9000);
		camera.up.set(0, 0, 0).setComponent(up[0], up[1]);
		camera.lookAt(...middle);
		renderer.setClearColor(0, 0);
		renderer.render(scene, camera);
		pen.drawImage(renderer.domElement, left, top);
		text(title, left + 30, top + 24, 'bold 22px sans-serif');
		const place = (one) => [left + w / 2 + (one[right[0]] - middle[right[0]]) * right[1] * S, top + h / 2 - (one[up[0]] - middle[up[0]]) * up[1] * S];
		const labels = [];
		const dots = [];
		points.forEach((point, k) => {
			if (point.at[right[0]] === null || point.at[up[0]] === null) return;
			for (const side of point.mirror ? [1, -1] : [1]) {
				const [x, y] = place([point.at[0] * side, point.at[1], point.at[2]]);
				const [ex, ey] = [point.error[right[0]] * S, point.error[up[0]] * S];
				pen.strokeStyle = pen.fillStyle = COLOR[grade(point)];
				pen.globalAlpha = 0.09;
				pen.beginPath();
				pen.ellipse(x, y, ex, ey, 0, 0, 7);
				pen.fill();
				pen.globalAlpha = 0.85;
				pen.lineWidth = 2;
				pen.beginPath();
				pen.moveTo(x - ex, y); pen.lineTo(x + ex, y); pen.moveTo(x, y - ey); pen.lineTo(x, y + ey);
				pen.stroke();
				pen.globalAlpha = 1;
				pen.beginPath();
				pen.arc(x, y, 3.5, 0, 7);
				pen.fill();
				dots.push([x, y]);
				if (side === 1 || right[0] === 2 && up[0] === 1) side === 1 && labels.push([x, y, String(k + 1), COLOR[grade(point)]]);
			}
		});
		// Each number goes to the nearest free spot around its point.
		const taken = [];
		pen.font = 'bold 17px sans-serif';
		for (const [x, y, words, color] of labels) {
			const wide = pen.measureText(words).width + 4;
			let best;
			for (let r = 14; r < 130 && !best; r += 7) for (let a = 0; a < 16 && !best; a++) {
				const [cx, cy] = [x + r * Math.cos(a * 0.3927 - 0.8), y + r * Math.sin(a * 0.3927 - 0.8)];
				const free = taken.every(([tx, ty, tw]) => Math.abs(tx - cx) > (tw + wide) / 2 || Math.abs(ty - cy) > 17) && dots.every(([dx, dy]) => Math.abs(dx - cx) > wide / 2 + 3 || Math.abs(dy - cy) > 11);
				if (free) best = [cx, cy];
			}
			const [cx, cy] = best ?? [x, y - 14];
			taken.push([cx, cy, wide]);
			if (Math.hypot(cx - x, cy - y) > 24) { pen.strokeStyle = color; pen.globalAlpha = 0.5; pen.lineWidth = 1; pen.beginPath(); pen.moveTo(x, y); pen.lineTo(cx, cy); pen.stroke(); pen.globalAlpha = 1; }
			pen.fillStyle = '#fbfaf7cc';
			pen.fillRect(cx - wide / 2, cy - 8, wide, 16);
			text(words, cx - wide / 2 + 2, cy + 6, 'bold 17px sans-serif', color);
		}
	}
	const known = points.filter(({ at }) => at.some((v) => v !== null));
	const count = (which) => points.filter((p) => p.at.some((v) => v !== null) && grade(p) === which).reduce((sum, p) => sum + (p.mirror ? 2 : 1), 0);
	let y = 1010;
	for (const [name, words] of [['close', '30 mm or better on every axis'], ['rough', '60 mm or better'], ['loose', 'worse than 60 mm on one axis']]) {
		pen.fillStyle = COLOR[name];
		pen.fillRect(2290, y - 16, 20, 20);
		text(count(name) + ' ' + name + ': ' + words, 2322, y, '22px sans-serif');
		y += 36;
	}
	text(points.length - known.length + ' unknown, not drawn', 2322, y, '22px sans-serif');
	y += 50;
	for (const words of ['The see-through car is only for finding one\\'s way.', 'It\\'s after "2012 Toyota Prius V" by Nieve5677, CC BY 4.0,', 'pulled to the real wheelbase, width, and height.']) { text(words, 2290, y, '20px sans-serif', '#5a6773'); y += 28; }
	points.forEach((point, k) => {
		const open = point.at.every((v) => v === null);
		text(String(k + 1), 30 + Math.floor(k / rows) * 790, 1965 + (k % rows) * 25, 'bold 18px sans-serif', open ? '#8a949d' : COLOR[grade(point)]);
		const say = (v, i) => (v === null ? '?' : Math.round(v) + ' ±' + point.error[i]);
		text(point.id + (open ? ': unknown' : ':  ' + point.at.map(say).join('   ')), 66 + Math.floor(k / rows) * 790, 1965 + (k % rows) * 25, '18px sans-serif', open ? '#8a949d' : '#1b2733');
	});
	text('Each line: millimeters to the car\\'s left, up from the ground, and to the front from the middle between the axles.', 30, canvas.height - 24, '20px sans-serif', '#5a6773');
	return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.86 })).arrayBuffer()).toBase64();
};
window.ready = true;
</script>`;

await withPage(page, { '/car.glb': car }, async (tab) => {
	const picture = await tab.evaluate((p, r) => window.draw(p, r), points, regions);
	const out = join(root, 'renders/frame.webp');
	writeFileSync(out, Buffer.from(picture, 'base64'));
	console.log(out);
});
