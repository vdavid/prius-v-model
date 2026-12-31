/** Draws the washers at work: the hoses with the water in them, the jets and drops, and the wipers that follow. Moves the car's own wipers. */
import {
	BufferAttribute,
	BufferGeometry,
	CatmullRomCurve3,
	CylinderGeometry,
	DoubleSide,
	Group,
	LineBasicMaterial,
	LineSegments,
	Matrix4,
	Mesh,
	MeshBasicMaterial,
	ShaderMaterial,
	TubeGeometry,
	Vector3
} from 'three';
import { Drops } from './drops';
import { fill, type Room } from './loop';
import { Spray, type Swipe } from './spray';
import { rgb, type Stage } from './stage';
import { Washer, type Blade, type Glass, type Line, type WasherPack } from './washers';

export type Side = 'front' | 'rear';
/** A tap lets it spray this long, in seconds, also when the hose has to fill first. */
const TAP = 1.6;
/** It stops by itself then: the owner's manual says not to run the pump for long without water. */
const MOST = 20;
/** Degrees a second of the front wiper's motor, 45 turns a minute, and seconds for one sweep of the rear one there and back. Both by eye. */
const MOTOR = 270;
const REAR = { sweep: 1.7, most: 140 };

/** What one reads beside the picture. */
export interface Told {
	side?: Side;
	state: 'rest' | 'coming' | 'spraying' | 'leaking' | 'empty';
	/** The part that the water is in, and how far it has come, from 0 to 1. */
	at?: string;
	come: number;
	/** ml a second that leave the hoses, and ml used since it was full. */
	flow: number;
	used: number;
	/** The rear hose's water runs back to the tank. */
	back: boolean;
}

/** One hose as a tube that's never thinner than a line, so that one can follow it from afar. */
class Hose {
	readonly mesh: Mesh<BufferGeometry, ShaderMaterial>;
	readonly #line: Line;

	constructor(line: Line, color: string) {
		this.#line = line;
		const spots = line.points.map(([x, y, z]) => new Vector3(x, y, z).multiplyScalar(0.001));
		const steps = Math.max(8, Math.round(line.long / 9));
		const curve = new CatmullRomCurve3(spots, false, 'centripetal');
		curve.arcLengthDivisions = steps * 3;
		const SIDES = 7;
		const tube = new TubeGeometry(curve, steps, 1, SIDES);
		const count = tube.getAttribute('position').count;
		const [middle, along, wide] = [
			new Float32Array(count * 3),
			new Float32Array(count),
			new Float32Array(count)
		];
		const [at, out] = [tube.getAttribute('position'), tube.getAttribute('normal')];
		for (let k = 0; k < count; k++) {
			middle.set(
				[at.getX(k) - out.getX(k), at.getY(k) - out.getY(k), at.getZ(k) - out.getZ(k)],
				k * 3
			);
			const share = Math.floor(k / (SIDES + 1)) / steps;
			along[k] = share * line.long;
			wide[k] = line.wideAt(along[k]) / 1000;
		}
		tube.setAttribute('position', new BufferAttribute(middle, 3));
		tube.setAttribute('along', new BufferAttribute(along, 1));
		tube.setAttribute('wide', new BufferAttribute(wide, 1));
		tube.deleteAttribute('uv');
		const material = new ShaderMaterial({
			transparent: true,
			uniforms: {
				filled: { value: 0 },
				off: { value: [1e9, 1e9] },
				flow: { value: 0 },
				moved: { value: 0 },
				pixel: { value: 0.001 },
				color: { value: rgb(color) }
			},
			vertexShader: `
				attribute float along, wide;
				uniform float pixel, filled;
				varying float a;
				varying vec3 n;
				void main() {
					a = along;
					n = normalMatrix * normal;
					vec4 eye = modelViewMatrix * vec4(position, 1.0);
					float least = pixel * -eye.z * (along < filled ? 2.2 : 1.1);
					gl_Position = projectionMatrix * modelViewMatrix * vec4(position + normal * max(wide, least), 1.0);
				}`,
			fragmentShader: `
				uniform float filled, flow, moved;
				uniform vec2 off;
				uniform vec3 color;
				varying float a;
				varying vec3 n;
				void main() {
					if (a > off.x && a < off.y) discard;
					float light = 0.6 + 0.4 * abs(normalize(n).z);
					if (a > filled) {
						gl_FragColor = vec4(vec3(0.62, 0.68, 0.76) * light, 0.42);
					} else {
						float front = smoothstep(filled - 60.0, filled, a) * step(0.5, flow);
						float stripe = pow(0.5 + 0.5 * sin(6.2832 * (a - moved) / 110.0), 8.0) * step(0.5, flow);
						gl_FragColor = vec4(mix(color * light, vec3(1.0), clamp(0.75 * front + 0.45 * stripe, 0.0, 0.85)), 1.0);
					}
					#include <colorspace_fragment>
				}`
		});
		this.mesh = new Mesh(tube, material);
		this.mesh.frustumCulled = false;
	}
	draw(seconds: number, pixel: number) {
		const { uniforms } = this.mesh.material;
		const { filled, flow, off } = this.#line;
		uniforms.filled.value = filled;
		uniforms.flow.value = Math.abs(flow);
		uniforms.pixel.value = pixel;
		uniforms.off.value = off ? [off.from, off.to] : [1e9, 1e9];
		// As fast as the water, by the hose's width in the middle of the way.
		const wide = this.#line.points[this.#line.points.length >> 1][3];
		uniforms.moved.value =
			(uniforms.moved.value + (seconds * flow * 1000) / (Math.PI * wide * wide)) % 110;
	}
	dispose() {
		this.mesh.geometry.dispose();
		this.mesh.material.dispose();
	}
}

