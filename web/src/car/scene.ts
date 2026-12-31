/**
 * The picture: camera, light, loading, and what moves by itself. It draws only when something changed. The page tells it what to show and gets
 * told what happened, and knows nothing of three.js.
 */
import {
	Box3,
	DirectionalLight,
	NeutralToneMapping,
	PerspectiveCamera,
	Raycaster,
	Scene,
	Vector2,
	Vector3,
	WebGLRenderer
} from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import type { Manifest, PartFacts } from '../facts';
import type { Axis } from './apart';
import { reloadWhenLost } from './batches';
import { Car, parse } from './car';
import { ORDER, type LayerId } from './layers';
import { Motion, type Joint, type Joints } from './motion';
import { loadJson, loadPack } from './pack';
import { WHEEL_RPM } from './rpm';
import type { Season } from './season';
import { floor, studio } from './studio';
import type { ThingsData } from './things';
import { lang } from '../texts';

export interface Told {
	/** Bytes that have come, of all, and which layers are whole. */
	onload(loaded: number, all: number, ready: ReadonlySet<LayerId>): void;
	onparts(parts: PartFacts[], things: ThingsData): void;
	/** A node was tapped, by its name, or nothing. */
	onpick(node: string | undefined): void;
	onfail(why: string): void;
	/** Somebody took the camera, so it doesn't turn by itself any more. */
	ongrab(): void;
}
/** Pieces of the car: their nodes' names, and the files that they come from. */
export interface Which {
	nodes: ReadonlySet<string>;
	files: ReadonlySet<string>;
}
/** What the driver does. Doors are 0 to 1, the rest in real units. */
export interface Moves {
	doors: { fl: boolean; fr: boolean; rl: boolean; rr: boolean };
	hood: boolean;
	tailgate: boolean;
	/** Degrees, to the left. */
	steering: number;
	/** `undefined` stands still. */
	drive: { kmh: number; rpm: number } | undefined;
	wipers: boolean;
}
export const RESTING: Moves = {
	doors: { fl: false, fr: false, rl: false, rr: false },
	hood: false,
	tailgate: false,
	steering: 0,
	drive: undefined,
	wipers: false
};
/** So many times slower than real, or a gear would seem to turn backward between two frames. */
export const SLOW = 60;

const HOME = { from: new Vector3(4.5, 1.65, 5.6), at: new Vector3(0, 0.7, 0) };
const FOV = 28;
/** An upright phone sees less to the sides. */
const NARROW = 40;
/** How much farther away the car is seen, and how much higher, once it's all apart. */
const APART = { far: 0.85, up: 1.05 };
/** From where a thing by itself is seen, by the axis along which it comes apart. */
const SIDES = {
	x: [0.42, 0.3, 0.86],
	y: [0.62, 0.26, 0.78],
	z: [0.84, 0.32, 0.45]
} as const;
const ease = (t: number) => t * t * (3 - 2 * t);

export class CarScene {
	readonly #renderer: WebGLRenderer;
	readonly #scene = new Scene();
	readonly #camera = new PerspectiveCamera(FOV, 1, 0.03, 80);
	readonly #controls: OrbitControls;
	readonly #told: Told;
	readonly #manifest: Manifest;
	readonly #stop = new AbortController();
	readonly #floor = floor();
	readonly #dispose: (() => void)[] = [];
	#car?: Car;
	#motion?: Motion;
	#frame = 0;
	#last = 0;
	#dirty = true;
	#size = { width: 1, height: 1 };
	/** How much of the screen's own sharpness is used while something moves. */
	#sharp = 1;
	#slow = 0;
	#rough = false;
	#idle = 0;
	#flight:
		{ from: Vector3; at: Vector3; toFrom: Vector3; toAt: Vector3; since: number } | undefined;
	#turning = false;
	/** Unpacking holds frames up, so a turn would stutter: the car stands still until all of it is there. */
	#loading = true;
	/** From 0 to 1, how fast it turns, so that it starts gently. */
	#spin = 0;
	#still = matchMedia('(prefers-reduced-motion: reduce)').matches;
	#moves = RESTING;
	/** Where the doors and the rest are on their way to `#moves`. */
	#now: Record<string, number> = {};
	#run = { wheels: 0, engine: 0, wiper: 0 };
	#apart = { now: 0, goal: 0 };
	#wanted: LayerId[] = [];
	/** Files that have arrived. */
	readonly #done = new Set<string>();
	/** What the camera goes to as soon as it's here. */
	#waiting?: { which: Which; alone: boolean };
	#only?: Which;
	#back = false;
	/** Pixels that the picture's middle moves right and down, away from what lies over it. */
	#aside = [0, 0];
	#placed = false;
	#body = true;
	/** Milliseconds of the last frames, for `measure`. */
	readonly times: number[] = [];

