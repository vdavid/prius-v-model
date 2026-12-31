/**
 * The whole car in one small file, for a guided way through it: groups fade, light up, and move, the camera flies from stop to stop, and gas
 * runs along lines. Knows nothing of the page. What's in the file: `groups.ts`.
 */
import {
	CatmullRomCurve3,
	Color,
	DirectionalLight,
	DoubleSide,
	Group,
	InstancedMesh,
	Matrix4,
	Mesh,
	MeshBasicMaterial,
	type MeshStandardMaterial,
	NeutralToneMapping,
	PerspectiveCamera,
	Plane,
	Scene,
	ShaderMaterial,
	SphereGeometry,
	Spherical,
	TubeGeometry,
	Vector3,
	WebGLRenderer,
	type BufferGeometry,
	type Material,
	type Object3D
} from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { parse } from '../../car/car';
import { Materials } from '../../car/materials';
import { loadPack } from '../../car/pack';
import { floor, studio } from '../../car/studio';
import type { Look } from '../../lab/stage';
import type { Dirt, Scenery, Show, Stream } from '../types';

export interface JourneyFile {
	url: string;
	bytes: number;
	groups: {
		id: string;
		order: number;
		like?: string;
		pivot?: number[];
		box: [number[], number[]];
	}[];
}
/** How solid each way of showing is, how much of an outline it has, and the color that it's in. */
const LOOKS: Record<
	Show,
	{ solid: number; ghost: number; tint?: string; by?: number; matte?: number }
> = {
	solid: { solid: 1, ghost: 0 },
	// Bare metal mirrors the dark around it, so cut open it's black on black.
	plain: { solid: 1, ghost: 0, tint: '#aab4bd', by: 0.8, matte: 1 },
	ghost: { solid: 0, ghost: 1 },
	faint: { solid: 0, ghost: 0.35 },
	off: { solid: 0, ghost: 0 },
	in: { solid: 1, ghost: 0, tint: '#4f9dff', by: 0.62 },
	out: { solid: 1, ghost: 0, tint: '#ff7a33', by: 0.62 },
	this: { solid: 1, ghost: 0, tint: '#b79bff', by: 0.7 }
};
/** The same numbers each time, so that nothing jumps. */
const dice = (k: number) => {
	const v = Math.sin(k * 127.1 + 311.7) * 43758.5453;
	return v - Math.floor(v);
};
/** An upright picture is one that's narrower than this. */
const TALL = 1.25;

interface Part {
	home: Group;
	pivot: Vector3;
	uniforms: Record<'solid' | 'ghost' | 'by' | 'matte', { value: number }> & {
		tint: { value: Color };
	};
	skins: { mesh: Mesh; before: Mesh; clear: boolean }[];
	order: number;
	like: string;
	move: Vector3;
	turn: number;
}

export class JourneyScene {
	readonly camera = new PerspectiveCamera(30, 1, 0.05, 60);
	readonly controls: OrbitControls;
	/** How long the camera flies, in milliseconds. A film takes more time. */
	flight = 1300;
	/** After each picture, for the names and the little map. */
	ondraw?: () => void;
	readonly times: number[] = [];

