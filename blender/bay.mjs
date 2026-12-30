/**
 * Everything under the hood in one picture, from all its assemblies at once:
 *
 *   node blender/bay.mjs                 # renders/engine-bay.webp, and renders/engine-bay-maintenance.webp with each maintenance part lit up
 *   node blender/bay.mjs --photos        # over the two photos of real bays, from their own cameras, in private/compare/engine-bay/
 *   node blender/bay.mjs --cross         # which parts of different assemblies run through each other, by cross.py
 *
 * The files are merged into blender/.out/engine-bay/engine-bay.glb first. Each keeps its nodes' names, so shots work as in any assembly.
 */
import { spawnSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { mergeDocuments, unpartition } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { withPage } from './browser.mjs';
import { fit } from './photos.mjs';
import { car } from './rays.mjs';
import { assembly, stills } from './stills.mjs';

const root = join(import.meta.dirname, '..');
const OURS = ['inverter', 'cooling', 'intake', 'oil', 'bay-electrics-and-fluids'];
const ALL = [...OURS, 'spark-plug-area', 'engine-core', 'transaxle'];
const out = join(import.meta.dirname, '.out/engine-bay');
mkdirSync(out, { recursive: true });

/** One file with everything in `names`. */
export async function merged(names, file) {
	await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
	const whole = await io.read(assembly(names[0]).file);
	const seen = new Set(whole.getRoot().listNodes().map((node) => node.getName()));
	for (const name of names.slice(1)) {
		const next = await io.read(assembly(name).file);
		const both = next.getRoot().listNodes().map((node) => node.getName()).filter((node) => node && seen.has(node));
		if (both.length) console.log(`${name} has names that are taken: ${both.slice(0, 6).join(', ')}`);
		next.getRoot().listNodes().forEach((node) => seen.add(node.getName()));
		mergeDocuments(whole, next);
	}
	const [first, ...others] = whole.getRoot().listScenes();
	for (const scene of others) {
		for (const node of scene.listChildren()) first.addChild(node);
		scene.dispose();
	}
	whole.getRoot().setDefaultScene(first);
	await whole.transform(unpartition());
	await io.write(file, whole);
	return { file, root: whole.getRoot() };
}

const M = [0, 0.75, 1.62];
const COWL = ['cowl-louver', 'cowl-side-cover-left', 'cowl-side-cover-right', 'cowl-clip-left', 'cowl-clip-right', 'cowl-tray', 'cowl-reinforcement', 'mount-wiper-link', 'wiper-arm-left', 'wiper-arm-right', ...[1, 2, 3, 4, 5, 6, 7, 8].map((k) => `cowl-tray-bolt-${k}`), ...[1, 2, 3].map((k) => `cowl-reinforcement-bolt-${k}`)];
const VIEWS = [
	{ name: 'hood off', from: [0, 2.25, 3.55], at: [0, 0.8, 1.6], fov: 32, place: 'outdoor' },
	{ name: 'without the cowl', from: [0.9, 2.2, 3.3], at: M, fov: 27, hide: COWL },
	{ name: 'from above', from: [0, 3.6, 1.62], at: [0, 0.75, 1.6], fov: 27, hide: COWL },
	{ name: 'from below', from: [0.3, -1.4, 2.0], at: [0, 0.4, 1.6], fov: 34, hide: COWL },
	{ name: 'from the rear right', from: [-1.7, 1.7, 0.2], at: [0, 0.65, 1.6], fov: 28, hide: COWL },
	{ name: 'from the front, low', from: [1.4, 0.7, 3.8], at: [0, 0.6, 1.6], fov: 24, hide: COWL }
].map((view) => ({ ground: false, ...view }));

/** What an owner looks at, tops up, or changes: the nodes to light up, and where from. */
const TOP = { from: [0.2, 2.1, 3.1], at: [0, 0.78, 1.62], fov: 30 };
const BELOW = { from: [0.35, -1.2, 1.5], at: [-0.05, 0.35, 1.55], fov: 36 };
const MAINTENANCE = [
	['engine coolant tank', ['coolant-tank', 'coolant-in-tank', 'look-coolant-tank-cap'], TOP],
	['hybrid coolant tank', ['inverter-coolant-tank', 'inverter-coolant', 'look-inverter-coolant-cap'], TOP],
	['brake fluid tank', ['brake-fluid-tank', 'brake-fluid', 'look-brake-fluid-cap'], TOP],
	['washer cap', ['look-washer-cap', 'washer-filler', 'washer-tank'], TOP],
	['oil filler cap', ['look-oil-filler-cap'], TOP],
	['dipstick', ['look-oil-dipstick'], TOP],
	['air filter box', ['look-air-box-lid', 'air-box-case'], TOP],
	['fuse box', ['fuse-box-lid', 'fuse-box'], TOP],
	['oil filter', ['look-oil-filter'], BELOW],
	['oil drain plug', ['look-oil-drain-plug'], BELOW],
	['hybrid coolant drain plug (a guess)', ['look-inverter-coolant-drain-plug'], BELOW],
	['radiator drain cock', ['look-radiator-drain-cock'], { from: [1.3, 0.3, 0.9], at: [0.2, 0.4, 1.85], fov: 30 }]
];

const side = `<!doctype html><script>
window.lay = async (n) => {
	const [photo, model] = await Promise.all(['/photo-' + n, '/model-' + n].map(async (url) => createImageBitmap(await (await fetch(url)).blob())));
	const [w, h] = [1000, Math.round((1000 * photo.height) / photo.width)];
	const canvas = new OffscreenCanvas(w * 3, h);
	const pen = canvas.getContext('2d');
	pen.drawImage(photo, 0, 0, w, h);
	pen.drawImage(model, w, 0, w, h);
	pen.drawImage(photo, w * 2, 0, w, h);
	pen.globalAlpha = 0.5;
	pen.drawImage(model, w * 2, 0, w, h);
	return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.88 })).arrayBuffer()).toBase64();
};
window.ready = true;
</script>`;

if (import.meta.filename === process.argv[1]) {
	if (process.argv.includes('--cross')) {
		const { stdout } = spawnSync(process.env.BLENDER ?? '/opt/homebrew/bin/blender', ['-b', '--factory-startup', '-P', join(import.meta.dirname, 'cross.py'), '--', ...ALL], { encoding: 'utf8', maxBuffer: 1e8 });
		console.log(stdout.split('\n').filter((line) => / mm  |Error/.test(line)).join('\n'));
		process.exit();
	}
	const { file, root: whole } = await merged(ALL, join(out, 'engine-bay.glb'));
	const nodes = whole.listNodes();
	if (process.argv.includes('--photos')) {
		// The spark plug area's fit placed both cameras by the inverter's bolts.
		const told = await import('../assemblies/spark-plug-area/photos.mjs');
		const NAMES = ['bay-own.jpg', 'bay-us.jpg'];
		const cameras = fit(told).cameras.filter(({ photo }) => NAMES.includes(photo));
		const shots = cameras.map(({ photo, camera: [x, y, z, yaw, pitch, roll, lens] }, k) => {
			const [width, height] = told.PHOTOS[photo].size;
			const scale = 1600 / width;
			const eye = [x, y, z];
			const ahead = [Math.cos(yaw) * Math.cos(pitch), Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch)];
			return { name: `model-${k}`, from: car(eye), at: car(eye.map((v, i) => v + ahead[i])), roll: -roll, fov: (2 * Math.atan(height / 2 / (lens * 1000)) * 180) / Math.PI, width: 1600, height: Math.round(height * scale), ground: false, place: 'outdoor' };
		});
		const folder = join(root, 'private/compare/engine-bay');
		await stills(file, shots, folder);
		const files = Object.fromEntries(cameras.flatMap(({ photo }, k) => [[`/photo-${k}`, join(root, 'private/photos/spark-plug-area', photo)], [`/model-${k}`, join(folder, `model-${k}.webp`)]]));
		await withPage(side, files, async (tab) => {
			for (const [k, { photo }] of cameras.entries()) {
				const path = join(folder, photo.replace('.jpg', '.webp'));
				writeFileSync(path, Buffer.from(await tab.evaluate((n) => window.lay(n), k), 'base64'));
				console.log(`photo, model, both: ${path}`);
			}
		});
	} else {
		await stills(file, VIEWS, out, { sheet: join(root, 'renders/engine-bay.webp') });
		// Packing may hang a mesh on a nameless child, so its name is the next one above.
		const named = (node) => (node.getName() ? node : named(node.getParentNode()));
		const every = [...new Set(nodes.filter((node) => node.getMesh()).map((node) => named(node).getName()))];
		const lit = MAINTENANCE.map(([name, shown, view]) => {
			const missing = shown.filter((one) => !every.includes(one));
			if (missing.length) throw new Error(`no ${missing} for ${name}`);
			// All the rest lets light through. What's lit comes last, since it may be a child of something faded.
			const rest = every.filter((one) => !shown.includes(one) && !COWL.includes(one));
			return { name, ...view, ground: false, hide: COWL, fade: Object.fromEntries([...rest.map((one) => [one, 0.2]), ...shown.map((one) => [one, 1])]), color: Object.fromEntries(shown.map((one) => [one, '#ff5a1f'])) };
		});
		await stills(file, lit, out, { sheet: join(root, 'renders/engine-bay-maintenance.webp') });
		console.log('renders/engine-bay.webp and renders/engine-bay-maintenance.webp');
	}
}
