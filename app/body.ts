/**
 * The detailed car itself: its files, loaded as they're needed, in the site's own `Car`, which draws them. Whoever shows it says how its joints
 * stand and what's off, by the names of its parts.
 */
import {
	Matrix4,
	Mesh,
	Object3D,
	PerspectiveCamera,
	Quaternion,
	SkinnedMesh,
	Vector3,
	type Material,
	type MeshStandardMaterial
} from 'three';
import { Car, parse } from '../site/web/src/car/car';
import type { LayerId } from '../site/web/src/car/layers';
import { Motion, type Joint, type Joints } from '../site/web/src/car/motion';
import { loadJson, loadPack } from '../site/web/src/car/pack';
import { seasonOn, type Season } from '../site/web/src/car/season';
import type { PartFacts } from '../site/web/src/facts';
import { urlOf, type Steps } from './files';

interface Facts {
	files: { name: string; bytes: number; raw: number }[];
	where: Record<string, string>;
	joins: [string, string][];
	battery: [number, number, number];
	parts: PartFacts[];
	motion: { joints: Joint[]; couplings: never[] };
}

/** Between two steps of unpacking, the page may draw and listen. */
const hold = () => new Promise<void>((go) => setTimeout(go));

export class Body {
	readonly car: Car;
	readonly season: Season;
	readonly motion: Motion;
	readonly #facts: Facts;
	readonly #signal: AbortSignal;
	/** The files that have come, with the names of all their nodes. */
	readonly files = new Map<string, string[]>();
	readonly #asked = new Set<string>();
	#line: Promise<void> = Promise.resolve();
	/** What the files hang in. The right side's nodes are only there. */
	#tree?: Object3D;

	private constructor(facts: Facts, library: Object3D, signal: AbortSignal) {
		this.#facts = facts;
		this.#signal = signal;
		this.season = seasonOn(new Date());
		this.motion = new Motion(facts.motion);
		this.car = new Car(facts, facts.parts, this.motion, this.season);
		this.car.setLibrary(library);
	}
	static async open(signal: AbortSignal) {
		const [facts, library] = await Promise.all([
			loadJson<Facts>(urlOf('facts'), signal),
			loadPack(urlOf('hardware'), undefined, signal)
				.then((response) => response.arrayBuffer())
				.then(parse)
		]);
		return new Body(facts, library, signal);
	}

