/** What the wheels leave behind: tracks in the snow, black marks on tarmac, and snow that flies up. */
import {
	BufferAttribute,
	BufferGeometry,
	DynamicDrawUsage,
	Mesh,
	MeshBasicMaterial,
	Points,
	ShaderMaterial
} from 'three';
import type { Driving } from '../driving';
import { clamp, mix } from '../random';
import { REAL } from '../real';
import { TUNE } from '../tune';

/** How many pieces of track stay, for all wheels together, and how long one is, in meters. */
const [PIECES, LONG] = [2400, 0.35];
/** Half a tire's width. This car has 205s. */
const WIDE = 0.1;

export class Tracks {
	readonly mesh: Mesh<BufferGeometry, MeshBasicMaterial>;
	readonly #at = new BufferAttribute(new Float32Array(PIECES * 12), 3);
	readonly #color = new BufferAttribute(new Float32Array(PIECES * 16), 4);
	#next = 0;
	#changed: number[] = [];
	/** Each wheel's last two corners, and how strong its track was there. */
	readonly #last: ({ x: number; z: number; ends: number[]; dark: number } | undefined)[] = [];

	constructor() {
		const geometry = new BufferGeometry();
		for (const one of [this.#at, this.#color]) one.setUsage(DynamicDrawUsage);
		geometry.setAttribute('position', this.#at);
		geometry.setAttribute('color', this.#color);
		const index = new Uint32Array(PIECES * 6);
		for (let k = 0; k < PIECES; k++)
			index.set(
				[0, 1, 2, 2, 1, 3].map((n) => k * 4 + n),
				k * 6
			);
		geometry.setIndex(new BufferAttribute(index, 1));
		this.mesh = new Mesh(
			geometry,
			new MeshBasicMaterial({
				vertexColors: true,
				transparent: true,
				depthWrite: false,
				polygonOffset: true,
				polygonOffsetFactor: -3,
				polygonOffsetUnits: -3
			})
		);
		this.mesh.frustumCulled = false;
		this.mesh.renderOrder = 1;
	}
	step({ corners, upright }: Driving) {
		corners.forEach((wheel, k) => {
			const { under, slides, load } = wheel;
			const slid = clamp(slides / 3, 0, 1);
			const dark = under.white > 0.4 ? mix(0.27, 0.6, slid) : slid > 0.15 ? 0.6 * slid : 0;
			if (!load || upright < 0.5 || !dark) {
				this.#last[k] = undefined;
				return;
			}
			const from = this.#last[k];
			const [dx, dz] = from ? [wheel.x - from.x, wheel.z - from.z] : [0, 1];
			const far = Math.hypot(dx, dz);
			if (from && far < LONG) return;
			// A wheel that goes sideways leaves a wider one.
			const wide = (wheel.spare ? REAL.spare.wide / 2 : WIDE) * (1 + 0.5 * slid);
			const [ax, az] = [(dz / far) * wide, (-dx / far) * wide];
			const high = (x: number, z: number) => wheel.y + under.dx * x + under.dz * z + 0.012;
			const ends = [
				wheel.x + ax,
				high(ax, az),
				wheel.z + az,
				wheel.x - ax,
				high(-ax, -az),
				wheel.z - az
			];
			// After a jump, such as a new start, a new track begins.
			if (from && far < 3) {
				const n = this.#next;
				this.#next = (n + 1) % PIECES;
				this.#at.set([...from.ends, ...ends], n * 12);
				const tint = under.white > 0.4 ? [0.028, 0.042, 0.066] : [0.004, 0.004, 0.005];
				const [a, b] = [from.dark, dark].map((one) => [...tint, one]);
				this.#color.set([...a, ...a, ...b, ...b], n * 16);
				this.#changed.push(n);
			}
			this.#last[k] = { x: wheel.x, z: wheel.z, ends, dark };
		});
	}
	/** Sends the new pieces to the graphics chip, and only those. */
	send() {
		if (!this.#changed.length) return;
		for (const one of [this.#at, this.#color]) {
			one.clearUpdateRanges();
			const each = one.itemSize * 4;
			for (const n of this.#changed) one.addUpdateRange(n * each, each);
			one.needsUpdate = true;
		}
		this.#changed = [];
	}
	clear() {
		this.#color.array.fill(0);
		this.#color.clearUpdateRanges();
		this.#color.needsUpdate = true;
		this.#last.length = 0;
		this.#changed = [];
	}
	dispose() {
		this.mesh.geometry.dispose();
		this.mesh.material.dispose();
	}
}

const FLAKES = 420;
/** Puffs of snow behind the wheels. */
export class Spray {
	readonly mesh: Points<BufferGeometry, ShaderMaterial>;
	readonly #at = new BufferAttribute(new Float32Array(FLAKES * 3), 3);
	/** How old each is, from 0 to 1, and how big. */
	readonly #age = new BufferAttribute(new Float32Array(FLAKES * 2).fill(1), 2);
	readonly #speed = new Float32Array(FLAKES * 3);
	readonly #due = [0, 0, 0, 0];
	#next = 0;

	constructor() {
		const geometry = new BufferGeometry();
		for (const one of [this.#at, this.#age]) one.setUsage(DynamicDrawUsage);
		geometry.setAttribute('position', this.#at);
		geometry.setAttribute('age', this.#age);
		this.mesh = new Points(
			geometry,
			new ShaderMaterial({
				transparent: true,
				depthWrite: false,
				uniforms: { sharp: { value: 1 } },
				vertexShader: `attribute vec2 age; uniform float sharp; varying float thick;
					void main() {
						vec4 at = modelViewMatrix * vec4(position, 1.0);
						thick = (1.0 - age.x) * smoothstep(0.0, 0.08, age.x) * smoothstep(0.5, 1.6, -at.z);
						gl_Position = projectionMatrix * at;
						gl_PointSize = thick > 0.0 ? min(sharp * age.y * (0.5 + 1.4 * age.x) / -at.z, 160.0) : 0.0;
					}`,
				fragmentShader: `varying float thick;
					void main() {
						float far = length(gl_PointCoord - 0.5) * 2.0;
						gl_FragColor = vec4(0.42, 0.5, 0.6, (1.0 - far) * (1.0 - far) * thick * 0.75);
						if (gl_FragColor.a < 0.01) discard;
						#include <colorspace_fragment>
					}`
			})
		);
		this.mesh.frustumCulled = false;
		this.mesh.renderOrder = 30;
	}
	/** `sharp`: how many pixels a meter has, one meter away. */
	step(dt: number, car: Driving, sharp: number) {
		this.mesh.material.uniforms.sharp.value = sharp;
		const { corners, heading, speed, drift } = car;
		const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
		const [vx, vz] = [sin * speed + cos * drift, cos * speed - sin * drift];
		const pace = Math.abs(speed);
		corners.forEach(({ x, y, z, load, slides, under }, k) => {
			const much = load
				? under.white * clamp(pace / 25, 0, 1) * mix(0.12, 1, under.loose) +
					under.white * clamp(slides / 5, 0, 1)
				: 0;
			this.#due[k] += Math.min(much, 1.2) * TUNE.spray * dt;
			for (; this.#due[k] >= 1; this.#due[k]--) {
				const n = this.#next;
				this.#next = (n + 1) % FLAKES;
				const any = () => Math.random() - 0.5;
				this.#at.setXYZ(n, x + any() * 0.25, y + 0.06, z + any() * 0.25);
				this.#age.setXY(n, 0, 0.16 + 0.3 * Math.random() * (0.4 + much));
				const lifts = 0.6 + Math.random() * (1 + 1.6 * much);
				this.#speed.set([vx * 0.3 + any() * 1.6, lifts, vz * 0.3 + any() * 1.6], n * 3);
			}
		});
		const [at, age, going] = [this.#at.array, this.#age.array, this.#speed];
		for (let n = 0; n < FLAKES; n++) {
			if (age[n * 2] >= 1) continue;
			age[n * 2] = Math.min(age[n * 2] + dt / 0.85, 1);
			going[n * 3 + 1] -= 3.4 * dt;
			for (const k of [0, 1, 2]) at[n * 3 + k] += going[n * 3 + k] * dt;
		}
		this.#at.needsUpdate = this.#age.needsUpdate = true;
	}
	dispose() {
		this.mesh.geometry.dispose();
		this.mesh.material.dispose();
	}
}
