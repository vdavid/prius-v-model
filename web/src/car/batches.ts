/**
 * All shapes of the car, drawn material by material. One by one they'd be 4,900 draws, more than a phone can do in a frame: like this it's about
 * a hundred. Each shape is an instance in its material's batch, with a place, a color, and one of up to three versions,
 * each for when what it lacks is less than about a pixel.
 */
import {
	BatchedMesh,
	Box3,
	BufferAttribute,
	BufferGeometry,
	Color,
	Frustum,
	Group,
	Matrix4,
	Mesh,
	MeshBasicMaterial,
	Raycaster,
	Ray,
	Sphere,
	Vector3,
	type Intersection,
	type InterleavedBufferAttribute,
	type Material,
	type PerspectiveCamera
} from 'three';
import { GLOSSY, type Materials } from './materials';

/** How far each version of a shape may be off, in meters: as in prepare/shapes.ts. */
const LEVELS = [0.0001, 0.001, 0.004];
/**
 * What a batch starts with. Most materials have few shapes, and a hundred batches with room for big ones took 400 MB, twice: here and in graphics
 * memory. An iPhone closes a page for that.
 */
const ROOM = { vertices: 1 << 11, indices: 1 << 12, instances: 32 };
/** That many pixels of error are fine. */
const FINE = 1.2;

export interface Shape {
	/** From the finest to the coarsest. One that wouldn't be much smaller than the one before is missing. */
	levels: [BufferGeometry, ...(BufferGeometry | undefined)[]];
	material: Material;
}

interface Batch {
	mesh: BatchedMesh;
	material: Material;
	/** The files' shapes that are already in it, to their numbers there. */
	known: Map<BufferGeometry, number>;
	room: { vertices: number; indices: number; instances: number };
	used: { vertices: number; indices: number; instances: number };
	skin: boolean;
	flipped: boolean;
}
interface Instance {
	batch: Batch;
	id: number;
	/** Its versions' numbers in the batch, one for each of `LEVELS`. */
	levels: number[];
	/** What a tap is tested against. */
	coarse: BufferGeometry;
	radius: number;
	middle: Vector3;
	/** Around it, by itself. */
	box: Box3;
	/** In the car, as posed and moved apart. */
	matrix: Matrix4;
	center: Vector3;
	reach: number;
	wanted: boolean;
	/** The version that's drawn, or -1. */
	shown: number;
}

const flip = new Matrix4().makeScale(-1, 1, 1);
const white = new Color(1, 1, 1);

/** Tight arrays with four numbers per corner, which is what graphics memory likes. */
function plain(geometry: BufferGeometry, fine: boolean): BufferGeometry {
	const out = new BufferGeometry();
	const put = (name: string, Type: typeof Int16Array | typeof Int8Array, most: number) => {
		const from = geometry.getAttribute(name) as BufferAttribute | InterleavedBufferAttribute;
		const array = new Type(from.count * 4);
		for (let k = 0; k < from.count; k++) {
			array[k * 4] = Math.round(from.getX(k) * most);
			array[k * 4 + 1] = Math.round(from.getY(k) * most);
			array[k * 4 + 2] = Math.round(from.getZ(k) * most);
		}
		out.setAttribute(name, new BufferAttribute(array, 4, true));
	};
	put('position', Int16Array, 32767);
	if (fine) put('normal', Int16Array, 32767);
	else put('normal', Int8Array, 127);
	out.setIndex(geometry.index);
	return out;
}

/**
 * A phone may take a page's graphics away while one looks at another app. Then the shapes are gone, since `release` leaves them only there, and the
 * page has to load them again.
 */
export function reloadWhenLost(canvas: HTMLCanvasElement, signal: AbortSignal) {
	canvas.addEventListener('webglcontextrestored', () => location.reload(), { signal });
}

export class Batches {
	readonly group = new Group();
	readonly instances: Instance[] = [];
	readonly #materials: Materials;
	/** The ones that still take new shapes. */
	readonly #batches = new Map<string, Batch>();
	readonly #all: Batch[] = [];
	readonly #plain = new Map<BufferGeometry, BufferGeometry>();
	#ghostly = false;

	constructor(materials: Materials) {
		this.#materials = materials;
	}