	constructor(canvas: HTMLCanvasElement, manifest: Manifest, told: Told) {
		this.#manifest = manifest;
		this.#told = told;
		const renderer = new WebGLRenderer({
			canvas,
			antialias: true,
			powerPreference: 'high-performance'
		});
		this.#renderer = renderer;
		reloadWhenLost(canvas, this.#stop.signal);
		renderer.toneMapping = NeutralToneMapping;
		renderer.setClearColor('#0b0d10');
		const light = studio(renderer);
		this.#scene.environment = light.texture;
		this.#scene.add(this.#floor.group);
		const key = new DirectionalLight('#ffffff', 1.1);
		key.position.set(3, 6, 4);
		// Goes where one looks, so that nothing inside stays black.
		const torch = new DirectionalLight('#eaf2ff', 1.5);
		this.#camera.add(torch, torch.target);
		torch.position.set(0.3, 0.4, 0);
		torch.target.position.set(0, 0, -1);
		this.#scene.add(key, this.#camera);

		const controls = new OrbitControls(this.#camera, canvas);
		this.#controls = controls;
		controls.enableDamping = true;
		controls.dampingFactor = 0.09;
		controls.minDistance = 0.12;
		controls.maxDistance = 22;
		controls.maxPolarAngle = Math.PI * 0.92;
		controls.zoomToCursor = true;
		controls.addEventListener('change', this.invalidate);
		controls.addEventListener('start', () => {
			this.#flight = this.#waiting = undefined;
			if (this.#turning) told.ongrab();
		});
		this.#listen(canvas);
		this.#dispose.push(() => {
			controls.dispose();
			light.dispose();
			this.#floor.dispose();
			this.#car?.dispose();
			renderer.dispose();
			renderer.forceContextLoss();
		});
		this.#frame = requestAnimationFrame(this.#tick);
		this.#load().catch((error: unknown) => {
			if (!this.#stop.signal.aborted) told.onfail(String(error));
		});
	}

	invalidate = () => {
		this.#dirty = true;
	};

