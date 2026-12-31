/**
 * Builds what car-logger's app shows of this model: the shapes into `../packs/`, and the site's own loader into `../site/`. It runs from the copy in
 * car-logger's gitignored `ui/car/app/`, started by `ui/scripts/car.mjs` there.
 *
 *   node car/app/build.mjs [--from <checkout of prius-v-model>] [--ref origin/main]
 *
 * This repo is only read, at one commit, in a copy of its own. Its shapes are for looking at one part up close. A phone never shows
 * more than about half a millimeter per pixel, and half of the parts are never seen there at all, so both go (`slim`).
 */
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
	cpSync,
	existsSync,
	mkdirSync,
	mkdtempSync,
	readFileSync,
	rmSync,
	symlinkSync,
	writeFileSync
} from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { gunzipSync, gzipSync } from 'node:zlib';
import { drops, files, splits, thinned, tops } from './parts.mjs';

const car = resolve(import.meta.dirname, '..');
const ui = resolve(car, '..');
const option = (name, usual) => {
	const at = process.argv.indexOf(`--${name}`);
	return at < 0 ? usual : process.argv[at + 1];
};
// A worktree is deeper than the main clone, so its sibling is found from where git keeps the repo.
const run = (command, args, cwd) =>
	execFileSync(command, args, { cwd, encoding: 'utf8', maxBuffer: 1e9 }).trim();
const common = run('git', ['rev-parse', '--path-format=absolute', '--git-common-dir'], ui);
const from = resolve(option('from', join(dirname(common), '../prius-v-model')));
const commit = run('git', ['rev-parse', option('ref', 'origin/main')], from);

/** The loader, by its place there. The folders stay as they are, so its imports work unchanged. */
const loader = [
	...['apart', 'batches', 'car', 'layers', 'materials', 'motion', 'no-files', 'pace'],
	...['pack', 'pieces', 'rpm', 'season']
].map((name) => `web/src/car/${name}.ts`);
const rules = ['couplings', 'motions', 'right'].map((name) => `blender/${name}.mjs`);

/**
 * The only thing that's different here. The site makes room for 130,000 corners in each of about a hundred materials before it knows how many come,
 * which takes 350 MB. A desktop has them, and a phone doesn't. Everything grows as it's needed anyway.
 */
const smaller = {
	'web/src/car/batches.ts': [
		'vertices: 1 << 17, indices: 1 << 18, instances: 128',
		'vertices: 1 << 10, indices: 1 << 11, instances: 16'
	]
};

const types = `import type { LayerId } from './car/layers.ts';

export interface PartFacts {
	id: string;
	layer: LayerId;
	nodes: string[];
}
export interface Manifest {
	joins: [string, string][];
	battery: [number, number, number];
}
`;

const temporary = mkdtempSync(join(tmpdir(), 'car-'));
try {
	const tar = execFileSync('git', ['archive', commit], { cwd: from, maxBuffer: 4e9 });
	execFileSync('tar', ['x', '-C', temporary], { input: tar });
	const web = join(temporary, 'web');
	const modules = join(from, 'web/node_modules');
	if (!existsSync(modules)) throw new Error(`Run \`pnpm install\` in ${join(from, 'web')} first`);
	symlinkSync(modules, join(web, 'node_modules'));
	// It saves minutes, and throws away what it doesn't need, so it gets a copy.
	const cache = join(from, 'web/.cache');
	if (existsSync(cache)) cpSync(cache, join(web, '.cache'), { recursive: true });
	console.log(run('node', ['--no-warnings', 'prepare/index.ts'], web));

	rmSync(join(car, 'site'), { recursive: true, force: true });
	const sums = {};
	for (const file of [...loader, ...rules]) {
		let code = readFileSync(join(temporary, file), 'utf8');
		const [theirs, ours] = smaller[file] ?? [];
		if (theirs && !code.includes(theirs))
			throw new Error(`${file} has no “${theirs}” any more. Look at what it does now`);
		if (theirs) code = code.replace(theirs, ours);
		sums[file] = createHash('sha256').update(code).digest('hex');
		const to = join(car, 'site', file);
		mkdirSync(dirname(to), { recursive: true });
		writeFileSync(to, code);
	}
	// The site's own list of types leads on into the whole site. These two are all that the loader reads.
	writeFileSync(join(car, 'site/web/src/facts.ts'), types);
	writeFileSync(join(car, 'site/copied.json'), `${JSON.stringify({ commit, sums }, null, '\t')}\n`);

	await shapes(web);
} finally {
	rmSync(temporary, { recursive: true, force: true });
}

