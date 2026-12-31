/** What all of the lab's views stand on: the whole car, a camera, a cut through it, and a second picture on top that shows what's inside. */
import {
	Color,
	DirectionalLight,
	DoubleSide,
	Mesh,
	NeutralToneMapping,
	PerspectiveCamera,
	Plane,
	Raycaster,
	Scene,
	Spherical,
	Vector2,
	Vector3,
	WebGLRenderer
} from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { reloadWhenLost } from '../car/batches';
import { Car, parse } from '../car/car';
import { LAYERS, ORDER, type LayerId } from '../car/layers';
import { lang } from '../texts';
import { Motion, type Joint, type Joints } from '../car/motion';
import { loadJson, loadPack } from '../car/pack';
import { Pace } from '../car/pace';
import { floor, studio } from '../car/studio';
import type { Manifest, PartFacts } from '../facts';
import manifestJson from '../generated/manifest.json';

export type At = [number, number, number];
export interface Look {
	from: At;
	at: At;
}
export interface Told {
	/** How much of the car has arrived, from 0 to 1. */
	onload: (share: number) => void;
	onfail: () => void;
	onpick?: (hit: { node: string; name?: string; at: Vector3 }) => void;
}
export interface Cut {
	axis: 'x' | 'y' | 'z';
	/** Meters along it. What's beyond is away. */
	at: number;
	/** 1 takes away what's farther along the axis, −1 the other side. */
	side: 1 | -1;
}

export class Stage {
	readonly scene = new Scene();
	/** Drawn after the car and over it, so what's in here shows through everything. */
	readonly inside = new Scene();
	readonly camera = new PerspectiveCamera(30, 1, 0.03, 80);
	readonly controls: OrbitControls;
	car?: Car;
	motion?: Motion;
	/** Called before each frame with its milliseconds. `true`: there's more to come. */
	onframe?: (ms: number, time: number) => boolean;
	/** How bright the car is, so that what's inside of it stands out. */
	bright = 1;
	readonly times: number[] = [];

