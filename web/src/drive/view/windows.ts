/**
 * The windshield and the rear window as they get dirty, and the washers' jets. Each window has a thin layer right on its glass, with one small picture of
 * how dirty and wet each centimeter is (`washing/pane.ts`). Drops and streaks are drawn from that by the shader, so there's no drop of its own anywhere.
 */
import {
	BufferAttribute,
	BufferGeometry,
	Color,
	DataTexture,
	DoubleSide,
	Group,
	LinearFilter,
	LineSegments,
	Mesh,
	RepeatWrapping,
	RGBAFormat,
	ShaderMaterial,
	type Object3D
} from 'three';
import type { Car } from '../../car/car';
import { Blades, turnOf, type Side } from '../../washing/blades';
import type { Arc } from '../../washing/arcs';
import { Sweeper } from '../../washing/sweep';
import { SIDES, Wash } from '../../washing/wash';
import type { Glass, WasherPack } from '../../washing/washers';
import type { Game } from '../game';
import { random } from '../random';
import { weatherOf } from '../weather';

/** So many steps of a wiper's round are looked at to learn where it goes. */
const STEPS = 90;
/** Every so many places of the glass has a corner of the layer. */
const COARSE = 2;
/** How far it lies off the glass, in meters. */
const OFF = 0.002;
/** How much a filthy place hides: from the seat it's only a veil, since one has to see the road, and from outside it's all gray. */
const HIDES = { seat: 0.34, mirror: 0.5, outside: 0.72 };

/** A tile with drops: how wet it has to be for each to be there, and which way its surface leans. The last number is grain. */
function drops() {
	const SIZE = 256;
	const next = random(31);
	const data = new Uint8Array(SIZE * SIZE * 4);
	for (let k = 0; k < SIZE * SIZE; k++) data.set([255, 128, 128, 90 + 165 * next()], k * 4);
	for (let n = 0; n < 420; n++) {
		const [cx, cy, wide] = [next() * SIZE, next() * SIZE, 1.4 + 4.2 * next() ** 3];
		const from = 20 + 215 * next();
		const reach = Math.ceil(wide * 1.3);
		for (let y = -reach; y <= reach; y++)
			for (let x = -reach; x <= reach; x++) {
				const far = Math.hypot(x, y * (0.8 + 0.2 * Math.sin(n))) / wide;
				if (far > 1) continue;
				const k = (((cy + y) & 255) * SIZE + ((cx + x) & 255)) * 4;
				data[k] = from;
				data[k + 1] = 128 + (x / wide) * 120;
				data[k + 2] = 128 + (y / wide) * 120;
			}
	}
	const tile = new DataTexture(data, SIZE, SIZE, RGBAFormat);
	tile.wrapS = tile.wrapT = RepeatWrapping;
	tile.magFilter = tile.minFilter = LinearFilter;
	tile.needsUpdate = true;
	return tile;
}

/** The glass once more, slightly outside of it. Its edges reach over the glass' own, and the picture's last number cuts them off. */
function layer({ x: x0, z: z0, step, n: [nx, nz], y }: Glass) {
	const [wide, long] = [Math.ceil((nx - 1) / COARSE) + 1, Math.ceil((nz - 1) / COARSE) + 1];
	const at = (i: number, j: number) => {
		for (let far = 0; far < 5; far++)
			for (const [a, b] of [
				[far, 0],
				[-far, 0],
				[0, far],
				[0, -far],
				[far, far],
				[-far, far],
				[far, -far],
				[-far, -far]
			]) {
				const [u, v] = [i + a, j + b];
				if (u < 0 || v < 0 || u >= nx || v >= nz) continue;
				const high = y[u + nx * v];
				if (high >= 0) return high;
			}
		return -1;
	};
	const position: number[] = [];
	const uv: number[] = [];
	const there: boolean[] = [];
	for (let j = 0; j < long; j++)
		for (let i = 0; i < wide; i++) {
			const [u, v] = [Math.min(i * COARSE, nx - 1), Math.min(j * COARSE, nz - 1)];
			const high = at(u, v);
			there.push(high >= 0);
			position.push((x0 + u * step) / 1000, high / 1000 + OFF, (z0 + v * step) / 1000);
			uv.push((u + 0.5) / nx, (v + 0.5) / nz);
		}
	const index: number[] = [];
	for (let j = 0; j + 1 < long; j++)
		for (let i = 0; i + 1 < wide; i++) {
			const k = i + wide * j;
			const four = [k, k + 1, k + wide, k + wide + 1];
			if (!four.every((one) => there[one])) continue;
			index.push(four[0], four[2], four[1], four[1], four[2], four[3]);
		}
	const geometry = new BufferGeometry();
	geometry.setAttribute('position', new BufferAttribute(new Float32Array(position), 3));
	geometry.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
	geometry.setIndex(index);
	return geometry;
}

