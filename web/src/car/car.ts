/**
 * The whole car, file by file. It keeps the files' nodes as a tree of places that's never drawn itself: `Batches` draws the shapes where the
 * nodes say. How the files hang together is the repo's: joins.json, blender/right.mjs, and extras.shape for bolts of the library.
 */
import {
	Box3,
	Color,
	DetachedBindMode,
	DoubleSide,
	Group,
	Material,
	Matrix4,
	Mesh,
	MeshBasicMaterial,
	type MeshStandardMaterial,
	Object3D,
	Quaternion,
	SkinnedMesh,
	Vector3,
	type Ray
} from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { addRight } from '../../../blender/right.mjs';
import type { Manifest, PartFacts } from '../facts';
import { way } from './apart';
import { Batches, type Shape } from './batches';
import { layerOfFile, SKIN, type LayerId } from './layers';
import { Materials } from './materials';
import type { Joints, Motion } from './motion';
import { seasonOn, type Season } from './season';

/** What moves as one when the car comes apart. */
interface Piece {
	node: Object3D;
	part: number;
	layer: LayerId;
	cluster: string;
	way: Vector3;
	box: Box3;
}
/** A shape in its node: a number in `Batches`, or a mesh of its own, for labels and for what bends. */
interface Hung {
	node: Object3D;
	own?: Matrix4;
	piece: number;
	nth?: number;
	mesh?: Mesh;
	/** Of the two sets of wheels, the one it belongs to. */
	season?: Season;
	/** A bolt of the library stays right-handed on the right side. */
	bolt: boolean;
}

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export const parse = async (data: ArrayBuffer) => (await loader.parseAsync(data, '')).scene;

/** What moves away as a whole, before its parts do. */
const CLUSTERS = new Set([
	'front-door-left',
	'front-door-right',
	'rear-door-left',
	'rear-door-right',
	'tailgate',
	'hood'
]);
const CORNERS = ['front-left-side', 'rear-left-side'];

const mirror = new Matrix4().makeScale(-1, 1, 1);
const spot = new Matrix4();
const step = new Vector3();
const bare = (name: string) => name.replace(/@right$/, '').replace(/^look-/, '');