async function shapes(web) {
	const load = createRequire(join(web, 'package.json'));
	const { NodeIO, Logger, PropertyType } = await import(load.resolve('@gltf-transform/core'));
	const { ALL_EXTENSIONS, EXTMeshoptCompression } = await import(
		load.resolve('@gltf-transform/extensions')
	);
	const { prune, reorder } = await import(load.resolve('@gltf-transform/functions'));
	const { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } = await import(
		load.resolve('meshoptimizer')
	);
	await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
	const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
		'meshopt.decoder': MeshoptDecoder,
		'meshopt.encoder': MeshoptEncoder
	});

	const manifest = JSON.parse(readFileSync(join(web, 'src/generated/manifest.json'), 'utf8'));
	const packed = (url) => readFileSync(join(web, 'public', url));
	const out = join(car, 'packs');
	rmSync(out, { recursive: true, force: true });
	mkdirSync(out, { recursive: true });
	const put = (name, data) => {
		const bytes = gzipSync(data, { level: 9 });
		writeFileSync(join(out, `${name}.pack`), bytes);
		return bytes.length;
	};

	const floats = (accessor) => {
		const all = new Float32Array(accessor.getCount() * accessor.getElementSize());
		const one = [];
		for (let k = 0; k < accessor.getCount(); k++)
			all.set(accessor.getElement(k, one), k * accessor.getElementSize());
		return all;
	};
	/** The same shape with fewer triangles, and only the corners that they use. */
	function simpler(document, primitive, scale, error, extras) {
		const position = floats(primitive.getAttribute('POSITION')).map((v) => v * scale);
		const normal = floats(primitive.getAttribute('NORMAL'));
		const index = Uint32Array.from(primitive.getIndices().getArray());
		const given = [index, position, 3, normal, 3, [error, error, error], null, 0, error];
		const less = MeshoptSimplifier.simplifyWithAttributes(...given, [
			'ErrorAbsolute',
			...(error > 0.002 ? ['Prune', 'Permissive'] : [])
		])[0];
		return less.length ? part(document, primitive, less, extras) : undefined;
	}
	/** These triangles of a shape as one of their own, with only the corners that they use. */
	function part(document, primitive, index, extras = primitive.getExtras()) {
		const used = Uint32Array.from(index);
		const [remap, count] = MeshoptEncoder.reorderMesh(used, true, true);
		const copy = document.createPrimitive().setMaterial(primitive.getMaterial()).setExtras(extras);
		for (const semantic of ['POSITION', 'NORMAL']) {
			const old = primitive.getAttribute(semantic);
			const [size, array] = [old.getElementSize(), old.getArray()];
			const next = new array.constructor(count * size);
			for (let k = 0; k < remap.length; k++)
				if (remap[k] !== 0xffffffff)
					for (let i = 0; i < size; i++) next[remap[k] * size + i] = array[k * size + i];
			const to = document.createAccessor().setType(old.getType()).setArray(next);
			copy.setAttribute(semantic, to.setNormalized(old.getNormalized()).setBuffer(old.getBuffer()));
		}
		const indices = document.createAccessor().setType('SCALAR');
		indices.setArray(count > 65535 ? used : new Uint16Array(used));
		return copy.setIndices(indices.setBuffer(primitive.getIndices().getBuffer()));
	}

	/** Moves what's higher than `line` into a node of its own, `…-top`, so that it can come off. */
	function above(document, { line, which }) {
		const nodes = document.getRoot().listNodes();
		for (const node of nodes) {
			const name = node.getName() || node.getParentNode()?.getName() || '';
			if (!node.getMesh() || !which.test(name)) continue;
			const mesh = document.createMesh();
			const top = document.createNode(`${name}-top`).setMatrix(node.getWorldMatrix()).setMesh(mesh);
			const [, a, , , , b, , , , c, , , , d] = node.getWorldMatrix();
			for (const primitive of node.getMesh().listPrimitives()) {
				const position = floats(primitive.getAttribute('POSITION'));
				const high = (k) =>
					a * position[3 * k] + b * position[3 * k + 1] + c * position[3 * k + 2] + d > line;
				const index = primitive.getIndices().getArray();
				const [low, up] = [[], []];
				for (let k = 0; k < index.length; k += 3) {
					const three = [index[k], index[k + 1], index[k + 2]];
					(three.every(high) ? up : low).push(...three);
				}
				if (up.length) mesh.addPrimitive(part(document, primitive, up));
				if (low.length) node.getMesh().addPrimitive(part(document, primitive, low));
				node.getMesh().removePrimitive(primitive);
				primitive.dispose();
			}
			document.getRoot().listScenes()[0].addChild(top);
			// A door's frame goes with its door.
			const parent = node.getParentNode()?.getName();
			if (parent) joins.push([`${name}-top`, parent]);
		}
	}

	const joins = [...manifest.joins];
	const sizes = [];
	/** The file that a node is in, for the parts list only: a guide asks for a part by its name. */
	const where = {};
	/** One of the site's files, or a part of it. `keep` says which nodes' shapes stay. */
	async function slim(name, bytes, keep, only) {
		const document = (await io.readBinary(bytes)).setLogger(new Logger(Logger.Verbosity.WARN));
		const root = document.getRoot();
		if (only) {
			// What it hung on is in the other piece, and gets it back by its name, like a door its window.
			const [scene] = root.listScenes();
			const tops = root
				.listNodes()
				.filter((node) => only.test(node.getName()) && !within(node.getParentNode(), only));
			const places = tops.map((node) => [node, node.getParentNode(), node.getWorldMatrix()]);
			for (const child of scene.listChildren()) scene.removeChild(child);
			for (const [node, parent, matrix] of places) {
				joins.push([node.getName(), parent.getName()]);
				scene.addChild(node.setMatrix(matrix));
			}
			for (const node of root.listNodes()) if (!within(node, only)) node.dispose();
		} else {
			// What goes into a piece of its own would be a second node of the same name here.
			const apart = Object.values(splits[name] ?? {});
			for (const node of root.listNodes())
				if (apart.some((which) => within(node, which))) node.dispose();
		}
		const scales = new Map();
		for (const node of root.listNodes()) {
			const mesh = node.getMesh();
			if (!mesh) continue;
			// A shape without a name belongs to the node that it hangs on.
			const holder = node.getName() || node.getParentNode()?.getName() || '';
			if (!keep(holder, node)) node.setMesh(null);
			else scales.set(mesh, Math.max(scales.get(mesh) ?? 0, ...node.getWorldScale().map(Math.abs)));
		}
		for (const node of root.listNodes()) if (node.getName()) where[node.getName()] ??= name;
		let triangles = 0;
		for (const mesh of root.listMeshes()) {
			const scale = scales.get(mesh);
			if (!scale) {
				for (const primitive of mesh.listPrimitives()) primitive.dispose();
				mesh.dispose();
				continue;
			}
			const versions = new Map();
			for (const primitive of mesh.listPrimitives()) {
				const { shape, level } = primitive.getExtras();
				if (!versions.has(shape)) versions.set(shape, []);
				versions.get(shape)[level] = primitive;
			}
			for (const [shape, [finest, near, far]] of versions) {
				const drop = (primitive) => {
					mesh.removePrimitive(primitive);
					primitive.dispose();
				};
				const material = finest.getMaterial()?.getName() ?? '';
				const thin = thinned(name, material);
				if (thin) {
					// The site keeps all paint as it is, since it mirrors. In a door's frame nobody sees that.
					const made = thin.flatMap(([level, error]) => {
						const less = simpler(document, finest, scale, error, { shape, level });
						return less ? [less] : [];
					});
					for (const one of made) mesh.addPrimitive(one);
					const replaces = made.some((one) => one.getExtras().level === 0);
					for (const one of replaces ? [finest, near, far] : []) if (one) drop(one);
					continue;
				}
				if (!near) continue;
				drop(finest);
				near.setExtras({ shape, level: 0 });
				if (far) far.setExtras({ shape, level: 2 });
			}
			for (const primitive of mesh.listPrimitives())
				triangles += primitive.getIndices().getCount() / 3;
		}
		if (tops[name]) above(document, tops[name]);
		const mirrors = root.listMaterials().some((one) => /^(paint-car|glass-)/.test(one.getName()));
		const { QUANTIZE, FILTER } = EXTMeshoptCompression.EncoderMethod;
		document
			.createExtension(EXTMeshoptCompression)
			.setRequired(true)
			.setEncoderOptions({ method: mirrors ? QUANTIZE : FILTER });
		await document.transform(
			prune({
				keepLeaves: true,
				keepExtras: true,
				propertyTypes: [
					PropertyType.NODE,
					PropertyType.MESH,
					PropertyType.PRIMITIVE,
					PropertyType.ACCESSOR,
					PropertyType.MATERIAL,
					PropertyType.TEXTURE,
					PropertyType.SKIN
				]
			}),
			reorder({ encoder: MeshoptEncoder, target: 'size' })
		);
		const raw = await io.writeBinary(document);
		sizes.push([name, put(name, raw), raw.length, Math.round(triangles)]);
	}

	for (const name of files) {
		const file = manifest.files.find((one) => one.name === name);
		if (!file) throw new Error(`The site has no file ${name} any more: scripts/car-parts.mjs`);
		const bytes = gunzipSync(packed(file.url));
		const dropped = drops[name];
		const seen = (holder) => !dropped?.test(holder.replace(/^look-/, ''));
		const apart = splits[name] ?? {};
		await slim(name, bytes, seen);
		// The same nodes once more, with the other shapes, under names of their own.
		for (const [part, which] of Object.entries(apart))
			await slim(part, bytes, (holder, node) => seen(holder) && within(node, which), which);
	}
	const parts = JSON.parse(gunzipSync(packed(manifest.facts.en))).map(({ id, layer, nodes }) => ({
		id,
		layer,
		nodes
	}));
	const facts = {
		commit,
		where,
		files: sizes.map(([name, bytes, raw]) => ({ name, bytes, raw })),
		joins,
		battery: manifest.battery,
		parts,
		motion: JSON.parse(gunzipSync(packed(manifest.motion)))
	};
	put('facts', JSON.stringify(facts));

	for (const [name, bytes, raw, triangles] of sizes)
		console.log(
			`${name.padEnd(28)} ${(bytes / 1e6).toFixed(2)} MB ${(raw / 1e6).toFixed(2)} ${(triangles / 1e3).toFixed(0)}k`
		);
	const sum = (k) => sizes.reduce((all, one) => all + one[k], 0) / 1e6;
	console.log(
		`${sizes.length} files, ${sum(1).toFixed(1)} MB, ${sum(3).toFixed(2)} million triangles in all versions, from ${commit.slice(0, 7)}`
	);
}

function within(node, which) {
	for (let at = node; at; at = at.getParentNode?.()) if (which.test(at.getName())) return true;
	return false;
}
