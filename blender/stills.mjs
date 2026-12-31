/**
 * Draws an assembly's shots with three.js, the way an app would load it, into one contact sheet:
 *
 *   node blender/stills.mjs hybrid-battery              # all shots, and renders/hybrid-battery.webp with all of them (in git)
 *   node blender/stills.mjs hybrid-battery nose rear    # only these, bigger
 *
 * The single pictures go to blender/.out/<assembly>/ (not in git). The shots are in assemblies/<assembly>/shots.mjs, `SHOTS`:
 * `{ name, from, at?, roll? (radians), fov?, hide?: [nodes], only?: [nodes] (alone, without all others), except?: [nodes] (below those of `only`, and not shown either), fade?: { node: opacity }, apart?: 0..1, color?: { node: color },
 * joints?: { joint id: deg or mm } (from the parts list; what's coupled to them follows), width?, height?, background?, place?: 'studio' | 'outdoor', light?: true
 * (the phone's materials), takeOff?: [parts] (held beside their place, and what comes off before them is gone), alsoOff?: [parts],
 * cut?: [{ nodes: [nodes], away: [[x, y, z, d], …] }] (cut open: what's in front of all these planes, x·X + y·Y + z·Z > d, is gone, and cut metal is one flat color),
 * with?: [assemblies] (that hang on this one, by its joins.json), right?: [nodes] (also their right-side copies, by the assembly's own right.mjs; joints named `…@right` move only those), ground?: false (no floor to cast a shadow on), zebra?: true (all surfaces as mirrors of even stripes: a bump bends them, an edge breaks them), material?: { node: material } }`.
 * Places are the file's own, in meters. `apart` moves each part along its `extras.out`.
 */
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { withPage } from './browser.mjs';
import { follow } from './couplings.mjs';
import { motions, nodesOf, poseOf, takenOff, readId } from './motions.mjs';

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<canvas id=c></canvas><script type="module">
import * as T from 'three';
import { attach } from '/attach.mjs';
import { dress } from '/materials/dress.mjs';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { light } from '/materials/lights.mjs';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const renderer = new T.WebGLRenderer({ canvas: c, antialias: true, preserveDrawingBuffer: true });
renderer.toneMapping = T.NeutralToneMapping;
renderer.shadowMap.enabled = true;
renderer.localClippingEnabled = true;
renderer.shadowMap.type = T.VSMShadowMap;
const places = Object.fromEntries(['studio', 'outdoor'].map((name) => {
	const made = light(T, renderer, name, { size: 1024 });
	return [name, { ...made, way: made.sun.position.clone().normalize() }];
}));
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const [file, ...libraries] = await Promise.all(['/model.glb', '/materials/full.glb', '/materials/light.glb'].map((url) => loader.loadAsync(url)));
let hardware;
file.scene.traverse((node) => (hardware ??= node.userData.shape));
if (hardware) hardware = (await loader.loadAsync('/hardware.glb')).scene;
const find = (pack, name) => {
	const node = pack.getObjectByName(name);
	if (!node) throw new Error('No node named ' + name);
	return node;
};
const kept = [];
const joined = {};
const joins = await (await fetch('/joins.json')).json();
const encode = async (canvas) => new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.9 })).arrayBuffer()).toBase64();
window.shoot = async ({ name, from, at = [0, 0, 0], roll = 0, fov = 26, hide = [], only = null, except = [], fade = {}, apart = 0, color = {}, pose = {}, out = {}, moved = {}, right = null, width = 1100, height = 700, background = '#8d9093', place = 'studio', light: isLight = false, ground = true, material = {}, zebra = false, cut = [], with: others = [] }) => {
	const pack = clone(file.scene);
	// Other assemblies hang on this one where its joins.json says.
	for (const name of others) {
		joined[name] ??= await loader.loadAsync('/joined/' + name + '.glb');
		const other = clone(joined[name].scene);
		other.traverse((node) => (hardware ??= node.userData.shape));
		pack.add(other);
		pack.updateWorldMatrix(true, true);
		for (const [node, onto] of Object.entries(joins[name])) find(pack, onto).attach(find(pack, node));
	}
	if (typeof hardware === 'string') hardware = (await loader.loadAsync('/hardware.glb')).scene;
	if (right) (await import('/assembly/right.mjs')).addRight(pack, right);
	// A node, and its copy on the right side, unless that one is told apart.
	const both = (one, apart = {}) => [find(pack, one), one + '@right' in apart ? null : (pack.getObjectByName(one + '@right') ?? (right?.includes(one) ? pack.getObjectByName(one.replace('left', 'right')) : null))].filter(Boolean);
	const unknown = [pack, hardware].flatMap((one) => (one ? dress(one, libraries[isLight ? 1 : 0].scene) : []));
	if (unknown.length) throw new Error('Not in materials/materials.json: ' + unknown);
	const library = libraries[isLight ? 1 : 0].scene.getObjectByName('materials');
	for (const [one, name] of Object.entries(material)) library.traverse((node) => node.material?.name === name && find(pack, one).traverse((mesh) => mesh.isMesh && (mesh.material = node.material)));
	const { environment, sun, sky, ground: tone } = places[place];
	const scene = new T.Scene();
	scene.background = new T.Color(background);
	scene.environment = environment;
	scene.add(pack, sun, sun.target);
	if (place === 'outdoor') scene.add(sky);
	for (const one of hide) for (const node of both(one)) node.visible = false;
	pack.traverse((node) => node.userData.out && node.position.addScaledVector(new T.Vector3(...node.userData.out), apart));
	for (const [one, { maybe, turn = 0, about = [1, 0, 0], slide = [0, 0, 0], scale = [1, 1, 1] }] of Object.entries(pose)) {
		// What only follows may be in another assembly's file.
		if (maybe && !pack.getObjectByName(one)) continue;
		for (const node of both(one, pose)) {
			node.scale.multiply(new T.Vector3(...scale));
			node.quaternion.setFromAxisAngle(new T.Vector3(...about), (turn * Math.PI) / 180);
			node.position.add(new T.Vector3(...slide));
		}
	}
	pack.updateWorldMatrix(true, true);
	// explode.mjs: each by so much more than what it hangs on, in the car's axes.
	for (const [one, way] of Object.entries(moved)) {
		const node = find(pack, one);
		node.position.add(new T.Vector3(...way).applyQuaternion(node.parent.getWorldQuaternion(new T.Quaternion()).invert()));
	}
	for (const [one, way] of Object.entries(out)) {
		for (const node of both(one)) {
			// What its parent already took along stays put.
			let above = node.parent;
			while (above && !out[above.name.replace('@right', '')]) above = above.parent;
			if (!above) node.position.add(new T.Vector3(...way).applyQuaternion(node.parent.getWorldQuaternion(new T.Quaternion()).invert()));
		}
	}
	if (only) {
		const [kept, not] = [new Set(only), new Set(except)];
		pack.traverse((node) => {
			let up = node;
			while (up && !kept.has(up.name) && !not.has(up.name)) up = up.parent;
			if (up && kept.has(up.name)) return;
			// By its layers, since what's invisible takes the nodes below it along. A node that asks for a shape of the library has nothing below.
			if (node.isMesh) node.layers.disableAll();
			else if (node.userData.shape) node.visible = false;
		});
	}
	// After that, since the library's shapes are drawn beside the nodes that ask for them.
	if (hardware) attach(T, pack, hardware);
	const each = (one, change) => find(pack, one).traverse((node) => node.isMesh && change((node.material = node.material.clone())));
	for (const [one, opacity] of Object.entries(fade)) each(one, (m) => Object.assign(m, { transparent: true, opacity, depthWrite: false }));
	for (const [one, value] of Object.entries(color)) each(one, (m) => (m.color.set(value), (m.metalness = 0.2)));
	for (const { nodes, away } of cut) {
		const clippingPlanes = away.map(([x, y, z, d]) => new T.Plane(new T.Vector3(-x, -y, -z), d));
		const inside = new T.MeshBasicMaterial({ color: '#b5573c', side: T.BackSide, clippingPlanes, clipIntersection: true });
		for (const one of nodes) {
			const meshes = [];
			find(pack, one).traverse((node) => node.isMesh && meshes.push(node));
			for (const mesh of meshes) {
				mesh.material = Object.assign(mesh.material.clone(), { side: T.FrontSide, clippingPlanes, clipIntersection: true, clipShadows: true });
				// What one sees of a closed shape's inner side is where it's cut.
				mesh.add(new T.Mesh(mesh.geometry, inside));
			}
		}
	}
	// The sun's shadow, sharp enough for a bolt: its picture covers just what's there.
	pack.updateWorldMatrix(true, true);
	const box = new T.Box3().setFromObject(pack, true);
	const { center, radius } = box.getBoundingSphere(new T.Sphere());
	pack.traverse((node) => {
		if (!node.isMesh) return;
		const see = node.material.transparent || node.material.transmission;
		Object.assign(node, { castShadow: !see, receiveShadow: !see });
	});
	sun.target.position.copy(center);
	// Someone who looks at the car from below has their lamps down there too: turn the light over, or all that faces the ground is black.
	const below = place === 'studio' && from[1] < at[1] && at[1] - from[1] > 0.35 * Math.hypot(...from.map((one, k) => one - at[k]));
	if (below) scene.environmentRotation.set(0, 0, Math.PI);
	sun.position.copy(places[place].way).multiply(below ? new T.Vector3(-1, -1, 1) : new T.Vector3(1, 1, 1)).multiplyScalar(radius * 3).add(center);
	sun.castShadow = true;
	Object.assign(sun.shadow.camera, { left: -radius, right: radius, top: radius, bottom: -radius, near: radius, far: radius * 6 });
	sun.shadow.camera.updateProjectionMatrix();
	sun.shadow.mapSize.set(2048, 2048);
	Object.assign(sun.shadow, { radius: 6, blurSamples: 25, bias: -0.0002, normalBias: radius * 0.001 });
	const seen = from[1] > box.min.y;
	if (ground && seen && !zebra) {
		const floor = new T.Mesh(new T.CircleGeometry(place === 'outdoor' ? 40 : radius * 12, 64), place === 'outdoor' ? new T.MeshStandardMaterial({ color: tone, roughness: 0.95 }) : new T.ShadowMaterial({ opacity: 0.3 }));
		floor.rotation.x = -Math.PI / 2;
		floor.position.y = box.min.y - 0.0005;
		floor.receiveShadow = true;
		scene.add(floor);
	}
	if (zebra) scene.overrideMaterial = new T.ShaderMaterial({
		side: T.DoubleSide,
		vertexShader: 'varying vec3 n; varying vec3 p; void main() { n = mat3(modelMatrix) * normal; vec4 w = modelMatrix * vec4(position, 1.0); p = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
		// Stripes run along the car on a far cylinder around it, 7.5 degrees each.
		fragmentShader: 'varying vec3 n; varying vec3 p; void main() { vec3 r = reflect(normalize(p - cameraPosition), normalize(gl_FrontFacing ? n : -n)); float a = atan(r.x, r.y) * 24.0 / 3.14159265; float w = fwidth(a); float s = abs(fract(a * 0.5) - 0.5) * 2.0; gl_FragColor = vec4(vec3(mix(0.03, 0.95, smoothstep(0.5 - w, 0.5 + w, s))), 1.0); }'
	});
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
	pen.fillStyle = '#8d9093';
	pen.fillRect(0, 0, all.width, all.height);
	kept.forEach(([name, one], k) => {
		const row = Math.floor(k / columns);
		const [x, y, by] = [(k % columns) * wide, talls.slice(0, row).reduce((sum, tall) => sum + tall, 0), scale(kept[k])];
		pen.drawImage(one, x, y, one.width * by, one.height * by);
		pen.font = '600 ' + (wide > 400 ? 18 : 13) + 'px system-ui';
		pen.fillStyle = '#1b1e21';
		pen.fillText(name, x + 14, y + 26);
	});
	return encode(all);
};
window.ready = true;
</script>`;

const root = join(import.meta.dirname, '..');
const save = (path, data) => writeFileSync(path, Buffer.from(data, 'base64'));

/** The pose of the joints in a shot, and of all that follow them. */
function posed(joints) {
	const all = motions();
	const values = Object.entries(follow(joints)).filter(([id]) => nodesOf(all.get(readId(id).name) ?? {}).length);
	const given = poseOf(joints, all);
	return Object.fromEntries(Object.entries(poseOf(Object.fromEntries(values), all)).map(([node, pose]) => [node, { ...pose, maybe: !given[node] }]));
}

/** The files of the assemblies that hang on this one: `{ other: { its node: ours } }` in joins.json. */
function joinsOf(folder) {
	const file = join(folder, 'joins.json');
	if (!existsSync(file)) return { '/joins.json': join(import.meta.dirname, 'no-joins.json') };
	return { '/joins.json': file, ...Object.fromEntries(Object.keys(JSON.parse(readFileSync(file, 'utf8'))).map((name) => [`/joined/${name}.glb`, assembly(name).file])) };
}

/** Draws `shots` of the .glb `file` into `outdir`, and all of them into the picture `sheet`. */
/** `joined`: `{ name: file }` of what stands around it, in place of its joins.json. `joins`: what of them turns with which node, as in there. */
export async function stills(file, shots, outdir, { sheet, joined, joins = {}, columns = shots.length > 4 ? 3 : 2, wide = columns === 3 ? 640 : 960 } = {}) {
	mkdirSync(outdir, { recursive: true });
	const around = join(outdir, 'joins.json');
	if (joined) writeFileSync(around, JSON.stringify(Object.fromEntries(Object.keys(joined).map((name) => [name, joins[name] ?? {}]))));
	const beside = joined ? { '/joins.json': around, ...Object.fromEntries(Object.entries(joined).map(([name, one]) => [`/joined/${name}.glb`, one])) } : joinsOf(dirname(file));
	await withPage(page, { ...beside, '/model.glb': file, '/assembly/right.mjs': join(dirname(file), 'right.mjs'), '/blender/right.mjs': join(import.meta.dirname, 'right.mjs'), '/attach.mjs': join(root, 'factory/attach.mjs'), '/hardware.glb': join(root, 'assemblies/hardware/hardware.glb') }, async (tab) => {
		for (const { joints = {}, takeOff = [], alsoOff = [], hide = [], ...shot } of shots) {
			const { gone, out } = takenOff(takeOff, alsoOff);
			save(join(outdir, `${shot.name.replace(': ', '-')}.webp`), await tab.evaluate((s) => window.shoot(s), { ...shot, hide: [...hide, ...gone], out, pose: posed(joints) }));
		}
		if (sheet) save(sheet, await tab.evaluate((n, w) => window.sheet(n, w), columns, wide));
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