/** The glass once more, faint, since one sees nothing of it in a car that one sees through. */
function pane({ x, z, step, n: [nx, nz], y }: Glass) {
	const at = new Float32Array(nx * nz * 3);
	y.forEach((high, k) =>
		at.set(
			[x + (k % nx) * step, high - 2, z + Math.floor(k / nx) * step].map((v) => v / 1000),
			k * 3
		)
	);
	const index: number[] = [];
	for (let k = 0; k < nx * (nz - 1); k++) {
		const [a, b, c, d] = [k, k + 1, k + nx, k + nx + 1];
		if (k % nx < nx - 1 && [a, b, c, d].every((one) => y[one] >= 0)) index.push(a, c, b, b, c, d);
	}
	const mesh = new Mesh(
		new BufferGeometry().setAttribute('position', new BufferAttribute(at, 3)).setIndex(index),
		new MeshBasicMaterial({
			color: '#9fc4e8',
			transparent: true,
			opacity: 0.24,
			depthWrite: false,
			side: DoubleSide
		})
	);
	mesh.renderOrder = 20;
	return mesh;
}
const UP = new Vector3(0, 1, 0);

/** Where the car's blades are now, on the glass. Each half is drawn as a rod too, or one hardly sees it. */
class Blades {
	readonly #halves: {
		nodes: string[];
		ends: [Vector3, Vector3];
		rest?: Matrix4;
		last?: Swipe['now'];
		rod: Mesh<CylinderGeometry, MeshBasicMaterial>;
	}[];
	constructor(blades: Blade[]) {
		this.#halves = blades.flatMap(({ halves }) =>
			halves.map(({ node, ends }) => ({
				nodes: [node, `look-${node}`],
				ends: ends.map((p) => new Vector3(...p).multiplyScalar(0.001)) as [Vector3, Vector3],
				rod: new Mesh(
					new CylinderGeometry(0.005, 0.005, 1, 8),
					new MeshBasicMaterial({ color: '#c9d3de' })
				)
			}))
		);
	}
	get rods() {
		return this.#halves.map(({ rod }) => rod);
	}
	/** `rests`: they lie where the model has them, so that's what they're compared with later. */
	swipes({ car }: Stage, rests: boolean): Swipe[] {
		const now = new Matrix4();
		return this.#halves.flatMap((half) => {
			if (!half.nodes.some((node) => car?.matrixOf(node, now))) return [];
			if (rests) half.rest = now.clone().invert();
			if (!half.rest) return [];
			const turn = now.multiply(half.rest);
			const [a, b] = half.ends.map((p) => p.clone().applyMatrix4(turn));
			half.rod.position.copy(a).add(b).multiplyScalar(0.5);
			half.rod.scale.y = a.distanceTo(b);
			half.rod.quaternion.setFromUnitVectors(UP, b.clone().sub(a).normalize());
			for (const p of [a, b]) p.multiplyScalar(1000);
			const line: Swipe['now'] = [a.x, a.z, b.x, b.z];
			const before = half.last ?? line;
			half.last = line;
			return [{ before, now: line }];
		});
	}
}