/** One side's jets: short dashes that fly along their arcs, all of it worked out by the graphics chip. */
function jets(arcs: readonly Arc[]) {
	const EACH = 5;
	const count = arcs.length * EACH * 2;
	const [from, speed, when] = [
		new Float32Array(count * 3),
		new Float32Array(count * 3),
		new Float32Array(count * 3)
	];
	const next = random(5);
	let k = 0;
	for (const arc of arcs)
		for (let n = 0; n < EACH; n++) {
			const phase = (n + next()) / EACH;
			for (const end of [0, 1]) {
				from.set(arc.from, k * 3);
				speed.set(arc.speed, k * 3);
				when.set([arc.lasts, phase, end], k * 3);
				k++;
			}
		}
	const geometry = new BufferGeometry();
	geometry.setAttribute('position', new BufferAttribute(from, 3));
	geometry.setAttribute('speed', new BufferAttribute(speed, 3));
	geometry.setAttribute('when', new BufferAttribute(when, 3));
	const lines = new LineSegments(
		geometry,
		new ShaderMaterial({
			transparent: true,
			depthWrite: false,
			uniforms: { time: { value: 0 }, light: { value: new Color() } },
			vertexShader: `attribute vec3 speed, when; uniform float time; varying float seen;
				void main() {
					float t = fract(when.y + time / when.x * 0.8) * when.x;
					t = min(t + when.z * 0.012, when.x);
					vec3 at = position + speed * t;
					at.y -= 4.905 * t * t;
					seen = 0.85 - 0.5 * t / when.x;
					gl_Position = projectionMatrix * modelViewMatrix * vec4(at, 1.0);
				}`,
			fragmentShader: `uniform vec3 light; varying float seen;
				void main() {
					gl_FragColor = vec4(light, seen);
					#include <tonemapping_fragment>
					#include <colorspace_fragment>
				}`
		})
	);
	lines.frustumCulled = false;
	lines.renderOrder = 26;
	return lines;
}

export class Windows {
	readonly wash: Wash;
	readonly #group = new Group();
	readonly #tile = drops();
	readonly #light = { value: new Color() };
	/** Whether a slow device gets it without drops. */
	#simple = false;
	readonly #panes: Record<Side, { mesh: Mesh<BufferGeometry, ShaderMaterial>; map: DataTexture }>;
	readonly #jets: Partial<Record<Side, LineSegments<BufferGeometry, ShaderMaterial>>> = {};
	#time = 0;

