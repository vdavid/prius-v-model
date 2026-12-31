/**
 * One small file per journey of the lessons (`src/course/journey/groups.ts`): the parts of each group baked into the car's own place, thinned, and
 * joined by material, so that a phone draws the whole car in some 80 draws and a group can fade as one.
 */
import { gzipSync } from 'node:zlib';
import { Document, Logger, type Node } from '@gltf-transform/core';
import { EXTMeshoptCompression } from '@gltf-transform/extensions';
import { quantize, reorder } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import { Matrix3, Matrix4, Vector3 } from 'three';
import type { Group } from '../src/course/journey/groups.ts';
import { io } from './shapes.ts';

const PAINT = 0.0012;

/** Shapes and materials of one group, in the car's meters. */
interface Lump {
	position: number[];
	normal: number[];
	index: number[];
	/** Only of labels. */
	uv: number[];
}
export interface BakedGroup {
	id: string;
	order: number;
	like?: string;
	/** What it turns around, in the car's meters. */
	pivot?: number[];
	/** Around it: from, to. */
	box: [number[], number[]];
}
export interface Baked {
	bytes: Buffer;
	groups: BakedGroup[];
	triangles: number;
}
const bare = (name: string) => name.replace(/^look-/, '');

export async function bake(groups: Group[], fileOf: (name: string) => string): Promise<Baked> {
	const out = new Document().setLogger(new Logger(Logger.Verbosity.WARN));
	const buffer = out.createBuffer();
	const scene = out.createScene();
	const hardware = new Map<string, Node>();
	const library = await io.read(fileOf('hardware'));
	for (const node of library.getRoot().listNodes()) hardware.set(node.getName(), node);

	const lumps = new Map<string, Map<string, Lump>>(groups.map(({ id }) => [id, new Map()]));
	const colors = new Map<
		string,
		{
			color: number[];
			metal: number;
			rough: number;
			picture?: { data: Uint8Array<ArrayBuffer>; type: string } | null;
		}
	>();
	const pivots = new Map<string, number[]>();

	const add = (node: Node, world: Matrix4, { id, error = 0.0007, both, labels }: Group) => {
		for (const primitive of node.getMesh()?.listPrimitives() ?? []) {
			const material = primitive.getMaterial();
			const picture = material?.getBaseColorTexture();
			if (primitive.getAttribute('JOINTS_0') || (picture && !labels)) continue;
			const name = material?.getName() ?? '';
			if (material && !colors.has(name))
				colors.set(name, {
					color: material.getBaseColorFactor(),
					metal: material.getMetallicFactor(),
					rough: material.getRoughnessFactor(),
					picture: picture && { data: picture.getImage()!, type: picture.getMimeType() }
				});
			const from = primitive.getAttribute('POSITION')!;
			const facing = primitive.getAttribute('NORMAL')!;
			const count = from.getCount();
			const [position, normal] = [new Float32Array(count * 3), new Float32Array(count * 3)];
			const turn = new Matrix3().getNormalMatrix(world);
			const spot = new Vector3();
			const one: number[] = [];
			for (let k = 0; k < count; k++) {
				spot
					.fromArray(from.getElement(k, one))
					.applyMatrix4(world)
					.toArray(position, k * 3);
				spot
					.fromArray(facing.getElement(k, one))
					.applyMatrix3(turn)
					.normalize()
					.toArray(normal, k * 3);
			}
			const across = picture ? primitive.getAttribute('TEXCOORD_0') : undefined;
			const full = Uint32Array.from(primitive.getIndices()!.getArray()!);
			// Paint mirrors, and thinning frays what it mirrors.
			const off = name === 'paint-car' ? Math.min(error, PAINT) : error;
			const index = picture
				? full
				: MeshoptSimplifier.simplifyWithAttributes(
						full,
						position,
						3,
						normal,
						3,
						[off, off, off],
						null,
						0,
						off,
						off > 0.002 ? ['ErrorAbsolute', 'Prune', 'Permissive'] : ['ErrorAbsolute', 'Prune']
					)[0];
			const lump = lumps.get(id)!.get(name) ?? { position: [], normal: [], index: [], uv: [] };
			lumps.get(id)!.set(name, lump);
			for (const side of both ? [1, -1] : [1]) {
				const flipped = world.determinant() < 0 !== side < 0;
				const known = new Map<number, number>();
				for (let k = 0; k < index.length; k += 3)
					for (const at of flipped ? [0, 2, 1] : [0, 1, 2]) {
						const old = index[k + at];
						let now = known.get(old);
						if (now === undefined) {
							now = lump.position.length / 3;
							known.set(old, now);
							lump.position.push(
								side * position[old * 3],
								position[old * 3 + 1],
								position[old * 3 + 2]
							);
							lump.normal.push(side * normal[old * 3], normal[old * 3 + 1], normal[old * 3 + 2]);
							if (across) lump.uv.push(...across.getElement(old, one).slice(0, 2));
						}
						lump.index.push(now);
					}
			}
		}
	};
	const seen = new Set<string>();
	for (const file of new Set(groups.flatMap(({ from }) => from))) {
		const read = await io.read(fileOf(file));
		const mine = groups.filter(({ from }) => from.includes(file));
		const walk = (node: Node, above: string[]) => {
			const names = [...above, bare(node.getName())];
			const extras = node.getExtras() as { shape?: string; side?: string; season?: string };
			if (extras.side === 'right' || extras.season === 'winter') return;
			const world = new Matrix4().fromArray(node.getWorldMatrix());
			for (const { pivot } of mine)
				if (pivot && node.getName() === pivot)
					pivots.set(pivot, new Vector3().setFromMatrixPosition(world).toArray());
			const group = mine.find(
				({ of, but }) =>
					names.some((name) => of.test(name)) && !names.some((name) => but?.test(name))
			);
			if (group) {
				seen.add(group.id);
				if (node.getMesh()) add(node, world, group);
				const bolt = extras.shape && hardware.get(extras.shape);
				if (bolt) {
					const hang = (one: Node) => {
						if (one.getMesh())
							add(
								one,
								world.clone().multiply(new Matrix4().fromArray(one.getWorldMatrix())),
								group
							);
						one.listChildren().forEach(hang);
					};
					hang(bolt);
				}
			}
			for (const child of node.listChildren()) walk(child, names);
		};
		for (const node of read.getRoot().listScenes()[0].listChildren()) walk(node, []);
	}
	const materials = new Map(
		[...colors].map(([name, { color, metal, rough, picture }]) => [
			name,
			out
				.createMaterial(name)
				.setBaseColorFactor(color as [number, number, number, number])
				.setMetallicFactor(metal)
				.setRoughnessFactor(rough)
				.setAlphaMode(color[3] < 1 ? 'BLEND' : 'OPAQUE')
				.setBaseColorTexture(
					picture ? out.createTexture(name).setImage(picture.data).setMimeType(picture.type) : null
				)
		])
	);
	let triangles = 0;
	const made: BakedGroup[] = [];
	for (const { id, order, like, pivot } of groups) {
		if (!seen.has(id))
			throw new Error(`Journey group ${id} finds nothing: src/course/journey/groups.ts`);
		const home = out.createNode(id);
		scene.addChild(home);
		const [low, high] = [
			[9, 9, 9],
			[-9, -9, -9]
		];
		for (const [name, { position, normal, index, uv }] of lumps.get(id)!) {
			if (!index.length) continue;
			triangles += index.length / 3;
			position.forEach((v, k) => {
				low[k % 3] = Math.min(low[k % 3], v);
				high[k % 3] = Math.max(high[k % 3], v);
			});
			const make = (
				type: 'VEC3' | 'VEC2' | 'SCALAR',
				array: Float32Array<ArrayBuffer> | Uint32Array<ArrayBuffer>
			) => out.createAccessor().setType(type).setArray(array).setBuffer(buffer);
			const primitive = out
				.createPrimitive()
				.setAttribute('POSITION', make('VEC3', new Float32Array(position)))
				.setAttribute('NORMAL', make('VEC3', new Float32Array(normal)))
				.setIndices(make('SCALAR', new Uint32Array(index)))
				.setMaterial(materials.get(name)!);
			if (uv.length) primitive.setAttribute('TEXCOORD_0', make('VEC2', new Float32Array(uv)));
			home.addChild(out.createNode().setMesh(out.createMesh().addPrimitive(primitive)));
		}
		const round = (all: number[]) => all.map((v) => Math.round(v * 1000) / 1000);
		made.push({
			id,
			order,
			like,
			pivot: pivot ? round(pivots.get(pivot)!) : undefined,
			box: [round(low), round(high)]
		});
	}
	out
		.createExtension(EXTMeshoptCompression)
		.setRequired(true)
		.setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
	await out.transform(
		quantize({ quantizePosition: 14, quantizeNormal: 8 }),
		reorder({ encoder: MeshoptEncoder, target: 'size' })
	);
	return { bytes: gzipSync(await io.writeBinary(out), { level: 9 }), groups: made, triangles };
}