export class WasherView {
	readonly inside = new Group();
	readonly pumps: Record<Side, Washer>;
	readonly spray: Spray;
	readonly #drops = new Drops(8000);
	readonly #jets = new LineSegments(
		new BufferGeometry().setAttribute('position', new BufferAttribute(new Float32Array(6000), 3)),
		new LineBasicMaterial({ color: '#a9d2ff', transparent: true, opacity: 0.75, depthWrite: false })
	);
	readonly #hoses: Hose[];
	/** The glass and the blades. */
	readonly #outside: Mesh<BufferGeometry, MeshBasicMaterial>[];
	readonly #blades: Record<Side, Blades>;
	readonly #pack: WasherPack;
	readonly #stage: Stage;
	/** Heights of all the tank's cubes from the lowest up, in mm, and its ml. */
	readonly #rows: Float32Array;
	readonly #holds: number;
	#side?: Side;
	#held = false;
	#ran = 0;
	#gave = 0;
	#used = 0;
	/** Each wiper's own time in seconds, and until when it goes on. */
	readonly #wipers = { front: { at: 0, until: 0 }, rear: { at: 0, until: 0 } };
	#swept = false;

	/** `ml`: what the tank holds by the project's own test. */
	constructor(stage: Stage, pack: WasherPack, room: Room, ml: number, color: string) {
		this.#stage = stage;
		this.#pack = pack;
		this.#holds = ml;
		const { share } = fill(room);
		this.#rows = Float32Array.from(
			[...room.row].filter((_, k) => share[k] < 2),
			(row) => room.pack.low[1] + (row + 0.5) * room.pack.h
		).sort();
		const only = (rear: boolean) =>
			Object.fromEntries(
				Object.entries(pack.ways).filter(([nozzle]) => nozzle.endsWith('rear') === rear)
			);
		const level = this.level!;
		this.pumps = { front: new Washer(only(false), level), rear: new Washer(only(true), level) };
		this.#hoses = [...this.pumps.front.lines, ...this.pumps.rear.lines].map(
			(line) => new Hose(line, color)
		);
		this.#blades = { front: new Blades(pack.blades.front), rear: new Blades(pack.blades.rear) };
		this.inside.add(...this.#hoses.map(({ mesh }) => mesh));
		this.spray = new Spray([pack.windshield, pack.rear]);
		this.#drops.set({ size: 0.008 });
		this.#jets.frustumCulled = false;
		this.#jets.renderOrder = 30;
		this.#outside = [
			pane(pack.windshield),
			pane(pack.rear),
			...this.#blades.front.rods,
			...this.#blades.rear.rods
		];
		stage.scene.add(this.#drops.points, this.#jets, ...this.#outside);
	}
	/** How much of the tank is full, from 0 to 1. */
	get share() {
		return Math.max(0, 1 - this.#used / this.#holds);
	}
	/** How high the water stands in it, in mm. */
	get level(): number | undefined {
		const at = Math.floor(this.share * (this.#rows.length - 1));
		return this.share > 0 ? this.#rows[at] : undefined;
	}

	/** Starts a pump. It runs until `release`, and at least until it has sprayed a bit. */
	press(side: Side) {
		if (this.#side !== side) {
			this.#ran = 0;
			this.#gave = 0;
		} else if (!this.#held) this.#ran = this.#gave = 0;
		this.#side = side;
		this.#held = true;
		this.#stage.invalidate();
	}
	release() {
		this.#held = false;
	}
	/** Takes parts off, or puts all back. The glass gets dry, and the hoses start empty. */
	take(nodes: readonly string[]) {
		this.#side = undefined;
		this.#held = false;
		for (const pump of [this.pumps.front, this.pumps.rear]) pump.take(nodes, this.level ?? 0);
		this.dry();
	}
	refill() {
		this.#used = 0;
		this.#stage.invalidate();
	}
	dry() {
		this.spray.clear();
		for (const one of Object.values(this.#wipers)) one.at = one.until = 0;
		this.#stage.pose({}, true);
		this.#swept = false;
		this.#stage.invalidate();
	}

	/** Tells whether anything still moves. */
	step(ms: number, time: number): boolean {
		const seconds = ms / 1000;
		const { tall } = this.#stage;
		const { front, rear } = this.pumps;
		if (this.#side) {
			this.#ran += seconds;
			const { mouths } = this.pumps[this.#side];
			if (mouths.length) this.#gave += seconds;
			if (this.#ran > MOST || this.level === undefined || (!this.#held && this.#gave > TAP))
				this.#side = undefined;
		}
		for (const [side, pump] of [
			['front', front],
			['rear', rear]
		] as const) {
			this.#used += pump.step(seconds, this.#side === side, this.level);
			this.spray.emit(pump.mouths, this.#pack.jets, seconds);
			// The car starts the wiper by itself, and it goes on for a few sweeps.
			const wiper = this.#wipers[side];
			if (!pump.mouths.some(({ nozzle }) => nozzle)) continue;
			const round = side === 'front' ? 360 / MOTOR : REAR.sweep;
			if (wiper.until <= wiper.at) wiper.at = -0.5;
			wiper.until = (Math.ceil(Math.max(wiper.at, 0) / round) + 3) * round;
		}
		this.#used = Math.max(0, this.#used);
		this.spray.step(seconds, this.#wipe(seconds));
		this.#drops.take(this.spray.places, this.spray.high, time);
		this.#drops.draw(time, this.#stage.plane, tall);
		const lines = this.#jets.geometry.getAttribute('position') as BufferAttribute;
		this.#jets.geometry.setDrawRange(0, this.spray.streaks(lines.array as Float32Array));
		lines.needsUpdate = true;
		const pixel = (2 * Math.tan((this.#stage.camera.fov * Math.PI) / 360)) / tall;
		for (const hose of this.#hoses) hose.draw(seconds, pixel * Math.min(devicePixelRatio, 2) * 0.6);
		return (
			!!this.#side ||
			this.#swept ||
			this.spray.moving > 0 ||
			[...front.lines, ...rear.lines].some(({ flow }) => flow)
		);
	}
	#wipe(seconds: number): Swipe[][] {
		const goes = (side: Side) => this.#wipers[side].until > this.#wipers[side].at;
		const any = goes('front') || goes('rear');
		if (!any && !this.#swept) {
			this.#blades.front.swipes(this.#stage, true);
			this.#blades.rear.swipes(this.#stage, true);
			return [];
		}
		for (const side of ['front', 'rear'] as const) {
			const wiper = this.#wipers[side];
			if (goes(side)) wiper.at = Math.min(wiper.at + seconds, wiper.until);
		}
		const { front, rear } = this.#wipers;
		const turn = goes('front') && front.at > 0 ? (front.at * MOTOR) % 360 : 0;
		const sweep =
			goes('rear') && rear.at > 0
				? (REAR.most / 2) * (1 - Math.cos((2 * Math.PI * rear.at) / REAR.sweep))
				: 0;
		this.#stage.pose(
			{ ...(turn && { 'wiper-crank-turn': turn }), ...(sweep && { 'rear-wiper-turn': sweep }) },
			true
		);
		this.#swept = any;
		return [
			this.#blades.front.swipes(this.#stage, false),
			this.#blades.rear.swipes(this.#stage, false)
		];
	}
	get told(): Told {
		const side = this.#side;
		const pump = side && this.pumps[side];
		const [front, rear] = [this.pumps.front, this.pumps.rear];
		const mouths = [...front.mouths, ...rear.mouths];
		return {
			side,
			state:
				this.level === undefined
					? 'empty'
					: mouths.some(({ nozzle }) => !nozzle)
						? 'leaking'
						: mouths.length
							? 'spraying'
							: pump
								? 'coming'
								: 'rest',
			at: pump?.reached,
			come: pump?.come ?? 0,
			flow: mouths.reduce((sum, { flow }) => sum + flow, 0),
			used: this.#used,
			back: rear.trunk.flow < -0.3
		};
	}
	dispose() {
		this.#stage.pose({}, true);
		this.#stage.scene.remove(this.#drops.points, this.#jets, ...this.#outside);
		for (const { geometry, material } of this.#outside) {
			geometry.dispose();
			material.dispose();
		}
		this.#jets.geometry.dispose();
		this.#jets.material.dispose();
		this.#drops.dispose();
		for (const hose of this.#hoses) hose.dispose();
	}
}