	constructor(pack: WasherPack) {
		this.wash = new Wash(pack, random(12));
		const make = (side: Side) => {
			const { glass, pixels } = this.wash.panes[side];
			const map = new DataTexture(pixels, ...glass.n, RGBAFormat);
			map.magFilter = map.minFilter = LinearFilter;
			map.needsUpdate = true;
			const [wide, long] = glass.n.map((n) => (n * glass.step) / 1000);
			const mesh = new Mesh(
				layer(glass),
				new ShaderMaterial({
					transparent: true,
					depthWrite: false,
					side: DoubleSide,
					uniforms: {
						map: { value: map },
						tile: { value: this.#tile },
						// How long the glass is along its slope, roughly, so that drops stay round.
						size: { value: [wide, long * (side === 'front' ? 1.12 : 1.5)] },
						hides: { value: HIDES.outside },
						simple: { value: 0 },
						light: this.#light
					},
					vertexShader: `varying vec2 at;
						void main() {
							at = uv;
							gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
						}`,
					fragmentShader: `varying vec2 at;
						uniform sampler2D map, tile;
						uniform vec2 size;
						uniform float hides, simple;
						uniform vec3 light;
						void main() {
							vec4 has = texture2D(map, at);
							vec2 spot = at * size;
							float grain = texture2D(tile, spot * vec2(2.4, 1.1)).a * texture2D(tile, spot * vec2(0.9, 0.3)).a;
							float film = has.r * (0.82 + 0.3 * grain);
							vec3 color = light * vec3(0.93, 0.95, 1.0);
							float solid = film * hides;
							if (simple < 0.5 && has.g > 0.01) {
								vec4 drop = texture2D(tile, spot * 3.6);
								float there = smoothstep(0.0, 0.08, has.g * 1.15 - drop.r) * step(drop.r, 0.97);
								float leans = (drop.g - 0.5) * 0.5 - (drop.b - 0.5) * 1.3;
								color = mix(color, light * (0.8 + 1.1 * leans), there);
								solid = mix(solid, 0.1 + 0.42 * abs(leans), there);
							}
							float runs = has.b * (0.35 + 0.65 * texture2D(tile, spot * vec2(4.0, 0.35)).a);
							color = mix(color, light * vec3(0.95, 1.15, 1.4), runs * 0.8);
							solid = mix(solid, 0.22, clamp(runs, 0.0, 1.0));
							gl_FragColor = vec4(color, solid * smoothstep(0.5, 1.0, has.a));
							if (gl_FragColor.a < 0.004) discard;
							#include <tonemapping_fragment>
							#include <colorspace_fragment>
						}`
				})
			);
			mesh.renderOrder = 25;
			this.#group.add(mesh);
			return { mesh, map };
		};
		this.#panes = { front: make('front'), rear: make('rear') };
	}
	/** Learns from the car's own joints where its wipers go, and gets onto it. `hold` lets the page breathe in between. */
	async mount(car: Car, pack: WasherPack, hold: () => Promise<void>) {
		for (const side of SIDES) {
			const blades = new Blades(pack.blades[side]);
			const sweeper = new Sweeper(this.wash.panes[side].glass);
			car.setJoints({});
			blades.swipes(car, true);
			for (let k = 1; k <= STEPS; k++) {
				car.setJoints(turnOf(side, k / STEPS));
				sweeper.add(blades.swipes(car, false), k / STEPS);
				if (k % 6 === 0) await hold();
			}
			this.wash.panes[side].setSweep(sweeper.sweep);
		}
		car.group.add(this.#group);
	}
	/** Off, to see what they cost. */
	set visible(on: boolean) {
		this.#group.visible = on;
	}
	/** What the sky throws on them. */
	set light(color: Color) {
		this.#light.value.copy(color);
	}
	step(dt: number, game: Game) {
		this.#time += dt;
		this.wash.step(dt, weatherOf(game));
	}
	/** For the car. */
	get joints() {
		const { front, rear } = this.wash.wipers;
		return { ...turnOf('front', front.at), ...turnOf('rear', rear.at) };
	}
	/** Whether the pump runs, and how fast the blades go. */
	get heard(): [pumps: boolean, wipes: number] {
		const { pumping, share, wipers } = this.wash;
		const fast = ({ at }: { at: number }) => Math.abs(Math.sin(2 * Math.PI * at));
		return [!!pumping && share > 0, Math.min(fast(wipers.front) + 0.4 * fast(wipers.rear), 1)];
	}
	/** `sits`: one looks from the driver's seat. `simple`: the device can't keep up. */
	show(sits: boolean, simple: boolean) {
		const { wash } = this;
		if (simple !== this.#simple) {
			this.#simple = simple;
			wash.often = simple ? 0.5 : 0.2;
			for (const side of SIDES)
				this.#panes[side].mesh.material.uniforms.simple.value = Number(simple);
		}
		for (const side of SIDES) {
			const one = this.#panes[side];
			one.mesh.material.uniforms.hides.value = !sits
				? HIDES.outside
				: side === 'front'
					? HIDES.seat
					: HIDES.mirror;
			if (wash.panes[side].draw()) one.map.needsUpdate = true;
			const sprays = wash.sprays === side;
			const lines = this.#jets[side];
			if (lines) {
				lines.visible = sprays;
				lines.material.uniforms.time.value = this.#time;
			} else if (sprays && wash.arcs(side).length) {
				const made = (this.#jets[side] = jets(wash.arcs(side)));
				made.material.uniforms.light = this.#light;
				this.#group.add(made);
			}
		}
	}
	dispose() {
		this.#group.removeFromParent();
		this.#tile.dispose();
		const all: Object3D[] = [...this.#group.children];
		for (const one of all as Mesh<BufferGeometry, ShaderMaterial>[]) {
			one.geometry.dispose();
			one.material.dispose();
		}
		for (const side of SIDES) this.#panes[side].map.dispose();
	}
}