	/** A tap is a press that neither moves nor lasts. */
	#listen(canvas: HTMLCanvasElement) {
		let start: { x: number; y: number; time: number } | undefined;
		let fingers = 0;
		const down = (event: PointerEvent) => {
			fingers++;
			start =
				fingers === 1 ? { x: event.clientX, y: event.clientY, time: event.timeStamp } : undefined;
		};
		const up = (event: PointerEvent) => {
			fingers = Math.max(0, fingers - 1);
			if (
				!start ||
				Math.hypot(event.clientX - start.x, event.clientY - start.y) > 6 ||
				event.timeStamp - start.time > 500
			)
				return;
			const { left, top, width, height } = canvas.getBoundingClientRect();
			const caster = new Raycaster();
			caster.setFromCamera(
				new Vector2(
					((event.clientX - left) / width) * 2 - 1,
					1 - ((event.clientY - top) / height) * 2
				),
				this.#camera
			);
			this.#told.onpick(this.#car?.hitAt(caster.ray)?.node);
		};
		const cancel = () => (fingers = 0);
		canvas.addEventListener('pointerdown', down);
		canvas.addEventListener('pointerup', up);
		canvas.addEventListener('pointercancel', cancel);
		this.#dispose.push(() => {
			canvas.removeEventListener('pointerdown', down);
			canvas.removeEventListener('pointerup', up);
			canvas.removeEventListener('pointercancel', cancel);
		});
	}

	// ---------------------------------------------------------------- Loading

	async #load() {
		const { signal } = this.#stop;
		const { files } = this.#manifest;
		const all = files.reduce((sum, { bytes }) => sum + bytes, 0);
		let loaded = 0;
		const ready = new Set<LayerId>();
		const tell = () => this.#told.onload(loaded, all, ready);
		const get = async (name: string) => {
			const file = files.find((one) => one.name === name)!;
			const response = await loadPack(
				file.url,
				(bytes) => {
					loaded += bytes;
					tell();
				},
				signal
			);
			return { name, scene: await parse(await response.arrayBuffer()) };
		};
		const [parts, things, motion, library] = await Promise.all([
			loadJson<PartFacts[]>(this.#manifest.facts[lang], signal),
			loadJson<ThingsData>(this.#manifest.things[lang], signal),
			loadJson<{ joints: Joint[]; couplings: never[] }>(this.#manifest.motion, signal),
			get('hardware')
		]);
		this.#motion = new Motion(motion);
		const car = new Car(this.#manifest, parts, this.#motion);
		car.setLibrary(library.scene);
		this.#car = car;
		if (this.#season) car.setSeason(this.#season);
		this.#scene.add(car.group);
		// It may ask for something at once, by the page's address.
		this.#told.onparts(parts, things);

		const known = new Set(files.map(({ name }) => name));
		const grouped = new Set(ORDER.flat());
		/** Those that need each other are one step. All others go by themselves. */
		const steps = [
			...ORDER.flatMap((names, k) => (k === 1 ? [names] : names.map((one) => [one]))),
			...files
				.filter(({ name }) => !grouped.has(name) && name !== 'hardware')
				.map(({ name }) => [name])
		]
			.map((names) => names.filter((name) => known.has(name)))
			.filter((names) => names.length);
		const done = this.#done.add('hardware');
		const hold = () => new Promise<void>((go) => setTimeout(go));
		/** What somebody asked for goes first. */
		const next = () => {
			let at = steps.findIndex((names) =>
				names.some((name) => this.#waiting?.which.files.has(name) || this.#only?.files.has(name))
			);
			if (at < 0)
				at = steps.findIndex((names) =>
					names.some((name) =>
						files
							.find((one) => one.name === name)!
							.layers.some((layer) => this.#wanted.includes(layer))
					)
				);
			return steps.splice(Math.max(at, 0), 1)[0];
		};
		// Two on the way, one being unpacked.
		const line: Promise<Awaited<ReturnType<typeof get>>[]>[] = [];
		const fill = () => {
			while (line.length < 3 && steps.length) {
				const step = Promise.all(next().map(get));
				// It's awaited in its turn, and may fail before.
				step.catch(() => {});
				line.push(step);
			}
		};
		for (fill(); line.length; fill()) {
			const step = await line.shift()!;
			signal.throwIfAborted();
			await car.add(step, hold);
			signal.throwIfAborted();
			for (const { name } of step) done.add(name);
			for (const { layers } of files)
				for (const layer of layers)
					if (files.every((one) => !one.layers.includes(layer) || done.has(one.name)))
						ready.add(layer);
			tell();
			const { which, alone } = this.#waiting ?? {};
			if (which && this.#here(which)) this.#frameNow(which, alone!, false);
			this.#shade();
			this.invalidate();
		}
		this.#loading = false;
		this.invalidate();
		await car.release(hold);
		this.invalidate();
	}

	// ---------------------------------------------------------------- What the page asks for

	setSize(width: number, height: number) {
		this.#size = { width, height };
		this.#camera.aspect = width / height;
		this.#camera.fov = width < height ? NARROW : FOV;
		this.#project();
		this.#resize();
		if (!this.#placed) {
			this.#placed = true;
			this.#camera.position.copy(this.#home());
			this.#controls.target.copy(HOME.at);
			this.#controls.update();
		}
		// Now, since a resized canvas is empty until the next picture.
		this.#draw();
	}
	#project() {
		const { width, height } = this.#size;
		const [x, y] = this.#aside;
		// It also updates the projection.
		this.#camera.setViewOffset(width, height, -x, -y, width, height);
	}
	/** Something lies over the picture, so its middle moves away from there. */
	setAside(x: number, y: number) {
		this.#aside = [x, y];
		this.#project();
		this.invalidate();
	}
	/** From where the whole car fits. */
	#home() {
		const wide = Math.tan((this.#camera.fov * Math.PI) / 360) * this.#camera.aspect;
		// Seen from the side, as it turns, the car needs this much to each side per meter of distance.
		const far = Math.max(1, 0.39 / wide);
		return HOME.from.clone().sub(HOME.at).multiplyScalar(far).add(HOME.at);
	}
	#shade() {
		const reach = this.#only && this.#car?.reach();
		const together = Math.max(0, 1 - this.#apart.now * 4);
		if (this.#only) {
			this.#floor.group.visible = !!reach;
			if (reach) {
				// A small thing gets a small pool of light, right below it, also when it comes apart.
				const { near, far } = reach;
				const size = near.getSize(new Vector3());
				const low = near.min.y + (Math.min(far.min.y, near.min.y) - near.min.y) * this.#apart.now;
				near.getCenter(this.#floor.group.position).setY(low - size.length() * 0.015);
				const least = size.length() * 0.14;
				this.#floor.group.scale.set(
					Math.max(size.x / 1.9, least),
					1,
					Math.max(size.z / 4.6, least)
				);
				this.#floor.set(0.75 * together);
			}
		} else {
			this.#floor.group.visible = true;
			this.#floor.group.position.setScalar(0);
			this.#floor.group.scale.setScalar(1);
			this.#floor.set(this.#body ? together : 0);
		}
		// Closed, the car is black on black, as it should be. Its insides are there to be seen.
		this.#scene.environmentIntensity =
			this.#body && !this.#only ? 1 + 0.9 * this.#apart.now : this.#only ? 2 : 1.5;
	}
	#resize() {
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * (this.#rough ? this.#sharp : 1));
		this.#renderer.setSize(this.#size.width, this.#size.height, false);
	}
	setHidden(layers: ReadonlySet<LayerId>, wanted: LayerId[]) {
		this.#wanted = wanted;
		this.#car?.setHidden(layers);
		this.#body = !layers.has('body');
		this.#shade();
		this.invalidate();
	}
	#season?: Season;
	setSeason(season: Season) {
		this.#season = season;
		this.#car?.setSeason(season);
		this.#shade();
		this.invalidate();
	}
	setThrough(through: boolean) {
		this.#car?.setThrough(through);
		this.invalidate();
	}
	/** Shows only these, or the car again. `axis`: along which they come apart. `back`: their face is to the rear. */
	setOnly(which: Which | undefined, { axis, back }: { axis?: Axis; back?: true } = {}) {
		this.#only = which;
		this.#back = !!back;
		this.#car?.setOnly(which?.nodes, axis);
		this.#shade();
		this.invalidate();
	}
	/** Takes pieces off, one by one. */
	setGone(nodes: ReadonlySet<string>) {
		this.#car?.setGone(nodes);
		this.invalidate();
	}
	setApart(by: number) {
		this.#apart.goal = by;
		this.invalidate();
	}
	setMoves(moves: Moves) {
		this.#moves = moves;
		this.invalidate();
	}
	setTurning(turning: boolean) {
		this.#turning = turning && !this.#still;
		if (!this.#turning) this.#spin = 0;
		this.invalidate();
	}
	mark(which: Which | undefined) {
		this.#car?.light(which?.nodes);
		this.invalidate();
	}
	has({ nodes }: Which) {
		return this.#car?.has(nodes) ?? false;
	}
	#here({ files }: Which) {
		return [...files].every((name) => this.#done.has(name));
	}

	/**
	 * Goes to a part or a thing, or waits for it to load. Within the car, it's seen from the side that one is on, and of several the nearest.
	 * `alone`: from its own best side, since nothing is in the way, and closer.
	 */
	goTo(which: Which, alone = false) {
		this.#waiting = undefined;
		if (this.#here(which)) this.#frameNow(which, alone, true);
		else this.#waiting = { which, alone };
	}
	#frameNow({ nodes }: Which, alone: boolean, fly: boolean) {
		this.#waiting = undefined;
		const car = this.#car;
		if (!car) return;
		// It's framed as it will be, not on its way there.
		if (alone && this.#apart.now !== this.#apart.goal) {
			this.#apart.now = this.#apart.goal;
			car.setApart(this.#apart.now);
			this.#shade();
		}
		const many = !alone && nodes.size > 1 && nodes.size < 20;
		const all = car.boxOf(nodes);
		if (!all) return;
		// Bolts all over the car, or a left one and a right one.
		const wide = all.getSize(new Vector3()).length() > 1.2;
		const box = (many && wide && car.boxOfNearest(nodes, this.#camera.position)) || all;
		if (!alone) return this.#look(box, 2, fly);
		const center = box.getCenter(new Vector3());
		// Across the row that it makes when it comes apart.
		const way = new Vector3(...SIDES[car.along]);
		if (center.x < -0.2) way.x *= -1;
		if (center.z < -1.6 || this.#back) way.z *= -1;
		this.#look(box, 1.3, fly, way.normalize());
	}
	goToLayer(layer: LayerId) {
		this.#waiting = undefined;
		const box = this.#car?.boxOfLayer(layer);
		if (box) this.#look(box, 1.12);
	}
	/** So far away that the box fills what's free of the picture, times `room`. */
	#look(box: Box3, room: number, fly = true, given?: Vector3) {
		const way = given ?? this.#camera.position.clone().sub(this.#controls.target).normalize();
		if (way.y < 0.15) way.setY(0.15).normalize();
		const right = new Vector3(0, 1, 0).cross(way).normalize();
		const up = way.clone().cross(right);
		const half = box.getSize(new Vector3()).multiplyScalar(0.5);
		/** How far the box reaches in a direction, from its middle. */
		const reach = ({ x, y, z }: Vector3) =>
			Math.max(Math.abs(x) * half.x + Math.abs(y) * half.y + Math.abs(z) * half.z, 0.012);
		const { width, height } = this.#size;
		const [x, y] = this.#aside.map(Math.abs);
		const tall = Math.tan((this.#camera.fov * Math.PI) / 360);
		const far = Math.max(
			(reach(up) * room) / (tall * Math.max(0.3, 1 - (2 * y) / height)),
			(reach(right) * room) / (tall * this.#camera.aspect * Math.max(0.3, 1 - (2 * x) / width))
		);
		const center = box.getCenter(new Vector3());
		const away = Math.min(Math.max(far + reach(way) * 0.6, 0.2), 20);
		this.#fly(center.clone().addScaledVector(way, away), center, fly);
	}
	goHome() {
		this.#waiting = undefined;
		const { from, at } = this.#spread(this.#home(), HOME.at.clone(), 0, this.#apart.goal);
		this.#fly(from, at);
	}
	/** Where a camera goes so that a car that's coming apart stays in the picture. */
	#spread(from: Vector3, at: Vector3, before: number, now: number) {
		const reach = this.#only && this.#car?.reach();
		const size = (box: Box3) => box.getSize(new Vector3()).length();
		const { far, up: rise } = reach
			? { far: Math.max(0, 1.12 * (size(reach.far) / size(reach.near) - 1)), up: 0 }
			: APART;
		const more = (1 + far * now) / (1 + far * before);
		const up = rise * (now - before);
		from.sub(at).multiplyScalar(more).add(at);
		from.y += up;
		at.y += up;
		return { from, at };
	}
	#fly(from: Vector3, at: Vector3, slowly = true) {
		if (this.#still || !slowly) {
			this.#flight = undefined;
			this.#camera.position.copy(from);
			this.#controls.target.copy(at);
			this.#controls.update();
		} else
			this.#flight = {
				from: this.#camera.position.clone(),
				at: this.#controls.target.clone(),
				toFrom: from.clone(),
				toAt: at.clone(),
				since: performance.now()
			};
		this.invalidate();
	}
	/** For the keyboard: turns by degrees, and comes nearer by a factor. */
	nudge(around: number, up: number, closer: number) {
		const { target } = this.#controls;
		const way = this.#camera.position.clone().sub(target);
		const flat = Math.atan2(way.x, way.z) + (around * Math.PI) / 180;
		const far = Math.min(
			Math.max(way.length() * closer, this.#controls.minDistance),
			this.#controls.maxDistance
		);
		const high = Math.min(
			Math.max(Math.asin(way.y / way.length()) + (up * Math.PI) / 180, -1.2),
			1.45
		);
		this.#camera.position
			.set(Math.sin(flat) * Math.cos(high), Math.sin(high), Math.cos(flat) * Math.cos(high))
			.multiplyScalar(far)
			.add(target);
		this.#controls.update();
		this.invalidate();
	}

	// ---------------------------------------------------------------- Frames

	/** Moves what's on its way. `true` while there's more to come. */
	#step(ms: number, time: number): boolean {
		let more = false;
		if (this.#flight) {
			const { from, at, toFrom, toAt, since } = this.#flight;
			const t = ease(Math.min((time - since) / 900, 1));
			this.#controls.target.lerpVectors(at, toAt, t);
			this.#camera.position.lerpVectors(from, toFrom, t);
			this.#camera.lookAt(this.#controls.target);
			if (t === 1) this.#flight = undefined;
			more = true;
		} else if (this.#turning && !this.#loading) {
			// A late frame slows the turn down for a moment. Catching up would show as a jump.
			const step = Math.min(ms, 34);
			this.#spin = Math.min(1, this.#spin + step / 1500);
			const way = this.#camera.position.clone().sub(this.#controls.target);
			this.#camera.position
				.copy(way.applyAxisAngle(new Vector3(0, 1, 0), step * 0.00016 * ease(this.#spin)))
				.add(this.#controls.target);
			more = true;
		}
		if (this.#apart.now !== this.#apart.goal) {
			const gap = this.#apart.goal - this.#apart.now;
			const before = this.#apart.now;
			this.#apart.now =
				this.#still || Math.abs(gap) < 0.002
					? this.#apart.goal
					: this.#apart.now + gap * (1 - Math.exp(-ms / 90));
			this.#car?.setApart(this.#apart.now);
			this.#shade();
			if (!this.#flight)
				this.#spread(this.#camera.position, this.#controls.target, before, this.#apart.now);
			more = true;
		}
		if (this.#car && this.#motion) more = this.#play(ms) || more;
		return more;
	}

	/** Doors ease to where they're wanted, and shafts run on. */
	#play(ms: number): boolean {
		const { doors, hood, tailgate, steering, drive, wipers } = this.#moves;
		const most = (id: string) => this.#motion!.joints.get(id)?.limits?.max ?? 0;
		const goals: Record<string, number> = {
			'front-door-turn/front-door-left': doors.fl ? most('front-door-turn') : 0,
			'front-door-turn/front-door-right': doors.fr ? most('front-door-turn') : 0,
			'rear-door-turn/rear-door-left': doors.rl ? most('rear-door-turn') : 0,
			'rear-door-turn/rear-door-right': doors.rr ? most('rear-door-turn') : 0,
			'hood-turn': hood ? most('hood-turn') : 0,
			'tailgate-turn': tailgate ? most('tailgate-turn') : 0,
			'steering-wheel-turn': steering
		};
		let changed = false;
		for (const [id, goal] of Object.entries(goals)) {
			const now = this.#now[id] ?? 0;
			if (now === goal) continue;
			const gap = goal - now;
			this.#now[id] =
				this.#still || Math.abs(gap) < 0.05 ? goal : now + gap * (1 - Math.exp(-ms / 170));
			changed = true;
		}
		if (drive) {
			this.#run.wheels += (drive.kmh * WHEEL_RPM * 6 * ms) / 1000 / SLOW;
			this.#run.engine += (drive.rpm * 6 * ms) / 1000 / SLOW;
			changed ||= drive.kmh > 0 || drive.rpm > 0;
		}
		if (wipers) this.#run.wiper += ms * 0.27;
		// They go on to where they park.
		else if (this.#run.wiper % 360)
			this.#run.wiper = Math.min(
				this.#run.wiper + ms * 0.27,
				Math.ceil(this.#run.wiper / 360) * 360
			);
		else if (this.#run.wiper) this.#run.wiper = 0;
		const wiping = wipers || this.#run.wiper !== (this.#now.wiper ?? 0);
		this.#now.wiper = this.#run.wiper;
		if (!changed && !wiping) return false;

		const joints: Joints = {};
		for (const id of Object.keys(goals)) if (this.#now[id]) joints[id] = this.#now[id];
		// It stands where a photo of this car has it, once the hood is up.
		if (joints['hood-turn']) joints['hood-prop-rod-turn'] = (70.5 * joints['hood-turn']) / 66;
		if (this.#run.wheels || this.#run.engine) {
			joints['front-hub-turn'] = this.#run.wheels;
			joints['rear-hub-turn'] = joints['rear-hub-turn@right'] = this.#run.wheels;
			joints['crankshaft-turn'] = this.#run.engine;
		}
		if (this.#run.wiper) joints['wiper-crank-turn'] = this.#run.wiper;
		this.#car!.setJoints(joints);
		return true;
	}

	#tick = (time: number) => {
		this.#frame = requestAnimationFrame(this.#tick);
		const ms = Math.min(time - this.#last, 100);
		this.#last = time;
		// It calls `invalidate` for as long as it glides.
		if (!this.#flight) this.#controls.update();
		if (this.#step(ms, time)) this.#dirty = true;
		if (!this.#dirty) {
			// Standing still, it gets as sharp as the screen.
			if (++this.#idle === 8 && this.#rough) {
				this.#rough = false;
				this.#resize();
				this.#draw();
			}
			return;
		}
		// The time since a frame that wasn't drawn says nothing.
		if (this.#idle === 0) this.#pace(ms);
		this.#idle = 0;
		this.#dirty = false;
		this.#draw();
	};
	/** A device that can't keep up gets fewer pixels while something moves. */
	#pace(ms: number) {
		// Frames are late because of the unpacking then, not because of the pixels.
		if (this.#loading) return;
		if (this.times.push(ms) > 240) this.times.shift();
		this.#slow = ms > 22 ? this.#slow + 1 : Math.max(0, this.#slow - 0.5);
		if (this.#slow < 12 || this.#sharp <= 0.5) return;
		this.#slow = 0;
		this.#sharp = this.#rough ? this.#sharp - 0.15 : Math.min(this.#sharp, 0.85);
		this.#rough = true;
		this.#resize();
	}
	#draw() {
		this.#camera.updateMatrixWorld();
		this.#car?.choose(this.#camera, this.#size.height * this.#renderer.getPixelRatio());
		this.#renderer.render(this.#scene, this.#camera);
	}

	/** For `scripts/smoke.mjs`: what's drawn, and how long a frame takes with the graphics chip's work in it. */
	measure(frames = 24) {
		const gl = this.#renderer.getContext();
		const one = new Uint8Array(4);
		const times: number[] = [];
		const start = this.#camera.position.clone();
		// Ten at a time, since waiting for the chip after each one would count the waiting.
		for (let k = 0; k < frames; k++) {
			const since = performance.now();
			for (let i = 0; i < 10; i++) {
				this.nudge(36 / frames, 0, 1);
				this.#draw();
			}
			gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, one);
			times.push((performance.now() - since) / 10);
		}
		this.#camera.position.copy(start);
		this.#controls.update();
		times.sort((a, b) => a - b);
		const { calls, triangles } = this.#renderer.info.render;
		return {
			middle: times[frames >> 1],
			worst: times[Math.floor(frames * 0.95)],
			calls,
			triangles,
			...this.#car?.count,
			pixels: this.#renderer.getPixelRatio()
		};
	}

	dispose() {
		this.#stop.abort();
		cancelAnimationFrame(this.#frame);
		for (const one of this.#dispose) one();
	}
}