	readonly #renderer: WebGLRenderer;
	readonly #floor = floor();
	#floored = true;
	/** The ground is never cut, so it's a picture of its own, below the others. */
	readonly #ground = new Scene();
	/** What the views asked for, also before there was a car. */
	#asked: { hidden: Set<LayerId>; through: boolean; gone: Set<string> } = {
		hidden: new Set(),
		through: false,
		gone: new Set()
	};
	readonly #stop = new AbortController();
	readonly #still = matchMedia('(prefers-reduced-motion: reduce)').matches;
	readonly #plane = new Plane();
	#planes: Plane[] = [];
	readonly #dispose: (() => void)[] = [];
	#frame = 0;
	#last = 0;
	#dirty = true;
	#size = { width: 1, height: 1 };
	#look: Look;
	#placed = false;
	#flight?: { from: Vector3; at: Vector3; to: Look; since: number };
	#joints: Joints = {};
	#goals: Joints = {};
	readonly #paced = new Pace(4, 24, 20);

	/** `files`: only these assemblies, for a view that needs few of them. Then nothing stands on a floor. */
	constructor(canvas: HTMLCanvasElement, look: Look, told: Told, files?: readonly string[]) {
		this.#look = look;
		const renderer = new WebGLRenderer({
			canvas,
			antialias: true,
			powerPreference: 'high-performance'
		});
		this.#renderer = renderer;
		reloadWhenLost(canvas, this.#stop.signal);
		renderer.toneMapping = NeutralToneMapping;
		renderer.setClearColor('#0b0d10');
		renderer.autoClear = false;
		const light = studio(renderer);
		const key = new DirectionalLight('#ffffff', 1.1);
		key.position.set(3, 6, 4);
		const torch = new DirectionalLight('#eaf2ff', 1.5);
		torch.position.set(0.3, 0.4, 0);
		torch.target.position.set(0, 0, -1);
		this.camera.add(torch, torch.target);
		this.scene.environment = light.texture;
		this.scene.add(key, this.camera);
		this.#ground.add(this.#floor.group);
		this.#floored = !files;
		this.#floor.set(files ? 0 : 1);
		this.controls = new OrbitControls(this.camera, canvas);
		this.controls.enableDamping = true;
		this.controls.dampingFactor = 0.09;
		this.controls.minDistance = 0.12;
		this.controls.maxDistance = 16;
		this.controls.zoomToCursor = true;
		this.controls.addEventListener('change', this.invalidate);
		this.controls.addEventListener('start', () => (this.#flight = undefined));
		if (told.onpick) this.#listen(canvas, told.onpick);
		this.#dispose.push(() => {
			this.controls.dispose();
			light.dispose();
			this.#floor.dispose();
			this.car?.dispose();
			renderer.dispose();
			renderer.forceContextLoss();
		});
		this.#frame = requestAnimationFrame(this.#tick);
		this.#load(told, files).catch(() => {
			if (!this.#stop.signal.aborted) told.onfail();
		});
	}

	invalidate = () => {
		this.#dirty = true;
	};
	get signal() {
		return this.#stop.signal;
	}

	#listen(canvas: HTMLCanvasElement, onpick: NonNullable<Told['onpick']>) {
		let start: PointerEvent | undefined;
		canvas.addEventListener('pointerdown', (event) => (start = event), { signal: this.signal });
		canvas.addEventListener(
			'pointerup',
			(event) => {
				if (!start || Math.hypot(event.x - start.x, event.y - start.y) > 6) return;
				if (event.timeStamp - start.timeStamp > 500) return;
				const { left, top, width, height } = canvas.getBoundingClientRect();
				const caster = new Raycaster();
				caster.setFromCamera(
					new Vector2(((event.x - left) / width) * 2 - 1, 1 - ((event.y - top) / height) * 2),
					this.camera
				);
				// What's cut away can't be tapped.
				const { ray } = caster;
				for (const plane of this.#planes) {
					const far = plane.distanceToPoint(ray.origin);
					const into = plane.normal.dot(ray.direction);
					if (far < 0 && into > 0) ray.origin.addScaledVector(ray.direction, -far / into);
				}
				const hit = this.car?.hitAt(ray);
				if (hit) onpick({ node: hit.node, name: hit.part?.name, at: hit.at });
			},
			{ signal: this.signal }
		);
	}

	async #load({ onload }: Told, only?: readonly string[]) {
		const { signal } = this.#stop;
		const manifest = manifestJson as unknown as Manifest;
		const files = manifest.files.filter(
			({ name }) => !only || name === 'hardware' || only.includes(name)
		);
		const all = files.reduce((sum, { bytes }) => sum + bytes, 0);
		let loaded = 0;
		const get = async (name: string) => {
			const { url } = files.find((one) => one.name === name)!;
			const response = await loadPack(
				url,
				(bytes) => onload(Math.min(0.99, (loaded += bytes) / all)),
				signal
			);
			return { name, scene: await parse(await response.arrayBuffer()) };
		};
		const [parts, motion, library] = await Promise.all([
			loadJson<PartFacts[]>(manifest.facts[lang], signal),
			loadJson<{ joints: Joint[]; couplings: never[] }>(manifest.motion, signal),
			get('hardware')
		]);
		this.motion = new Motion(motion);
		const car = new Car(manifest, parts, this.motion);
		car.setLibrary(library.scene);
		this.car = car;
		this.scene.add(car.group);
		this.#dress();
		this.#settle();
		const known = files.map(({ name }) => name).filter((name) => name !== 'hardware');
		const first = ORDER.map((names) => names.filter((name) => known.includes(name)));
		const steps = [
			...first.filter((names) => names.length),
			...known.filter((name) => !ORDER.flat().includes(name)).map((one) => [one])
		];
		const hold = () => new Promise<void>((go) => setTimeout(go));
		const line: Promise<Awaited<ReturnType<typeof get>>[]>[] = [];
		const fill = () => {
			while (line.length < 3 && steps.length) {
				const step = Promise.all(steps.shift()!.map(get));
				step.catch(() => {});
				line.push(step);
			}
		};
		for (fill(); line.length; fill()) {
			const step = await line.shift()!;
			signal.throwIfAborted();
			await car.add(step, hold);
			signal.throwIfAborted();
			this.invalidate();
		}
		onload(1);
		await car.release(hold);
		this.invalidate();
	}

	// ---------------------------------------------------------------- What the views ask for

	setSize(width: number, height: number) {
		if (!width || !height) return;
		this.#size = { width, height };
		this.camera.aspect = width / height;
		this.camera.updateProjectionMatrix();
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * (1 - 0.15 * this.#paced.level));
		this.#renderer.setSize(width, height, false);
		if (!this.#placed) {
			this.#placed = true;
			this.#stand(this.#look);
		}
		this.#draw();
	}
	/** Narrow pictures need more room for the same thing. */
	#place({ from, at }: Look) {
		const far = Math.max(1, 1.35 / this.camera.aspect);
		const to = new Vector3(...at);
		return { at: to, from: new Vector3(...from).sub(to).multiplyScalar(far).add(to) };
	}
	#stand(look: Look) {
		const { from, at } = this.#place(look);
		this.camera.position.copy(from);
		this.controls.target.copy(at);
		this.controls.update();
	}
	go(look: Look) {
		this.#look = look;
		if (!this.#placed) return;
		if (this.#still) this.#stand(look);
		else
			this.#flight = {
				from: this.camera.position.clone(),
				at: this.controls.target.clone(),
				to: look,
				since: performance.now()
			};
		this.invalidate();
	}
	/** Turns to a place without changing the side that one looks from. */
	goTo(at: At, far = 1.1) {
		const way = this.camera.position.clone().sub(this.controls.target).normalize();
		this.go({
			at,
			from: way
				.multiplyScalar(far)
				.add(new Vector3(...at))
				.toArray() as At
		});
	}
	/** Goes around what one looks at, by degrees, and nearer or farther: for keys and buttons. */
	orbit(across: number, up: number, far = 1) {
		const { target } = this.controls;
		const way = new Spherical().setFromVector3(this.camera.position.clone().sub(target));
		way.theta += (across * Math.PI) / 180;
		way.phi = Math.min(Math.max(way.phi - (up * Math.PI) / 180, 0.05), Math.PI - 0.05);
		way.radius = Math.min(
			Math.max(way.radius * far, this.controls.minDistance),
			this.controls.maxDistance
		);
		this.#flight = undefined;
		this.camera.position.setFromSpherical(way).add(target);
		this.controls.update();
		this.invalidate();
	}
	cut(cut?: Cut) {
		this.#planes = [];
		if (cut) {
			this.#plane.normal.set(0, 0, 0);
			this.#plane.normal[cut.axis] = -cut.side;
			this.#plane.constant = cut.side * cut.at;
			this.#planes = [this.#plane];
		}
		// Half a car throws no whole shadow.
		this.#floor.set(!this.#floored ? 0 : cut ? 0.4 : 1);
		// A few parts alone, cut open: their walls have an inside too. The whole car would take too long to draw that way.
		if (cut && !this.#floored)
			this.car?.group.traverse((one) => {
				if (one instanceof Mesh) for (const m of [one.material].flat()) m.side = DoubleSide;
			});
		this.invalidate();
	}
	/** The same cut for shaders: what's below 0 is away. */
	get plane(): [number, number, number, number] {
		const [one] = this.#planes;
		return one ? [...one.normal.toArray(), one.constant] : [0, 0, 0, 1];
	}
	#dress() {
		const { hidden, through, gone } = this.#asked;
		this.car?.setHidden(hidden);
		this.car?.setGone(gone);
		this.car?.setThrough(through);
		this.scene.environmentIntensity = through ? 1.5 : 1;
		this.invalidate();
	}
	/** Only these layers, or all. */
	show(layers?: readonly LayerId[]) {
		this.#asked.hidden = new Set(
			layers ? LAYERS.map(({ id }) => id).filter((id) => !layers.includes(id)) : []
		);
		this.#dress();
	}
	through(on: boolean) {
		this.#asked.through = on;
		this.#dress();
	}
	/** Takes single parts off, by their nodes' names. */
	without(...nodes: string[]) {
		this.#asked.gone = new Set(nodes);
		this.#dress();
	}
	/** Joints ease to where they're wanted, or go there at once. */
	pose(goals: Joints, now = false) {
		this.#goals = goals;
		if (now || this.#still) this.#joints = { ...goals };
		this.#settle();
		this.invalidate();
	}
	#settle() {
		const joints = Object.fromEntries(Object.entries(this.#joints).filter(([, by]) => by));
		// It stands where a photo of this car has it, once the hood is up.
		if (joints['hood-turn']) joints['hood-prop-rod-turn'] = (70.5 * joints['hood-turn']) / 66;
		this.car?.setJoints(joints);
	}
	#ease(ms: number) {
		let more = false;
		for (const id of new Set([...Object.keys(this.#goals), ...Object.keys(this.#joints)])) {
			const goal = this.#goals[id] ?? 0;
			const now = this.#joints[id] ?? 0;
			if (goal === now) continue;
			const gap = goal - now;
			this.#joints[id] = Math.abs(gap) < 0.05 ? goal : now + gap * (1 - Math.exp(-ms / 170));
			more = true;
		}
		if (more) this.#settle();
		return more;
	}
	/** Where a place in the car is in the picture, in pixels, or nothing when it's behind. */
	project(at: At): [number, number] | undefined {
		const p = new Vector3(...at).project(this.camera);
		if (p.z > 1) return;
		return [((p.x + 1) / 2) * this.#size.width, ((1 - p.y) / 2) * this.#size.height];
	}

	// ---------------------------------------------------------------- Frames

	#tick = (time: number) => {
		this.#frame = requestAnimationFrame(this.#tick);
		const ms = Math.min(time - this.#last, 100);
		this.#last = time;
		if (this.#flight) {
			const { from, at, to, since } = this.#flight;
			const goal = this.#place(to);
			const part = Math.min((time - since) / 900, 1);
			const t = part * part * (3 - 2 * part);
			this.camera.position.lerpVectors(from, goal.from, t);
			this.controls.target.lerpVectors(at, goal.at, t);
			this.camera.lookAt(this.controls.target);
			if (part >= 1) this.#flight = undefined;
			this.#dirty = true;
		} else this.controls.update();
		if (this.#ease(ms)) this.#dirty = true;
		if (this.onframe?.(ms, time)) this.#dirty = true;
		if (!this.#dirty) return void (this.times.length = 0);
		this.#dirty = false;
		this.#pace(ms);
		this.#draw();
	};
	/** A device that can't keep up gets fewer pixels. */
	#pace(ms: number) {
		if (this.times.push(ms) > 120) this.times.shift();
		if (!this.car || !this.#paced.step(ms)) return;
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * (1 - 0.15 * this.#paced.level));
		this.#renderer.setSize(this.#size.width, this.#size.height, false);
	}
	#draw() {
		const renderer = this.#renderer;
		this.camera.updateMatrixWorld();
		this.car?.choose(this.camera, this.#size.height * renderer.getPixelRatio());
		renderer.clear();
		renderer.render(this.#ground, this.camera);
		renderer.clippingPlanes = this.#planes;
		renderer.toneMappingExposure = this.bright;
		renderer.render(this.scene, this.camera);
		renderer.clippingPlanes = [];
		renderer.toneMappingExposure = 1;
		if (!this.inside.children.length) return;
		renderer.clearDepth();
		renderer.render(this.inside, this.camera);
	}
	/** Frames per second lately, for the smoke test. */
	get fps() {
		const sorted = this.times.toSorted((a, b) => a - b);
		return sorted.length ? Math.round(1000 / sorted[sorted.length >> 1]) : 0;
	}
	/** The picture's height in the screen's own pixels. */
	get tall() {
		return this.#size.height * this.#renderer.getPixelRatio();
	}
	/** Milliseconds for one picture, with the graphics chip's work in it. */
	measure() {
		const gl = this.#renderer.getContext();
		const since = performance.now();
		for (let k = 0; k < 20; k++) this.#draw();
		gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
		return (performance.now() - since) / 20;
	}

	dispose() {
		this.#stop.abort();
		cancelAnimationFrame(this.#frame);
		for (const one of this.#dispose) one();
	}
}
export const rgb = (color: string) => new Color(color);