export class Car {
	readonly group = new Group();
	readonly #tree = new Object3D();
	readonly #materials = new Materials();
	readonly #batches = new Batches(this.#materials);
	readonly #hung: Hung[] = [];
	readonly #pieces: Piece[] = [];
	readonly #pieceOf = new Map<Object3D, number>();
	readonly #clusters = new Map<string, Box3>();
	readonly #nodes = new Map<string, Object3D>();
	readonly #joins: Map<string, string>;
	readonly #battery: Manifest['battery'];
	readonly #parts: PartFacts[];
	readonly #partOf = new Map<string, number>();
	/** How the nodes that something moved stood before. */
	readonly #rest = new Map<
		Object3D,
		{ position: Vector3; quaternion: Quaternion; scale: Vector3 }
	>();
	/** The shapes below a node, for as long as no file is added. */
	readonly #below = new Map<Object3D, number[]>();
	/** Which wheels are on. */
	#season: Season;
	#library?: Object3D;
	#motion: Motion;
	#joints: Joints = {};
	#apart = 0;
	#hidden: ReadonlySet<LayerId> = new Set();
	#alone: number | undefined;
	#through = false;
	#gone: ReadonlySet<string> = new Set();
	/** Shapes that are off, by number. */
	#off: ReadonlySet<number> = new Set();
	#marked: number[] = [];
	/** The marked part once more, over everything, so that it shows behind others too. */
	readonly #glow = new Map<number, Mesh>();
	readonly #glowing = new MeshBasicMaterial({
		color: '#c3adff',
		transparent: true,
		opacity: 0.2,
		depthTest: false,
		depthWrite: false
	});

	constructor(
		{ joins, battery }: Manifest,
		parts: PartFacts[],
		motion: Motion,
		season: Season = seasonOn(new Date())
	) {
		this.#season = season;
		this.#joins = new Map(joins);
		this.#battery = battery;
		this.#parts = parts;
		this.#motion = motion;
		parts.forEach((part, k) => part.nodes.forEach((node) => this.#partOf.set(node, k)));
		this.group.add(this.#batches.group);
	}

	/** The library's bolts, which all files refer to. It has to come first. */
	setLibrary(scene: Object3D) {
		scene.updateMatrixWorld(true);
		this.#library = scene;
	}

	/** Adds files that belong together. `hold` lets the page breathe between big steps. */
	async add(files: { name: string; scene: Object3D }[], hold: () => Promise<void>) {
		this.#stand();
		for (const { name, scene } of files) {
			if (name === 'hybrid-battery') scene.position.set(...this.#battery);
			scene.name = `file-${name}`;
			this.#tree.add(scene);
			scene.traverse((node) => {
				if (node.name && !this.#nodes.has(node.name)) this.#nodes.set(node.name, node);
				node.userData.file = name;
			});
		}
		this.#tree.updateMatrixWorld(true);
		// What hangs on something that isn't here yet waits, in its right place.
		for (const [node, onto] of this.#joins) {
			const [one, other] = [this.#nodes.get(node), this.#nodes.get(onto)];
			if (!one || !other) continue;
			other.attach(one);
			this.#joins.delete(node);
		}
		if (files.some(({ name }) => name === 'steering-and-suspension')) {
			addRight(
				this.#tree,
				CORNERS.filter((name) => this.#nodes.has(name))
			);
			this.#tree.traverse((node) => {
				if (node.name && !this.#nodes.has(node.name)) this.#nodes.set(node.name, node);
			});
		}
		this.#tree.updateMatrixWorld(true);
		this.#below.clear();

		const fresh = new Set(files.map(({ name }) => name));
		const from = this.#hung.length;
		const nodes = listOf(this.#tree).filter((node) => fresh.has(node.userData.file) && shown(node));
		const steps = [
			...nodes
				.filter((node) => typeof node.userData.shape === 'string')
				.map((node) => () => this.#bolt(node)),
			...[...byHolder(nodes)].map(([holder, meshes]) => () => {
				for (const one of meshes.filter(isSingle)) this.#single(one);
				for (const shape of pairs(meshes.filter((one) => !isSingle(one))))
					this.#keep(holder, shape);
			})
		];
		let since = performance.now();
		for (const step of steps) {
			step();
			if (performance.now() - since < 12) continue;
			await hold();
			since = performance.now();
		}
		this.#sort(from);
		this.#pose();
		this.#show();
	}

	/** An empty node that asks for a shape of the library. */
	#bolt(node: Object3D) {
		const shape = this.#library?.getObjectByName(node.userData.shape);
		if (!shape) return console.warn(`The library has no ${node.userData.shape}`);
		for (const [holder, meshes] of byHolder(listOf(shape)))
			for (const one of pairs(meshes)) this.#keep(node, one, holder.matrixWorld, true);
	}
	#keep(node: Object3D, shape: Shape, own?: Matrix4, bolt = false) {
		const piece = this.#pieceFor(node);
		const mirrored = !bolt && node.matrixWorld.determinant() < 0;
		const nth = this.#batches.add(shape, SKIN.has(this.#pieces[piece].layer), mirrored);
		this.#hung.push({ node, own, piece, nth, bolt, season: seasonOf(node) });
	}
	#single(node: Mesh) {
		const material = isLabel(node)
			? (node.material as Material)
			: this.#materials.get(node.material as Material);
		let mesh: Mesh;
		if (node instanceof SkinnedMesh) {
			const skin = new SkinnedMesh(node.geometry, material.clone());
			// Its bones say where it is in the car. Detached, its own matrix can still move it away from there.
			skin.bindMode = DetachedBindMode;
			skin.bind(node.skeleton, new Matrix4());
			(skin.material as Material).side = DoubleSide;
			skin.frustumCulled = false;
			mesh = skin;
		} else mesh = new Mesh(node.geometry, material);
		mesh.matrixAutoUpdate = false;
		this.group.add(mesh);
		this.#hung.push({
			node,
			piece: this.#pieceFor(node),
			mesh,
			bolt: false,
			season: seasonOf(node)
		});
	}

	#pieceFor(node: Object3D): number {
		let at: Object3D | null = node;
		let part = -1;
		while (at && at !== this.#tree) {
			const known = this.#pieceOf.get(at);
			if (known !== undefined) return known;
			part =
				this.#partOf.get(at.name.replace(/@right$/, '')) ?? this.#partOf.get(bare(at.name)) ?? -1;
			if (part >= 0) break;
			at = at.parent;
		}
		const home = part >= 0 && at ? at : node;
		let cluster = String(node.userData.file);
		for (let up: Object3D | null = home; up; up = up.parent) {
			const side = CORNERS.find(
				(name) => up!.name === name || up!.name === name.replace('left', 'right')
			);
			if (!side && !CLUSTERS.has(up.name)) continue;
			cluster = up.name;
			break;
		}
		const layer = part >= 0 ? this.#parts[part].layer : layerOfFile(String(node.userData.file));
		this.#pieces.push({ node: home, part, layer, cluster, way: new Vector3(), box: new Box3() });
		this.#pieceOf.set(home, this.#pieces.length - 1);
		return this.#pieces.length - 1;
	}

	/** Where the new pieces are, and so where they go. */
	#sort(from: number) {
		const box = new Box3();
		const touched = new Set<string>();
		for (let k = from; k < this.#hung.length; k++) {
			const { node, own, piece, nth, mesh } = this.#hung[k];
			spot.copy(node.matrixWorld);
			if (own) spot.multiply(own);
			if (nth !== undefined) {
				const { middle, radius } = this.#batches.instances[nth];
				step.copy(middle).applyMatrix4(spot);
				box.setFromCenterAndSize(
					step,
					step.clone().setScalar(radius * 1.3 * spot.getMaxScaleOnAxis())
				);
			} else if (mesh instanceof SkinnedMesh)
				box.setFromCenterAndSize(
					step.setFromMatrixPosition(mesh.skeleton.bones[0].matrixWorld),
					new Vector3()
				);
			else {
				mesh!.geometry.computeBoundingBox();
				box.copy(mesh!.geometry.boundingBox!).applyMatrix4(spot);
			}
			const one = this.#pieces[piece];
			one.box.union(box);
			touched.add(one.cluster);
			if (!this.#clusters.has(one.cluster)) this.#clusters.set(one.cluster, new Box3());
			this.#clusters.get(one.cluster)!.union(box);
		}
		for (const one of this.#pieces) {
			if (!touched.has(one.cluster)) continue;
			one.way = way(
				one.box.getCenter(new Vector3()),
				this.#clusters.get(one.cluster)!.getCenter(new Vector3()),
				one.layer
			);
		}
		for (let k = 0; k < this.#hung.length; k++) this.#put(k);
	}

	#put(k: number) {
		const { node, own, piece, nth, mesh, bolt } = this.#hung[k];
		step.copy(this.#pieces[piece].way).multiplyScalar(this.#apart);
		if (mesh instanceof SkinnedMesh) spot.identity();
		else spot.copy(node.matrixWorld);
		if (bolt && spot.determinant() < 0) spot.multiply(mirror);
		if (own) spot.multiply(own);
		spot.elements[12] += step.x;
		spot.elements[13] += step.y;
		spot.elements[14] += step.z;
		if (nth !== undefined) {
			this.#batches.place(nth, spot);
			this.#glow.get(nth)?.matrix.copy(spot);
		} else mesh!.matrix.copy(spot);
	}

	/** Everything back to how it rests. */
	#stand() {
		for (const [node, { position, quaternion, scale }] of this.#rest) {
			node.position.copy(position);
			node.quaternion.copy(quaternion);
			node.scale.copy(scale);
		}
		this.#rest.clear();
	}
	#pose(before: Iterable<Object3D> = []) {
		const moved = new Set(before);
		for (const [name, { turn, about, slide, scale }] of this.#motion.pose(this.#joints)) {
			const node = this.#nodes.get(name);
			if (!node) continue;
			this.#rest.set(node, {
				position: node.position.clone(),
				quaternion: node.quaternion.clone(),
				scale: node.scale.clone()
			});
			if (turn !== undefined)
				node.quaternion.setFromAxisAngle(step.fromArray(about!), (turn * Math.PI) / 180);
			node.position.add(step.fromArray(slide));
			if (scale) node.scale.multiply(step.fromArray(scale));
			moved.add(node);
		}
		this.#tree.updateMatrixWorld(true);
		const again = new Set<number>();
		for (const node of moved) for (const k of this.#under(node)) again.add(k);
		for (const k of again) this.#put(k);
	}
	#under(node: Object3D): number[] {
		if (!this.#below.size)
			this.#hung.forEach(({ node: home }, k) => {
				for (let up: Object3D | null = home; up; up = up.parent) {
					const list = this.#below.get(up);
					if (list) list.push(k);
					else this.#below.set(up, [k]);
				}
			});
		return this.#below.get(node) ?? [];
	}

	/** Turns joints, and all that follows them. Those that aren't named rest. */
	setJoints(joints: Joints) {
		const before = [...this.#rest.keys()];
		this.#stand();
		this.#joints = joints;
		this.#pose(before);
	}

	/** 0 is together, 1 is all apart. */
	setApart(by: number) {
		this.#apart = by;
		for (let k = 0; k < this.#hung.length; k++) this.#put(k);
	}

	setHidden(layers: ReadonlySet<LayerId>) {
		this.#hidden = layers;
		this.#show();
	}
	/** Only this part, or everything again. */
	setAlone(part: string | undefined) {
		this.#alone = part === undefined ? undefined : this.#parts.findIndex(({ id }) => id === part);
		this.#show();
	}
	/** Changes the wheels. */
	setSeason(season: Season) {
		this.#season = season;
		this.#show();
	}
	/** The season of a part that only one set of wheels has. */
	seasonOf(id: string): Season | undefined {
		const all = new Set(
			this.#hung
				.filter(({ piece }) => this.#parts[this.#pieces[piece].part]?.id === id)
				.map(({ season }) => season)
		);
		return all.size === 1 ? [...all][0] : undefined;
	}
	/** Takes parts off, by their nodes' names. */
	setGone(nodes: ReadonlySet<string>) {
		this.#gone = nodes;
		this.#show();
	}
	/** Takes these nodes off with all that hangs on them, for something else in their place. All others are on. */
	setOff(nodes: string[]) {
		this.#off = new Set(
			nodes.flatMap((name) => {
				const node = this.#nodes.get(name);
				return node ? this.#under(node) : [];
			})
		);
		this.#show();
	}
	setThrough(through: boolean) {
		this.#through = through;
		this.#batches.see(through);
		this.#show();
	}
	#show() {
		for (const [k, { piece, nth, mesh, season }] of this.#hung.entries()) {
			const { part, layer, node } = this.#pieces[piece];
			const wanted =
				(season ?? this.#season) === this.#season &&
				(this.#alone === undefined ? !this.#hidden.has(layer) : part === this.#alone) &&
				!this.#gone.has(node.name) &&
				!this.#off.has(k);
			if (nth !== undefined) this.#batches.want(nth, wanted);
			else
				mesh!.visible = wanted && !(this.#through && SKIN.has(layer) && this.#alone === undefined);
		}
	}

	/** Lights a part up. */
	mark(id: string | undefined) {
		const plain = new Color(1, 1, 1);
		const lit = new Color(1.3, 1.16, 1.62);
		for (const nth of this.#marked) this.#batches.color(nth, plain);
		this.#marked = [];
		for (const one of this.#glow.values()) one.removeFromParent();
		this.#glow.clear();
		if (id === undefined) return;
		for (const { piece, nth, season } of this.#hung) {
			const { part } = this.#pieces[piece];
			if ((season ?? this.#season) !== this.#season) continue;
			if (nth === undefined || part < 0 || this.#parts[part].id !== id) continue;
			this.#batches.color(nth, lit);
			this.#marked.push(nth);
			const { coarse, matrix } = this.#batches.instances[nth];
			const glow = new Mesh(coarse, this.#glowing);
			glow.matrixAutoUpdate = false;
			glow.matrix.copy(matrix);
			glow.renderOrder = 50;
			this.#glow.set(nth, glow);
			this.group.add(glow);
		}
	}

	/** Makes lamps shine: what's above 1 in the color is light of its own. By nodes, since a lamp's left and right are one part. */
	shine(nodes: string[], color = new Color(1, 1, 1)) {
		for (const name of nodes) {
			const node = this.#nodes.get(name);
			if (!node) continue;
			for (const k of this.#under(node)) {
				const { nth } = this.#hung[k];
				if (nth !== undefined) this.#batches.color(nth, color);
			}
		}
	}
	/** The material of a label, by its name in labels/, for one that changes, such as a screen. */
	labelOf(name: string): MeshStandardMaterial | undefined {
		return this.sheetOf(name)?.material as MeshStandardMaterial | undefined;
	}
	/** The label itself. */
	sheetOf(name: string): Mesh | undefined {
		return this.#hung.find(
			({ mesh }) => mesh && (mesh.material as Material).name === `label:${name}`
		)?.mesh;
	}
	/** All that's drawn of one part, in its finest version and as it stands now, without the parts that hang on it. */
	drawnOf(name: string) {
		const home = this.#nodes.get(name);
		const out: { geometry: Mesh['geometry']; matrix: Matrix4; material: Material }[] = [];
		home?.traverse((node) => {
			if (!(node instanceof Mesh) || node.geometry.userData.level) return;
			let up: Object3D | null = node;
			while (up && !this.#pieceOf.has(up)) up = up.parent;
			if (up !== home) return;
			const material = this.#materials.get(node.material as Material);
			out.push({ geometry: node.geometry, matrix: node.matrixWorld.clone(), material });
		});
		return out;
	}
	/** Every node that has come, for a script that picks some by their names. */
	names = () => [...this.#nodes.keys()];
	/** Where a node's own middle is now, in the car. */
	placeOf(name: string): Vector3 | undefined {
		const node = this.#nodes.get(name);
		return node && new Vector3().setFromMatrixPosition(node.matrixWorld);
	}

	/** How a node stands now, in the car. Tells whether there's one. */
	matrixOf(name: string, to: Matrix4): boolean {
		const node = this.#nodes.get(name);
		if (node) to.copy(node.matrixWorld);
		return !!node;
	}

	choose(...given: Parameters<Batches['choose']>) {
		this.#batches.choose(...given);
	}

	/** The part under a finger. What's see-through doesn't count. */
	partAt(ray: Ray): PartFacts | undefined {
		return this.hitAt(ray)?.part;
	}
	/** The same with its node's name and the place where the finger meets it, also for a shape that's no part. */
	hitAt(ray: Ray): { part?: PartFacts; node: string; at: Vector3 } | undefined {
		const owner = new Map<number, number>();
		this.#hung.forEach(({ nth, piece }) => nth !== undefined && owner.set(nth, piece));
		const layerOf = (nth: number) => this.#pieces[owner.get(nth)!];
		const skinless = (nth: number) =>
			!(this.#through && SKIN.has(layerOf(nth).layer) && this.#alone === undefined);
		const hit = this.#batches.hit(ray, skinless);
		if (!hit) return undefined;
		const { part, node } = layerOf(hit.nth);
		return { part: part >= 0 ? this.#parts[part] : undefined, node: node.name, at: hit.at };
	}

	/** Where a part is now, as a box, for the camera. Of a left and a right one, the nearer to `eye`. */
	boxOf(id: string, eye: Vector3): Box3 | undefined {
		const far = ({ node }: Piece) => eye.distanceTo(step.setFromMatrixPosition(node.matrixWorld));
		const all = this.#pieces
			.filter(({ part }) => part >= 0 && this.#parts[part].id === id)
			.sort((a, b) => far(a) - far(b));
		const box = new Box3();
		for (const { node, part } of all) {
			if (!box.isEmpty()) break;
			for (const k of this.#under(node)) {
				const { nth } = this.#hung[k];
				if (nth === undefined || this.#pieces[this.#hung[k].piece].part !== part) continue;
				const { center, reach } = this.#batches.instances[nth];
				box.union(new Box3().setFromCenterAndSize(center, new Vector3().setScalar(reach * 1.4)));
			}
		}
		return box.isEmpty() ? undefined : box;
	}
	/** The same for what a layer has. */
	boxOfLayer(layer: LayerId): Box3 | undefined {
		const box = new Box3();
		for (const { piece, nth } of this.#hung) {
			if (nth === undefined || this.#pieces[piece].layer !== layer) continue;
			const { center, reach } = this.#batches.instances[nth];
			box
				.expandByPoint(step.copy(center).addScalar(reach * 0.5))
				.expandByPoint(step.copy(center).subScalar(reach * 0.5));
		}
		return box.isEmpty() ? undefined : box;
	}

	/** Whether a part's shape has arrived. */
	has = (id: string) => this.#pieces.some(({ part }) => part >= 0 && this.#parts[part].id === id);
	get count() {
		return { ...this.#batches.count, singles: this.#hung.filter(({ mesh }) => mesh).length };
	}
	dispose() {
		this.#batches.dispose();
		this.#materials.dispose();
		this.#glowing.dispose();
		for (const { mesh } of this.#hung) mesh?.geometry.dispose();
	}
}

const seasonOf = (node: Object3D): Season | undefined => {
	for (let one: Object3D | null = node; one; one = one.parent)
		if (one.userData.season) return one.userData.season;
	return undefined;
};
const shown = (node: Object3D) => {
	for (let one: Object3D | null = node; one; one = one.parent) if (!one.visible) return false;
	return true;
};
/**
 * The node that a mesh belongs to: itself, or the group that three.js makes for a mesh with several materials or versions. Its members have no
 * names and no place of their own.
 */
function holderOf(mesh: Mesh): Object3D {
	const { parent, position, scale, userData } = mesh;
	const member =
		parent instanceof Group &&
		userData.name === undefined &&
		position.lengthSq() === 0 &&
		scale.x === 1 &&
		scale.y === 1 &&
		scale.z === 1;
	return member ? parent : mesh;
}
function byHolder(nodes: Iterable<Object3D>): Map<Object3D, Mesh[]> {
	const out = new Map<Object3D, Mesh[]>();
	for (const node of nodes) {
		if (!(node instanceof Mesh)) continue;
		const holder = holderOf(node);
		const list = out.get(holder);
		if (list) list.push(node);
		else out.set(holder, [node]);
	}
	return out;
}
const isLabel = ({ material }: Mesh) => (material as Material).name.startsWith('label:');
const isSingle = (mesh: Mesh) => mesh instanceof SkinnedMesh || isLabel(mesh);
/** Puts the versions of each shape together: `prepare/shapes.ts` numbered them. */
function pairs(meshes: Mesh[]): Shape[] {
	const out = new Map<number, Shape>();
	for (const { geometry, material } of meshes) {
		const { shape, level } = geometry.userData as { shape: number; level: number };
		if (level === 0) out.set(shape, { levels: [geometry], material: material as Material });
	}
	for (const { geometry } of meshes)
		out.get(geometry.userData.shape)!.levels[geometry.userData.level] = geometry;
	return [...out.values()];
}
const listOf = (root: Object3D) => {
	const out: Object3D[] = [];
	root.traverse((node) => out.push(node));
	return out;
};
