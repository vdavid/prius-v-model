/**
 * One assembly's .glb for the web: `thin(file)` gives its bytes, gzipped.
 *
 * Every shape gets up to three versions: the near one stays within 0.1 mm of ours, the far one within 1 mm, and the one for the whole car within
 * 4 mm. Each is for when its error is about a pixel or less. In the file they're primitives of the same mesh, with `extras.shape` for the number
 * that pairs them and `extras.level` for which one it is. Names, places,
 * pivots, and extras stay as they are. What only the full materials need (tangents, and coordinates of all but labels) goes.
 */
import { gzipSync } from 'node:zlib';
import {
	Logger,
	NodeIO,
	PropertyType,
	type Accessor,
	type Document,
	type Primitive
} from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { prune, reorder } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';

/** How far each version may be off, in meters. The site knows them too: `LEVELS` in src/car/batches.ts. */
export const LEVELS = [0.0001, 0.001, 0.004];
/** What mirrors stays as it is: any thinning frays the edges of its reflections, and makes them glitter. That costs 0.1 MB for the whole car. */
const MIRRORS = new Set(['paint-car', 'glass-clear', 'glass-tinted']);

await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
export const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
	'meshopt.decoder': MeshoptDecoder,
	'meshopt.encoder': MeshoptEncoder
});

const floats = (accessor: Accessor) => {
	const out = new Float32Array(accessor.getCount() * accessor.getElementSize());
	const one: number[] = [];
	for (let k = 0; k < accessor.getCount(); k++)
		out.set(accessor.getElement(k, one), k * accessor.getElementSize());
	return out;
};

/** A copy of `primitive` with fewer triangles and only the corners that they use. */
function simpler(
	document: Document,
	primitive: Primitive,
	index: Uint32Array<ArrayBuffer>
): Primitive {
	const [remap, count] = MeshoptEncoder.reorderMesh(index, true, true);
	const copy = document.createPrimitive().setMaterial(primitive.getMaterial());
	for (const semantic of primitive.listSemantics()) {
		if (semantic === 'TANGENT') continue;
		const from = primitive.getAttribute(semantic)!;
		if (semantic.startsWith('TEXCOORD') && !primitive.getMaterial()?.getBaseColorTexture())
			continue;
		const size = from.getElementSize();
		const old = from.getArray()!;
		const array = new (old.constructor as new (n: number) => typeof old)(count * size);
		for (let k = 0; k < remap.length; k++) {
			if (remap[k] === 0xffffffff) continue;
			for (let i = 0; i < size; i++) array[remap[k] * size + i] = old[k * size + i];
		}
		const to = document
			.createAccessor()
			.setType(from.getType())
			.setArray(array)
			.setNormalized(from.getNormalized())
			.setBuffer(from.getBuffer());
		copy.setAttribute(semantic, to);
	}
	// `reorderMesh` has already renumbered the index in place.
	return copy.setIndices(
		document
			.createAccessor()
			.setType('SCALAR')
			.setArray(count > 65535 ? index : new Uint16Array(index))
			.setBuffer(primitive.getIndices()!.getBuffer())
	);
}

export interface Made {
	bytes: Buffer;
	raw: number;
	/** Triangles of ours, and of both versions, counted once per place in the car. */
	triangles: { ours: number; levels: number[] };
	nodes: string[];
	materials: string[];
}

export async function thin(file: string): Promise<Made> {
	const document = (await io.read(file)).setLogger(new Logger(Logger.Verbosity.WARN));
	const root = document.getRoot();
	const triangles = { ours: 0, levels: LEVELS.map(() => 0) };
	/** The biggest scale and the number of places of each mesh, since packed files scale each node. */
	const uses = new Map<unknown, { scale: number; places: number }>();
	for (const node of root.listNodes()) {
		const mesh = node.getMesh();
		if (!mesh) continue;
		const now = uses.get(mesh) ?? { scale: 0, places: 0 };
		uses.set(mesh, {
			scale: Math.max(now.scale, ...node.getWorldScale().map(Math.abs)),
			places: now.places + 1
		});
	}
	for (const mesh of root.listMeshes()) {
		const { scale, places } = uses.get(mesh) ?? { scale: 1, places: 0 };
		mesh.listPrimitives().forEach((primitive, nth) => {
			const position = floats(primitive.getAttribute('POSITION')!).map((v) => v * scale);
			const normal = floats(primitive.getAttribute('NORMAL')!);
			const index = Uint32Array.from(primitive.getIndices()!.getArray()!);
			const at = (error: number) =>
				MeshoptSimplifier.simplifyWithAttributes(
					index,
					position,
					3,
					normal,
					3,
					[error, error, error],
					null,
					0,
					error,
					error > 0.002 ? ['ErrorAbsolute', 'Prune', 'Permissive'] : ['ErrorAbsolute']
				)[0];
			triangles.ours += (places * index.length) / 3;
			// What bends, and labels with their pictures, are drawn one by one, always in full.
			const { name, picture } = {
				name: primitive.getMaterial()?.getName() ?? '',
				picture: primitive.getMaterial()?.getBaseColorTexture()
			};
			const alone = primitive.getAttribute('JOINTS_0') || picture || MIRRORS.has(name);
			let last = Infinity;
			LEVELS.forEach((error, level) => {
				const thinned = level && alone ? new Uint32Array() : MIRRORS.has(name) ? index : at(error);
				// Thin letters and stickers have nothing left of them at 1 mm, and still show from afar.
				if (thinned.length && thinned.length < 0.8 * last) {
					last = thinned.length;
					mesh.addPrimitive(
						simpler(document, primitive, Uint32Array.from(thinned)).setExtras({ shape: nth, level })
					);
				}
				triangles.levels[level] += (places * (Number.isFinite(last) ? last : 0)) / 3;
			});
			mesh.removePrimitive(primitive);
			primitive.dispose();
		});
	}
	// Coarser normals save a third of a file, and only show as steps in what mirrors like paint.
	const mirrors = root.listMaterials().some((one) => MIRRORS.has(one.getName()));
	const { QUANTIZE, FILTER } = EXTMeshoptCompression.EncoderMethod;
	document
		.createExtension(EXTMeshoptCompression)
		.setRequired(true)
		.setEncoderOptions({ method: mirrors ? QUANTIZE : FILTER });
	await document.transform(
		prune({
			keepLeaves: true,
			keepExtras: true,
			propertyTypes: [PropertyType.ACCESSOR, PropertyType.MATERIAL, PropertyType.TEXTURE]
		}),
		reorder({ encoder: MeshoptEncoder, target: 'size' })
	);
	const raw = await io.writeBinary(document);
	return {
		bytes: gzipSync(raw, { level: 9 }),
		raw: raw.length,
		triangles,
		nodes: root
			.listNodes()
			.map((node) => node.getName())
			.filter(Boolean),
		materials: root.listMaterials().map((one) => one.getName())
	};
}
