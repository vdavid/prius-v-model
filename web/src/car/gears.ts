/** The power split by itself, for the lesson: the car's own gears, cut open right in front of the planets, turned by the repo's rules. */
import {
	CircleGeometry,
	Color,
	DirectionalLight,
	DoubleSide,
	Mesh,
	MeshBasicMaterial,
	MeshStandardMaterial,
	NeutralToneMapping,
	Object3D,
	PerspectiveCamera,
	Plane,
	Quaternion,
	Scene,
	Vector3,
	WebGLRenderer,
	type BufferGeometry
} from 'three';
import type { Manifest } from '../facts';
import { parse } from './car';
import { Motion, type Joint } from './motion';
import { loadJson, loadPack } from './pack';
import { WHEEL_RPM } from './rpm';
import { studio } from './studio';

/** One color per shaft, as in the film. */
export const COLORS = {
	generator: '#3d9bff',
	engine: '#ff8a1f',
	wheels: '#2fce7c',
	planets: '#ffd9a6'
};
/** Slowed down so far that no gear seems to turn backward between two frames. */
export const SLOWER = 200;

const WHO: [string, string][] = [
	['power-split-sun', COLORS.generator],
	['power-split-carrier', COLORS.engine],
	['ring-gear', COLORS.wheels],
	...[1, 2, 3, 4].map((k): [string, string] => [`power-split-planet-${k}`, COLORS.planets])
];
/** Where it's cut along the shaft, and where the shaft is, in the car's meters. From blender/planetary-film.mjs. */
const CUT = 0.218;
const SHAFT = new Vector3(CUT, 0.422, 1.569);
/** A white dot on each gear shows how it turns: how far from its own middle, at which angle, and how big. */
const DOTS: Record<string, [number, number, number]> = {
	'power-split-sun': [0.0142, 0.4, 0.0015],
	'ring-gear': [0.0498, 1.1, 0.0022],
	'power-split-carrier': [0.0365, Math.PI / 4, 0.0022],
	'power-split-planet-1': [0.0088, 0, 0.0012],
	'power-split-planet-2': [0.0088, 0, 0.0012],
	'power-split-planet-3': [0.0088, 0, 0.0012],
	'power-split-planet-4': [0.0088, 0, 0.0012]
};

export interface Speeds {
	generator: number;
	engine: number;
	ring: number;
}

export class GearScene {
	/** All speeds in rpm, positive in the way that drives the car forward. */
	static speeds(motion: Motion, kmh: number, rpm: number): Speeds {
		const all = motion.follow(
			{ 'differential-turn': kmh * WHEEL_RPM, 'crankshaft-turn': rpm },
			true
		);
		return { generator: all['power-split-sun-turn'], engine: rpm, ring: all['ring-gear-turn'] };
	}

	readonly #renderer: WebGLRenderer;
	readonly #scene = new Scene();
	readonly #camera = new PerspectiveCamera(15, 1, 0.1, 5);
	readonly #nodes = new Map<string, Object3D>();
	readonly #rest = new Map<string, Quaternion>();
	readonly #stop = new AbortController();
	#motion?: Motion;
	#frame = 0;
	#last = 0;
	#angles = { ring: 0, engine: 0 };
	#want = { kmh: 0, rpm: 0, run: true };
	#shown = { kmh: 0, rpm: 0 };
	#size = 1;

	constructor(
		canvas: HTMLCanvasElement,
		manifest: Manifest,
		onready: (motion: Motion) => void,
		onfail: (why: string) => void
	) {
		this.#renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
		this.#renderer.localClippingEnabled = true;
		this.#renderer.toneMapping = NeutralToneMapping;
		const light = studio(this.#renderer);
		this.#scene.environment = light.texture;
		const key = new DirectionalLight('#ffffff', 2.2);
		key.position.set(-3, 2.2, 1.6);
		this.#scene.add(key);
		// From the engine's side, a little from above: what drives the car forward turns clockwise.
		this.#camera.position.set(CUT - 0.86, SHAFT.y + 0.16, SHAFT.z + 0.2);
		this.#camera.lookAt(SHAFT);
		this.#load(manifest).then(onready, (error: unknown) => {
			if (!this.#stop.signal.aborted) onfail(String(error));
		});
		this.#frame = requestAnimationFrame(this.#tick);
	}

