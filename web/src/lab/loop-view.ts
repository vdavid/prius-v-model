/** Draws one loop: its fluid or air as it fills, runs, and leaves by a hole, and the jet that falls to the ground. */
import {
	BufferAttribute,
	BufferGeometry,
	CircleGeometry,
	DoubleSide,
	Group,
	Mesh,
	MeshBasicMaterial,
	Points,
	PointsMaterial,
	ShaderMaterial
} from 'three';
import { fill, gap, pull, pullable, room, SLICES, surface, type Leak, type Room } from './loop';
import type { Loop } from './loops';
import { rgb } from './stage';
import type { LoopPack } from './types';

const DROPS = 1400;
/** How deep a puddle stands on the ground, in meters. */
const PUDDLE = 0.002;
/** Seconds that filling takes in the picture. */
const FILLS = 7;

export class LoopView {
	readonly group = new Group();
	readonly room: Room;
	readonly parts: ReturnType<typeof pullable>;
	/** What it gets to, in its order: `[name, how much is full by then]`. */
	readonly order: [string, number][];
	readonly #loop: Loop;
	readonly #fill: ReturnType<typeof fill>;
	readonly #owner: Uint32Array;
	readonly #body: Mesh<BufferGeometry, ShaderMaterial>;
	readonly #jet: Points<BufferGeometry, PointsMaterial>;
	/** For the car's own picture, since it lies below it. */
	readonly puddle: Mesh<CircleGeometry, MeshBasicMaterial>;
	readonly #falls: { from: number; since: number }[] = [];
	#mover = 1;
	#next = 0;
	#owed = 0;
	leak?: Leak;
	air?: ReturnType<typeof gap>;
	/** How full it is, from 0 to 1, and for how long the hose has been off, in seconds. */
	run = 0;
	time = 0;
	/** It stands at `run`, and somebody else moves that. */
	still = false;