	readonly #renderer: WebGLRenderer;
	readonly #scene = new Scene();
	readonly #over = new Scene();
	readonly #ground = new Scene();
	readonly #floor = floor();
	readonly #materials = new Materials();
	/** Fills the depth first, so that a group that fades is one veil, and not all of its layers. */
	readonly #veil = new MeshBasicMaterial({
		colorWrite: false,
		side: DoubleSide,
		// Among the see-through ones, so that a group further out can't hide one inside of it.
		transparent: true
	});
	readonly #parts = new Map<string, Part>();
	readonly #streams = new Map<
		string,
		{ mesh: Mesh<BufferGeometry, ShaderMaterial>; goal: number }
	>();
	readonly #dirt: InstancedMesh[] = [];
	readonly #still: boolean;
	readonly #stop = new AbortController();
	readonly #light: { dispose(): void };
	readonly #cut = new Plane(new Vector3(-1, 0, 0), 9);
	#frame = 0;
	#last = 0;
	#dirty = true;
	#seen = true;
	#sharp = 1;
	#slow = 0;
	#size = { width: 1, height: 1 };
	#look?: Look;
	#scenery?: Scenery;
	#flight?: { from: Spherical; at: Vector3; since: number };

	constructor(canvas: HTMLCanvasElement, still: boolean) {
		this.#still = still;
		const renderer = new WebGLRenderer({
			canvas,
			antialias: true,
			powerPreference: 'high-performance'
		});
		this.#renderer = renderer;
		renderer.toneMapping = NeutralToneMapping;
		renderer.toneMappingExposure = 1.15;
		renderer.setClearColor('#0b0d10');
		renderer.autoClear = false;
		const light = studio(renderer);
		this.#light = light;
		this.#scene.environment = light.texture;
		this.#scene.environmentIntensity = 1.35;
		const key = new DirectionalLight('#ffffff', 1.3);
		key.position.set(3, 6, 5);
		const torch = new DirectionalLight('#eaf2ff', 1.7);
		torch.position.set(0.3, 0.5, 0);
		torch.target.position.set(0, 0, -1);
		this.camera.add(torch, torch.target);
		this.#scene.add(key, this.camera);
		this.#ground.add(this.#floor.group);
		this.controls = new OrbitControls(this.camera, canvas);
		Object.assign(this.controls, {
			enableDamping: true,
			dampingFactor: 0.09,
			enableZoom: false,
			enablePan: false,
			minDistance: 0.3,
			maxDistance: 14,
			maxPolarAngle: 1.75
		});
		this.controls.addEventListener('change', this.invalidate);
		this.controls.addEventListener('start', () => (this.#flight = undefined));
		// The page scrolls with a finger up and down. Across turns the car.
		canvas.style.touchAction = 'pan-y';
		this.#frame = requestAnimationFrame(this.#tick);
	}
	invalidate = () => {
		this.#dirty = true;
	};

	async load(file: JourneyFile) {
		const response = await loadPack(file.url, undefined, this.#stop.signal);
		const scene = await parse(await response.arrayBuffer());
		this.#stop.signal.throwIfAborted();
		for (const one of file.groups) {
			const from = scene.getObjectByName(one.id);
			if (from) this.#add(one, from);
		}
		this.#paint(0, true);
		this.invalidate();
	}
	#add({ id, order, like = id, pivot }: JourneyFile['groups'][number], from: Object3D) {
		const home = new Group();
		const part: Part = {
			home,
			pivot: new Vector3().fromArray(pivot ?? [0, 0, 0]),
			uniforms: {
				solid: { value: 1 },
				ghost: { value: 0 },
				tint: { value: new Color() },
				by: { value: 0 },
				matte: { value: 0 }
			},
			skins: [],
			order,
			like,
			move: new Vector3(),
			turn: 0
		};
		from.updateWorldMatrix(true, true);
		from.traverse((one) => {
			if (!(one instanceof Mesh)) return;
			const base = this.#materials.get(one.material as Material);
			const mesh = new Mesh(one.geometry, this.#dress(base as MeshStandardMaterial, part));
			const before = new Mesh(one.geometry, this.#veil);
			for (const own of [before, mesh]) {
				own.matrixAutoUpdate = false;
				own.matrix.copy(one.matrixWorld);
				own.matrix.elements[12] -= part.pivot.x;
				own.matrix.elements[13] -= part.pivot.y;
				own.matrix.elements[14] -= part.pivot.z;
				home.add(own);
			}
			part.skins.push({ mesh, before, clear: base.transparent });
		});
		this.#parts.set(id, part);
		this.#scene.add(home);
	}
	#dress(from: MeshStandardMaterial, { uniforms }: Part): Material {
		const made = from.clone();
		made.side = DoubleSide;
		const open = from.transparent ? from.opacity : 1;
		made.opacity = 1;
		made.onBeforeCompile = (shader) => {
			shader.uniforms.uSolid = uniforms.solid;
			shader.uniforms.uGhost = uniforms.ghost;
			shader.uniforms.uTint = uniforms.tint;
			shader.uniforms.uBy = uniforms.by;
			shader.uniforms.uMatte = uniforms.matte;
			shader.fragmentShader = shader.fragmentShader
				.replace(
					'void main() {',
					'uniform float uSolid, uGhost, uBy, uMatte;\nuniform vec3 uTint;\nvoid main() {'
				)
				.replace(
					'#include <color_fragment>',
					'#include <color_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, uTint, uBy * 0.8);'
				)
				.replace(
					'#include <metalnessmap_fragment>',
					'#include <metalnessmap_fragment>\nmetalnessFactor *= 1.0 - uMatte;\nroughnessFactor = mix(roughnessFactor, 0.75, uMatte);'
				)
				.replace(
					'#include <emissivemap_fragment>',
					'#include <emissivemap_fragment>\ntotalEmissiveRadiance += uTint * uBy * 0.2;'
				)
				.replace(
					'#include <opaque_fragment>',
					`float rim = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.0);
					float seen = uSolid * ${open.toFixed(3)};
					diffuseColor.a = seen + (1.0 - uSolid) * uGhost * (0.05 + 0.6 * rim);
					outgoingLight = mix(vec3(0.42, 0.6, 0.76), outgoingLight, seen / max(diffuseColor.a, 0.0001));
					#include <opaque_fragment>`
				);
		};
		made.customProgramCacheKey = () => `journey-${open}`;
		return made;
	}

	/** Lines that something runs along. */
	addStream(id: string, { ways, from, to = from, wide = 0.009 }: Stream) {
		for (const [k, way] of ways.entries()) {
			const points = way.map((at) => new Vector3(...at));
			const curve = new CatmullRomCurve3(points, false, 'centripetal');
			const long = curve.getLength();
			const mesh = new Mesh<BufferGeometry, ShaderMaterial>(
				new TubeGeometry(curve, Math.max(24, Math.round(long * 90)), wide, 8),
				new ShaderMaterial({
					uniforms: {
						by: { value: 0 },
						time: { value: 0 },
						span: { value: long },
						a: { value: new Color(from) },
						b: { value: new Color(to) }
					},
					vertexShader:
						'varying vec2 at; void main() { at = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
					fragmentShader: `uniform float by, time, span; uniform vec3 a, b; varying vec2 at;
						void main() {
							float bend = abs(fract(at.y * 2.0) - 0.5) * 0.9;
							float step = fract(at.x * span / 0.055 - time + bend);
							float dash = smoothstep(0.0, 0.12, step) * smoothstep(0.66, 0.54, step);
							float ends = smoothstep(0.0, 0.03, at.x) * smoothstep(1.0, 0.97, at.x);
							gl_FragColor = vec4(mix(a, b, at.x), by * ends * (0.2 + 0.8 * dash));
							#include <colorspace_fragment>
						}`,
					transparent: true,
					depthTest: false,
					depthWrite: false
				})
			);
			mesh.visible = false;
			this.#over.add(mesh);
			this.#streams.set(`${id}/${k}`, { mesh, goal: 0 });
		}
	}

	/** Dirt that sticks along a way, between two shares of it. It's cut with what it sits in. */
	addDirt({ way, from, to, wide, many }: Dirt) {
		const curve = new CatmullRomCurve3(way.map((at) => new Vector3(...at)));
		const dirt = new InstancedMesh(
			new SphereGeometry(0.0021, 8, 6),
			new MeshBasicMaterial({ color: '#9a5f38' }),
			many
		);
		const spot = new Matrix4();
		for (let k = 0; k < many; k++) {
			const at = curve.getPointAt(from + (to - from) * dice(k + 900));
			const turn = dice(k + 31) * Math.PI * 2;
			const [x, y, z] = [Math.cos(turn), Math.sin(turn), Math.sin(turn * 3) * 0.7];
			const far = wide * (0.7 + 0.3 * dice(k + 57));
			const size = 0.6 + dice(k + 77);
			spot
				.makeTranslation(at.x + x * far, at.y + y * far, at.z + z * far)
				.scale(new Vector3(size, size, size));
			dirt.setMatrixAt(k, spot);
		}
		dirt.frustumCulled = false;
		dirt.visible = false;
		this.#over.add(dirt);
		this.#dirt.push(dirt);
	}

	// ---------------------------------------------------------------- What the stops ask for

	/** Goes to a stop. The first one stands there at once. */
	go(scenery: Scenery) {
		const first = !this.#scenery;
		this.#scenery = scenery;
		for (const [key, one] of this.#streams)
			one.goal = scenery.streams?.includes(key.split('/')[0]) ? 1 : 0;
		this.#look = this.#lookOf(scenery);
		if (first || this.#still) this.#stand();
		else
			this.#flight = {
				from: new Spherical().setFromVector3(
					this.camera.position.clone().sub(this.controls.target)
				),
				at: this.controls.target.clone(),
				since: performance.now()
			};
		this.invalidate();
	}
	/** Upright pictures may have a look of their own, or need more room for the same thing. */
	#lookOf({ look, tall }: Scenery): Look {
		const { aspect } = this.camera;
		if (tall && aspect < TALL) return tall;
		const to = new Vector3(...look.at);
		const from = new Vector3(...look.from).sub(to).multiplyScalar(Math.max(1, 1.35 / aspect));
		return { at: look.at, from: from.add(to).toArray() };
	}
	#stand() {
		if (!this.#look) return;
		this.#flight = undefined;
		this.controls.target.fromArray(this.#look.at);
		this.camera.position.fromArray(this.#look.from);
		this.controls.update();
		this.#paint(0, true);
	}
	/** Brings each group nearer to what the stop wants. Tells whether there's more to come. */
	#paint(ms: number, now = this.#still): boolean {
		const { show = {}, move = {}, turn = {}, cut, rest = 'off' } = this.#scenery ?? {};
		const by = now ? 1 : 1 - Math.exp(-ms / 260);
		let more = false;
		const near = (from: number, to: number) => {
			const next = Math.abs(to - from) < 0.003 ? to : from + (to - from) * by;
			if (next !== to) more = true;
			return next;
		};
		for (const [id, part] of this.#parts) {
			const want = LOOKS[show[id] ?? show[part.like] ?? rest];
			const { solid, ghost, tint, by: tinted, matte } = part.uniforms;
			solid.value = near(solid.value, want.solid);
			ghost.value = near(ghost.value, want.ghost);
			if (want.tint) tint.value.lerp(new Color(want.tint), tinted.value < 0.02 ? 1 : by);
			tinted.value = near(tinted.value, want.by ?? 0);
			matte.value = near(matte.value, want.matte ?? 0);
			const [x, y, z] = move[id] ?? move[part.like] ?? [0, 0, 0];
			part.move.set(near(part.move.x, x), near(part.move.y, y), near(part.move.z, z));
			part.turn = near(part.turn, turn[id] ?? 0);
			part.home.position.copy(part.pivot).add(part.move);
			part.home.rotation.x = (-part.turn * Math.PI) / 180;
			part.home.visible = solid.value > 0 || ghost.value > 0;
			const whole = solid.value === 1;
			const planes = cut?.of.includes(id) ? [this.#cut] : null;
			for (const { mesh, before, clear } of part.skins) {
				const material = mesh.material as Material;
				const through = clear || !whole;
				if (material.transparent !== through || !material.clippingPlanes !== !planes) {
					material.transparent = through;
					material.clippingPlanes = planes;
					material.needsUpdate = true;
				}
				material.depthWrite = whole && !clear;
				before.visible = !whole && !clear;
				before.renderOrder = part.order * 2;
				mesh.renderOrder = through ? part.order * 2 + 1 : 0;
			}
		}
		for (const one of this.#dirt) one.visible = !!this.#scenery?.dirt;
		if (cut) this.#cut.constant = cut.at;
		this.#renderer.localClippingEnabled = !!cut;
		for (const { mesh, goal } of this.#streams.values()) {
			const { by } = mesh.material.uniforms;
			by.value = near(by.value, goal);
			mesh.visible = by.value > 0;
		}
		return more;
	}

	setSize(width: number, height: number) {
		if (!width || !height) return;
		this.#size = { width, height };
		this.camera.aspect = width / height;
		this.camera.updateProjectionMatrix();
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * this.#sharp);
		this.#renderer.setSize(width, height, false);
		if (this.#scenery) {
			const { from, at } = this.#lookOf(this.#scenery);
			// A phone's bars that come and go change the size a little, and nobody's own view may jump for that.
			if (`${from}` !== `${this.#look?.from}` && (!this.#look || !this.#flight)) {
				this.#look = { from, at };
				this.#stand();
			}
		}
		this.#draw();
	}
	/** Nothing is drawn while nobody sees it. */
	setSeen(seen: boolean) {
		this.#seen = seen;
		if (seen) this.invalidate();
	}
	/** Goes around what one looks at, by degrees, and nearer or farther: for keys. */
	orbit(across: number, up: number, far = 1) {
		const { target } = this.controls;
		const way = new Spherical().setFromVector3(this.camera.position.clone().sub(target));
		way.theta += (across * Math.PI) / 180;
		way.phi = Math.min(Math.max(way.phi - (up * Math.PI) / 180, 0.05), 1.75);
		way.radius = Math.min(Math.max(way.radius * far, 0.3), 14);
		this.#flight = undefined;
		this.camera.position.setFromSpherical(way).add(target);
		this.controls.update();
		this.invalidate();
	}
	/** Where a place in the car is in the picture, in pixels. */
	project(at: readonly number[]): [number, number] {
		const p = new Vector3().fromArray(at).project(this.camera);
		return [((p.x + 1) / 2) * this.#size.width, ((1 - p.y) / 2) * this.#size.height];
	}

	// ---------------------------------------------------------------- Frames

	#tick = (time: number) => {
		this.#frame = requestAnimationFrame(this.#tick);
		const ms = Math.min(time - this.#last, 100);
		this.#last = time;
		if (!this.#seen) return;
		if (this.#flight && this.#look) {
			this.#fly(this.#flight, this.#look);
			this.#dirty = true;
		} else this.controls.update();
		if (this.#paint(ms)) this.#dirty = true;
		for (const { mesh } of this.#streams.values())
			if (mesh.visible && !this.#still) {
				mesh.material.uniforms.time.value += ms / 900;
				this.#dirty = true;
			}
		if (!this.#dirty) return void (this.times.length = 0);
		this.#dirty = false;
		this.#pace(ms);
		this.#draw();
	};
	/** Around the car the short way, never through it. */
	#fly({ from, at, since }: { from: Spherical; at: Vector3; since: number }, look: Look) {
		const part = Math.min((performance.now() - since) / this.flight, 1);
		const t = part < 0.5 ? 4 * part ** 3 : 1 - (2 - 2 * part) ** 3 / 2;
		const goal = new Vector3().fromArray(look.at);
		const to = new Spherical().setFromVector3(new Vector3().fromArray(look.from).sub(goal));
		const turn = Math.PI * 2;
		const across = ((((to.theta - from.theta + Math.PI) % turn) + turn) % turn) - Math.PI;
		this.controls.target.lerpVectors(at, goal, t);
		this.camera.position
			.setFromSphericalCoords(
				from.radius * (to.radius / from.radius) ** t,
				from.phi + (to.phi - from.phi) * t,
				from.theta + across * t
			)
			.add(this.controls.target);
		this.camera.lookAt(this.controls.target);
		if (part >= 1) this.#flight = undefined;
	}
	/** A device that can't keep up gets fewer pixels. */
	#pace(ms: number) {
		if (this.times.push(ms) > 120) this.times.shift();
		this.#slow = ms > 24 ? this.#slow + 1 : Math.max(0, this.#slow - 0.5);
		if (this.#slow < 20 || this.#sharp <= 0.5 || !this.#parts.size) return;
		this.#slow = 0;
		this.#sharp -= 0.15;
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * this.#sharp);
		this.#renderer.setSize(this.#size.width, this.#size.height, false);
	}
	#draw() {
		const renderer = this.#renderer;
		renderer.clear();
		renderer.render(this.#ground, this.camera);
		renderer.render(this.#scene, this.camera);
		renderer.clearDepth();
		renderer.render(this.#over, this.camera);
		this.ondraw?.();
	}
	dispose() {
		cancelAnimationFrame(this.#frame);
		this.#stop.abort();
		this.controls.dispose();
		this.#light.dispose();
		this.#floor.dispose();
		this.#materials.dispose();
		this.#veil.dispose();
		for (const { skins } of this.#parts.values())
			for (const { mesh } of skins) {
				mesh.geometry.dispose();
				(mesh.material as Material).dispose();
			}
		for (const { mesh } of this.#streams.values()) {
			mesh.geometry.dispose();
			mesh.material.dispose();
		}
		for (const one of this.#dirt) {
			one.geometry.dispose();
			(one.material as Material).dispose();
			one.dispose();
		}
		this.#renderer.dispose();
		this.#renderer.forceContextLoss();
	}
}