	async #load(manifest: Manifest) {
		const { signal } = this.#stop;
		const file = manifest.files.find(({ name }) => name === 'transaxle')!;
		const [motion, pack] = await Promise.all([
			loadJson<{ joints: Joint[]; couplings: never[] }>(manifest.motion, signal),
			loadPack(file.url, undefined, signal).then((response) => response.arrayBuffer())
		]);
		const tree = await parse(pack);
		signal.throwIfAborted();
		const cut = [new Plane(new Vector3(1, 0, 0), -CUT)];
		tree.updateMatrixWorld(true);
		tree.traverse((node) => {
			if (node instanceof Mesh) node.visible = false;
		});
		for (const [name, color] of WHO) {
			const node = tree.getObjectByName(name);
			if (!node) throw new Error(`The transaxle has no ${name}`);
			this.#nodes.set(name, node);
			this.#rest.set(name, node.quaternion.clone());
			// The cut's face is the inside of the far wall, in one flat color: that looks solid.
			const front = new MeshStandardMaterial({
				color,
				metalness: 0.25,
				roughness: 0.42,
				clippingPlanes: cut
			});
			const inside = new MeshBasicMaterial({
				color: new Color(color).multiplyScalar(0.62),
				side: 1,
				clippingPlanes: cut
			});
			// Planets are nodes of their own below the carrier, and have their own color.
			const paint = (one: Object3D) => {
				if (one !== node && WHO.some(([other]) => other === one.name)) return;
				if (one instanceof Mesh && (one.geometry as BufferGeometry).userData.level === 0) {
					one.visible = true;
					one.material = front;
					if (!one.userData.back) {
						const back = new Mesh(one.geometry, inside);
						back.userData.back = true;
						one.add(back);
					}
				}
				for (const child of [...one.children]) if (!child.userData.back) paint(child);
			};
			paint(node);
			const [far, angle, size] = DOTS[name];
			const dot = new Mesh(
				new CircleGeometry(size, 24),
				new MeshBasicMaterial({
					color: '#ffffff',
					side: DoubleSide,
					toneMapped: false,
					depthTest: false
				})
			);
			dot.renderOrder = 5;
			const middle = node.getWorldPosition(new Vector3());
			dot.position.set(
				CUT - 0.0004,
				middle.y + far * Math.cos(angle),
				middle.z + far * Math.sin(angle)
			);
			dot.rotation.y = -Math.PI / 2;
			dot.updateMatrixWorld();
			this.#scene.add(dot);
			node.attach(dot);
		}
		this.#scene.add(tree);
		this.#motion = new Motion(motion);
		return this.#motion;
	}

	setSize(size: number) {
		if (!size) return;
		this.#size = size;
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
		this.#renderer.setSize(this.#size, this.#size, false);
		this.#renderer.render(this.#scene, this.#camera);
	}
	set(want: { kmh: number; rpm: number; run: boolean }) {
		this.#want = want;
	}

	#tick = (time: number) => {
		this.#frame = requestAnimationFrame(this.#tick);
		const ms = Math.min(time - this.#last, 60);
		this.#last = time;
		if (!this.#motion) return;
		const { kmh, rpm, run } = this.#want;
		// Speeds change over a moment, as they do in the car.
		const near = 1 - Math.exp(-ms / 220);
		this.#shown.kmh += (kmh - this.#shown.kmh) * near;
		this.#shown.rpm += (rpm - this.#shown.rpm) * near;
		if (run) {
			const { ring } = GearScene.speeds(this.#motion, this.#shown.kmh, this.#shown.rpm);
			this.#angles.ring += (ring * 6 * ms) / 1000 / SLOWER;
			this.#angles.engine += (this.#shown.rpm * 6 * ms) / 1000 / SLOWER;
			for (const [name, { turn, about }] of this.#motion.pose({
				'ring-gear-turn': this.#angles.ring,
				'crankshaft-turn': this.#angles.engine
			})) {
				const node = this.#nodes.get(name);
				if (node && turn !== undefined)
					node.quaternion.setFromAxisAngle(new Vector3().fromArray(about!), (turn * Math.PI) / 180);
			}
		}
		this.#renderer.render(this.#scene, this.#camera);
	};

	dispose() {
		this.#stop.abort();
		cancelAnimationFrame(this.#frame);
		this.#scene.traverse((node) => {
			if (node instanceof Mesh) node.geometry.dispose();
		});
		this.#renderer.dispose();
		this.#renderer.forceContextLoss();
	}
}