	constructor(loop: Loop, pack: LoopPack, runs: Uint32Array) {
		this.#loop = loop;
		this.room = room(pack, runs);
		this.#fill = fill(this.room);
		const { share } = this.#fill;
		this.order = pack.places
			.map(({ name, cube }) => [name, share[cube]] as [string, number])
			.filter(([, at]) => at < 2)
			.sort((a, b) => a[1] - b[1]);
		if (loop.mover === 'first') this.#mover = 0;
		else if (loop.mover instanceof RegExp) {
			const { mover } = loop;
			let count = 0;
			let sum = 0;
			this.room.part.forEach((id, k) => {
				if (share[k] >= 2 || !mover.test(pack.parts[id])) return;
				sum += share[k];
				count++;
			});
			this.#mover = count ? sum / count : 1;
		}
		this.parts = pullable(this.room, loop.off);

		const { points, index, owner } = surface(this.room);
		this.#owner = owner;
		const geometry = new BufferGeometry();
		geometry.setAttribute('position', new BufferAttribute(points, 3));
		for (const name of ['share', 'away', 'gone', 'strange'])
			geometry.setAttribute(name, new BufferAttribute(new Float32Array(owner.length), 1));
		geometry.setIndex(new BufferAttribute(index, 1));
		geometry.computeVertexNormals();
		const material = new ShaderMaterial({
			side: DoubleSide,
			transparent: !!loop.gas,
			uniforms: {
				run: { value: 0 },
				edge: { value: 0.02 },
				clock: { value: 0 },
				time: { value: -1 },
				color: { value: rgb(loop.color) },
				hole: { value: rgb('#ff9a4d') },
				alpha: { value: loop.gas ? 0.72 : 1 },
				moving: { value: +pack.pumped }
			},
			vertexShader: `
				attribute float share, away, gone, strange;
				varying float s, a, g, o;
				varying vec3 n;
				void main() {
					s = share; a = away; g = gone; o = strange;
					n = normalMatrix * normal;
					gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
				}`,
			fragmentShader: `
				uniform float run, edge, clock, time, alpha, moving;
				uniform vec3 color, hole;
				varying float s, a, g, o;
				varying vec3 n;
				void main() {
					if (s > run || g < time) discard;
					float full = step(1.0, run);
					float front = smoothstep(run - edge, run, s) * (1.0 - full);
					float stripe = moving * full * step(time, -0.5) * pow(0.5 + 0.5 * sin(6.2832 * (a / 0.16 - clock * 0.9)), 6.0);
					vec3 m = normalize(n);
					float light = 0.42 + 0.62 * abs(m.y * 0.55 + m.z * 0.75);
					vec3 base = mix(color, hole, step(0.5, o)) * light;
					gl_FragColor = vec4(mix(base, vec3(1.0), clamp(0.8 * front + 0.5 * stripe, 0.0, 0.9)), alpha);
					#include <colorspace_fragment>
				}`
		});
		this.#body = new Mesh(geometry, material);
		this.#body.frustumCulled = false;
		const jet = new BufferGeometry();
		jet.setAttribute('position', new BufferAttribute(new Float32Array(DROPS * 3), 3));
		this.#jet = new Points(jet, new PointsMaterial({ color: loop.color, size: 0.013 }));
		this.#jet.frustumCulled = false;
		this.puddle = new Mesh(
			new CircleGeometry(1, 64),
			new MeshBasicMaterial({
				color: loop.color,
				transparent: true,
				opacity: 0.4,
				depthWrite: false
			})
		);
		this.puddle.rotation.x = -Math.PI / 2;
		this.group.add(this.#body, this.#jet);
		this.#each('away', this.#fill.away);
		this.take();
	}

	#each(name: 'share' | 'away' | 'gone' | 'strange', from: ArrayLike<number>) {
		const attribute = this.#body.geometry.getAttribute(name) as BufferAttribute;
		const array = attribute.array as Float32Array;
		this.#owner.forEach((k, at) => (array[at] = Math.min(from[k], 1e9)));
		attribute.needsUpdate = true;
	}
	/** Takes a part off, or puts all back and fills it anew. */
	take(part?: number) {
		this.leak = this.air = undefined;
		this.time = this.run = 0;
		const { share, away } = this.#fill;
		const { length } = share;
		if (part !== undefined && this.#loop.gas)
			this.air = gap(this.room, new Set([part]), this.#fill, this.#mover);
		else if (part !== undefined) {
			this.leak = pull(this.room, new Set([part]));
			this.run = 1;
		}
		this.#each('share', this.air?.share ?? share);
		this.#each('away', this.air?.away ?? away);
		this.#each('strange', this.air?.strange ?? new Uint8Array(length));
		this.#each('gone', this.leak?.gone ?? new Float32Array(length).fill(1e9));
		const drops = this.#jet.geometry.getAttribute('position');
		(drops.array as Float32Array).fill(-9);
		drops.needsUpdate = true;
		this.#falls.length = 0;
		this.puddle.visible = false;
	}
	/** Liters that ran out by now. */
	get leaked() {
		if (!this.leak) return 0;
		const { out, seconds } = this.leak;
		const at = Math.min(this.time / seconds, 1) * SLICES;
		const k = Math.min(Math.floor(at), SLICES - 1);
		return out[k] + (out[k + 1] - out[k]) * (at - k);
	}
	/** Places that get no air now. */
	get without() {
		const { air } = this;
		return air
			? this.room.pack.places.filter(({ cube }) => air.share[cube] >= 2).map(({ name }) => name)
			: [];
	}

	/** `scale`: liters by the test for each liter of cubes. `false` once nothing moves any more. */
	step(ms: number, clock: number, scale: number): boolean {
		const { uniforms } = this.#body.material;
		const { leak } = this;
		const seconds = ms / 1000;
		if (!this.still) this.run = Math.min(1, this.run + seconds / FILLS);
		if (leak) this.time += seconds;
		uniforms.run.value = this.run === 1 ? 1.5 : this.run;
		uniforms.edge.value = this.still ? 0.002 : 0.02;
		uniforms.clock.value = clock / 1000;
		uniforms.time.value = leak ? this.time : -1;
		if (!leak) return !this.still;

		const drops = this.#jet.geometry.getAttribute('position');
		const array = drops.array as Float32Array;
		const running = this.time < leak.seconds;
		// More of them where more comes out.
		if (running) this.#owed += seconds * 700 * Math.max(0.25, 1 - this.time / leak.seconds);
		const aside = () => (Math.random() - 0.5) * 0.018;
		for (; this.#owed >= 1; this.#owed--) {
			const k = this.#next++ % DROPS;
			const [x, y, z] = leak.at[Math.random() < 0.7 ? 0 : k % leak.at.length];
			array.set([x / 1000 + aside(), y / 1000, z / 1000 + aside()], k * 3);
			this.#falls[k] = { from: y / 1000, since: this.time - Math.random() * seconds };
		}
		this.#falls.forEach(({ from, since }, k) => {
			const y = from - 4.905 * (this.time - since) ** 2;
			array[k * 3 + 1] = y > 0 ? y : -9;
		});
		drops.needsUpdate = true;
		const liters = this.leaked * scale;
		const [x, , z] = leak.at[0];
		this.puddle.visible = liters > 0.002;
		this.puddle.position.set(x / 1000, 0.002, z / 1000);
		this.puddle.scale.setScalar(Math.sqrt(liters / 1000 / PUDDLE / Math.PI) || 0.001);
		return this.time < leak.seconds + 1;
	}
	dispose() {
		for (const one of [this.#body, this.#jet, this.puddle]) {
			one.geometry.dispose();
			one.material.dispose();
		}
	}
}