	/**
	 * Loads what isn't here yet, one step after the other. `onstep` runs after each that brought something. Once `wanted` says no, the rest can wait
	 * until somebody asks again.
	 */
	need(steps: Steps, onstep: () => void, wanted = () => true): Promise<void> {
		const line = steps
			.map((names) =>
				names.filter((name) => {
					const fresh = !this.#asked.has(name);
					this.#asked.add(name);
					return fresh;
				})
			)
			.filter((names) => names.length);
		this.#line = this.#line.then(async () => {
			for (const names of line) {
				if (!wanted()) {
					for (const name of names) this.#asked.delete(name);
					continue;
				}
				const scenes = names.map(async (name) => {
					const response = await loadPack(urlOf(name), undefined, this.#signal);
					return { name, scene: await parse(await response.arrayBuffer()) };
				});
				const files = await Promise.all(scenes);
				this.#signal.throwIfAborted();
				for (const { name, scene } of files) {
					const nodes: string[] = [];
					scene.traverse(({ name }) => name && nodes.push(name));
					this.files.set(name, nodes);
				}
				await this.car.add(files, hold);
				this.#tree = files[0].scene.parent ?? undefined;
				this.#signal.throwIfAborted();
				onstep();
			}
		});
		return this.#line;
	}
	/** Whether all of these have come. */
	has = (steps: Steps) => steps.flat().every((name) => this.files.has(name));
	/** The files that these nodes are in. */
	filesOf(nodes: readonly string[]): string[] {
		const all = nodes.flatMap((node) => this.#facts.where[node.replace(/@right$/, '')] ?? []);
		return [...new Set(all)].filter((name) => !/^wheels-/.test(name) || name.endsWith(this.season));
	}
	/** All nodes of these files that have come. */
	nodesOf = (...files: string[]) => files.flatMap((name) => this.files.get(name) ?? []);

	/** What's above the window line, and comes off with the roof: `scripts/car-parts.mjs` cuts it there. */
	tops = () => [
		...this.nodesOf('body', 'body-shell', 'doors').filter((name) => name.endsWith('-top')),
		...this.nodesOf('glass').filter((name) => /^glass-on-.*-door-/.test(name))
	];

	node(name: string): Object3D | undefined {
		return this.#tree?.getObjectByName(name);
	}
	/** The names of a node and of all that hangs on it. */
	under(names: readonly string[]): Set<string> {
		const out = new Set<string>();
		for (const name of names) this.node(name)?.traverse((one) => one.name && out.add(one.name));
		return out;
	}
	/** What's drawn of these nodes and below them, for one more picture of it in another material. */
	copies(names: readonly string[], material: Material): Mesh[] {
		const out: Mesh[] = [];
		for (const name of names)
			this.node(name)?.traverse((node) => {
				if (!(node instanceof Mesh) || node instanceof SkinnedMesh) return;
				if (node.geometry.userData.level) return;
				const copy = new Mesh(node.geometry, material);
				copy.matrixAutoUpdate = false;
				copy.matrix.copy(node.matrixWorld);
				out.push(copy);
			});
		return out;
	}
	/** Lights up a shape that bends, which `Car` draws by itself. Gives the way back. */
	tint(name: string, color: string): () => void {
		const { geometry } = (this.node(name) ?? {}) as Partial<Mesh>;
		const drawn = this.car.group.children.find(
			(one) => one instanceof SkinnedMesh && one.geometry === geometry
		);
		if (!(drawn instanceof SkinnedMesh)) return () => {};
		const material = drawn.material as MeshStandardMaterial;
		const before = material.emissive.clone();
		material.emissive.set(color);
		return () => material.emissive.copy(before);
	}
	/** The way a part comes off, in meters, and in its own frame. */
	outOf(name: string): Vector3 | undefined {
		const { out } = this.node(name)?.userData ?? {};
		return Array.isArray(out) ? new Vector3().fromArray(out) : undefined;
	}
	/** The most that a joint goes. */
	most = (id: string) => this.motion.joints.get(id)?.limits?.max ?? 0;
	/** A joint of our own, to slide parts along a line in their own frame. */
	slide(id: string, nodes: string[], along: Vector3) {
		const joint = { id, part: '', nodes, joint: 'slide', axis: { value: along.toArray() } };
		this.motion.joints.set(id, joint);
	}

	pose(joints: Joints) {
		this.car.setJoints(joints);
	}
	hide(layers: ReadonlySet<LayerId>) {
		this.car.setHidden(layers);
	}
	/**
	 * Picks what to draw for this camera. `lifted` is how the whole car stands in the scene: `Car` knows only its own space, so the camera goes
	 * there. `tall`: the picture's height in real pixels.
	 */
	choose(camera: PerspectiveCamera, lifted: Object3D, tall: number) {
		inverse.copy(lifted.matrixWorld).invert();
		eye.fov = camera.fov;
		eye.projectionMatrix.copy(camera.projectionMatrix);
		eye.matrixWorldInverse.multiplyMatrices(camera.matrixWorldInverse, lifted.matrixWorld);
		eye.position.copy(camera.position).applyMatrix4(inverse);
		this.car.choose(eye, tall);
	}
	dispose() {
		this.car.dispose();
	}
}
const inverse = new Matrix4();
const eye = new PerspectiveCamera();

/** Which way a direction in the car points for whatever hangs on this node. */
export function inFrameOf(node: Object3D | null | undefined, direction: Vector3): Vector3 {
	if (!node) return direction.clone();
	const turned = new Quaternion();
	const scale = new Vector3();
	node.updateWorldMatrix(true, false);
	node.matrixWorld.decompose(new Vector3(), turned, scale);
	const out = direction.clone().applyQuaternion(turned.invert());
	// The right side is mirrored.
	return scale.x < 0 ? out.setX(-out.x) : out;
}