	#batch(material: Material, skin: boolean, flipped: boolean): Batch {
		const key = `${material.name}|${skin}|${flipped}`;
		const known = this.#batches.get(key);
		if (known) return known;
		const room = { ...ROOM };
		const own = this.#materials.get(material);
		const mesh = new BatchedMesh(room.instances, room.vertices, room.indices, own);
		// `choose` does both, once per move of the camera and for all batches together.
		mesh.perObjectFrustumCulled = false;
		mesh.sortObjects = own.transparent;
		mesh.frustumCulled = false;
		mesh.matrixAutoUpdate = false;
		// A mirrored shape is inside out. Mirroring the batch as well tells WebGL about it.
		if (flipped) mesh.matrix.copy(flip);
		mesh.name = key;
		const batch: Batch = {
			mesh,
			material: own,
			known: new Map(),
			room,
			used: { vertices: 0, indices: 0, instances: 0 },
			skin,
			flipped
		};
		this.#batches.set(key, batch);
		this.#all.push(batch);
		this.#dress(batch);
		this.group.add(mesh);
		return batch;
	}

	#shape(batch: Batch, geometry: BufferGeometry, fine: boolean): number {
		const known = batch.known.get(geometry);
		if (known !== undefined) return known;
		const tight = this.#plainOf(geometry, fine);
		const { room, used } = batch;
		used.vertices += tight.getAttribute('position').count;
		used.indices += tight.index!.count;
		if (used.vertices > room.vertices || used.indices > room.indices) {
			while (used.vertices > room.vertices) room.vertices = Math.ceil(room.vertices * 1.6);
			while (used.indices > room.indices) room.indices = Math.ceil(room.indices * 1.6);
			batch.mesh.setGeometrySize(room.vertices, room.indices);
		}
		const id = batch.mesh.addGeometry(tight);
		batch.known.set(geometry, id);
		return id;
	}
	#plainOf(geometry: BufferGeometry, fine: boolean) {
		const made = this.#plain.get(geometry) ?? plain(geometry, fine);
		this.#plain.set(geometry, made);
		return made;
	}

	/** Puts a shape into the car, and gives its number. `mirrored` ones stand on the right side. */
	add({ levels, material }: Shape, skin: boolean, mirrored: boolean): number {
		const batch = this.#batch(material, skin, mirrored);
		const glossy = GLOSSY.has(material.name);
		if (++batch.used.instances > batch.room.instances) {
			batch.room.instances *= 2;
			batch.mesh.setInstanceCount(batch.room.instances);
		}
		const [near] = levels;
		const ids: number[] = [];
		LEVELS.forEach((_, k) =>
			ids.push(levels[k] ? this.#shape(batch, levels[k], glossy) : ids[k - 1])
		);
		const id = batch.mesh.addInstance(ids[0]);
		batch.mesh.setColorAt(id, white);
		batch.mesh.setVisibleAt(id, false);
		const coarse = this.#plainOf(levels[1] ?? near, glossy);
		if (!near.boundingSphere) near.computeBoundingSphere();
		if (!near.boundingBox) near.computeBoundingBox();
		const { center, radius } = near.boundingSphere!;
		this.instances.push({
			batch,
			id,
			levels: ids,
			coarse,
			radius,
			middle: center,
			box: near.boundingBox!,
			matrix: new Matrix4(),
			center: new Vector3(),
			reach: 0,
			wanted: true,
			shown: -1
		});
		return this.instances.length - 1;
	}

	/**
	 * For when everything's here: batches give back the room they don't need, and what's in graphics memory leaves the page's own. That's half of
	 * what the car takes, and an iPhone closes pages that take too much. A shape that comes later gets a batch of its own.
	 */
	async release(hold: () => Promise<void>) {
		const full = [...this.#batches.values()];
		this.#batches.clear();
		this.#plain.clear();
		for (const { mesh, used, known } of full) {
			// Sorting asks for these, and computes them from the corners the first time.
			for (const id of known.values()) mesh.getBoundingSphereAt(id, ball);
			known.clear();
			mesh.setGeometrySize(used.vertices, used.indices);
			const { index, attributes } = mesh.geometry;
			for (const one of [index!, ...Object.values(attributes)] as BufferAttribute[])
				one.onUpload(forget);
			await hold();
		}
	}

	place(nth: number, matrix: Matrix4) {
		const one = this.instances[nth];
		one.matrix.copy(matrix);
		one.center.copy(one.middle).applyMatrix4(matrix);
		one.reach = one.radius * matrix.getMaxScaleOnAxis();
		one.batch.mesh.setMatrixAt(
			one.id,
			one.batch.flipped ? place.multiplyMatrices(flip, matrix) : matrix
		);
	}
	want(nth: number, wanted: boolean) {
		this.instances[nth].wanted = wanted;
	}
	color(nth: number, color: Color) {
		const { batch, id } = this.instances[nth];
		batch.mesh.setColorAt(id, color);
	}

	/** Which shapes to draw, and which version of each. `tall`: the picture's height in real pixels. */
	choose(camera: PerspectiveCamera, tall: number) {
		frustum.setFromProjectionMatrix(
			place.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
		);
		const eye = camera.position;
		/** Pixels per meter, one meter away. */
		const sharp = tall / (2 * Math.tan((camera.fov * Math.PI) / 360));
		for (const one of this.instances) {
			let shown = -1;
			if (one.wanted) {
				const { center, reach } = one;
				const far = Math.max(eye.distanceTo(center) - reach, 0.02);
				ball.center.copy(center);
				ball.radius = reach;
				const pixels = sharp / far;
				if (reach * 2 * pixels > 1.3 && frustum.intersectsSphere(ball)) {
					shown = LEVELS.length - 1;
					while (shown && LEVELS[shown] * pixels > FINE) shown--;
				}
			}
			if (shown === one.shown) continue;
			const { mesh } = one.batch;
			if (shown >= 0) mesh.setGeometryIdAt(one.id, one.levels[shown]);
			if (shown < 0 !== one.shown < 0) mesh.setVisibleAt(one.id, shown >= 0);
			else change(mesh);
			one.shown = shown;
		}
	}

	/** The nearest shape that a ray hits, among those that `may` be hit. */
	hit(
		ray: Ray,
		may: (nth: number) => boolean
	): { nth: number; at: Vector3; far: number } | undefined {
		const found: { nth: number; near: number }[] = [];
		this.instances.forEach((one, nth) => {
			if (!one.wanted || !may(nth)) return;
			ball.center.copy(one.center);
			ball.radius = one.reach;
			if (ray.intersectsSphere(ball))
				found.push({ nth, near: ray.origin.distanceTo(one.center) - one.reach });
		});
		found.sort((a, b) => a.near - b.near);
		let best: { nth: number; at: Vector3; far: number } | undefined;
		caster.ray.copy(ray);
		for (const { nth, near } of found) {
			if (best && near > best.far) break;
			const { coarse, matrix } = this.instances[nth];
			probe.geometry = coarse;
			probe.matrixWorld.copy(matrix);
			const hits: Intersection[] = [];
			probe.raycast(caster, hits);
			for (const { distance, point } of hits)
				if (!best || distance < best.far) best = { nth, at: point.clone(), far: distance };
		}
		return best;
	}

	/** The skin turns into something one looks through. */
	see(through: boolean) {
		this.#ghostly = through;
		for (const batch of this.#all) this.#dress(batch);
	}
	#dress({ mesh, material, skin }: Batch) {
		const ghost = skin && this.#ghostly;
		mesh.material = ghost ? this.#materials.ghost : material;
		mesh.renderOrder = ghost ? 20 : material.transparent ? 10 : 0;
	}

	get count() {
		return { batches: this.#all.length, instances: this.instances.length };
	}
	dispose() {
		for (const { mesh } of this.#all) mesh.dispose();
	}
}

/** `setGeometryIdAt` alone doesn't tell a batch to list its draws anew. */
const change = (mesh: BatchedMesh) =>
	((mesh as unknown as { _visibilityChanged: boolean })._visibilityChanged = true);

/** An attribute knows its count by itself. three.js only asks the numbers what kind they are. */
function forget(this: BufferAttribute) {
	this.array = this.array.slice(0, 0);
}

const place = new Matrix4();
const frustum = new Frustum();
const ball = new Sphere();
const caster = new Raycaster();
const probe = new Mesh(new BufferGeometry(), new MeshBasicMaterial({ side: 2 }));
