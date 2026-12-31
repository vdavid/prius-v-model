/** The airbags as they open, in the car. How the cloth moves was worked out before (blender/airbags-open.mjs). This plays it, and adds some powder. */
import * as THREE from 'three';
import { cloth, flaps, read, TEARS, weave } from '../../../../blender/airbag-cloth.mjs';
import type { Car } from '../../car/car';
import type { Bag } from '../airbags';
import { clamp } from '../random';

/** Where the powder comes out, in the car, on the left. */
const DUST: Record<string, [number, number, number]> = {
	driver: [0.37, 1.05, 0.32],
	passenger: [-0.4, 1.16, 0.8],
	knee: [0.3, 0.73, 0.62],
	side: [0.62, 0.9, 0.04],
	curtain: [0.56, 1.32, -0.3]
};
const BALLS = 5;
/** What turns with the steering wheel. */
const TURNS = 'wheel-airbag';

interface One {
	id: Bag;
	spark: number;
	bag: ReturnType<typeof cloth>;
	cover?: ReturnType<typeof flaps>;
	node?: string;
	dust: THREE.Sprite[];
	place: THREE.Group;
}

export class AirbagsView {
	readonly #car: Car;
	readonly #all: One[] = [];
	readonly #nylon: THREE.MeshStandardMaterial;
	readonly #hole = new THREE.MeshBasicMaterial({ color: '#08090b', side: THREE.DoubleSide });
	readonly #soft: THREE.CanvasTexture;
	/** Where the steering wheel stood when its cover was cut, turned back. */
	readonly #rest = new THREE.Matrix4();
	readonly #now = new THREE.Matrix4();
	#gone = '';

	constructor(car: Car, data: ArrayBuffer) {
		this.#car = car;
		const draw = (width: number, height: number) =>
			Object.assign(document.createElement('canvas'), { width, height });
		this.#nylon = new THREE.MeshStandardMaterial({
			map: weave(THREE, draw),
			roughness: 0.9,
			side: THREE.DoubleSide,
			// Its own cloth lets some light through, so its shade is never black.
			emissive: '#cfd3d8',
			emissiveIntensity: 0.035
		});
		const canvas = draw(64, 64);
		const pen = canvas.getContext('2d')!;
		const round = pen.createRadialGradient(32, 32, 0, 32, 32, 32);
		round.addColorStop(0, 'rgba(255,255,255,.5)');
		round.addColorStop(1, 'rgba(255,255,255,0)');
		pen.fillStyle = round;
		pen.fillRect(0, 0, 64, 64);
		this.#soft = new THREE.CanvasTexture(canvas);

		const bags = read(data);
		car.matrixOf(TURNS, this.#rest);
		this.#rest.invert();
		for (const id of Object.keys(bags)) {
			const beside = !TEARS[id];
			for (const right of beside ? [false, true] : [false]) {
				const place = new THREE.Group();
				const bag = cloth(THREE, bags[id], this.#nylon, { mirrored: right, dark: this.#hole });
				place.add(bag.mesh);
				const node = TEARS[id]?.node;
				const cover = node ? flaps(THREE, car.drawnOf(node), id) : undefined;
				if (cover) place.add(cover.group);
				const dust = Array.from({ length: BALLS }, () => {
					const ball = new THREE.Sprite(
						new THREE.SpriteMaterial({
							map: this.#soft,
							color: '#8d949c',
							transparent: true,
							depthWrite: false
						})
					);
					place.add(ball);
					return ball;
				});
				place.matrixAutoUpdate = false;
				place.visible = false;
				car.group.add(place);
				const { spark } = bags[id];
				this.#all.push({
					id: `${id}${right ? '-right' : ''}` as Bag,
					spark,
					bag,
					cover,
					node,
					dust,
					place
				});
			}
		}
	}

	/** `open`: when each opened, and `time` is now, both in seconds. Folded ones cost nothing. */
	step(open: ReadonlyMap<Bag, number>, time: number, inside: boolean) {
		// The lamp at the roof comes on. Through dark glass, they'd be hard to see without.
		this.#nylon.emissiveIntensity = inside ? 0.035 : 0.45;
		const gone: string[] = [];
		for (const { id, spark, bag, cover, node, dust, place } of this.#all) {
			const at = open.get(id);
			const ms = at === undefined ? 0 : (time - at) * 1000 - spark;
			place.visible = ms > 0;
			if (ms <= 0) continue;
			if (node) gone.push(node);
			if (node === TURNS && this.#car.matrixOf(node, this.#now))
				place.matrix.multiplyMatrices(this.#now, this.#rest);
			bag.set(Math.min(ms, bag.last));
			cover?.set(ms);
			const [x, y, z] = DUST[id.replace('-right', '')];
			const side = id.endsWith('-right') ? -1 : 1;
			const grown = 1 - Math.exp(-ms / 260);
			const thick = 0.26 * clamp(ms / 60, 0, 1) * Math.exp(-ms / 2200);
			dust.forEach((ball, k) => {
				const [u, v, w] = [Math.sin(k * 2.4), Math.cos(k * 1.7), Math.sin(k * 4.1)];
				const far = 0.32 * grown;
				ball.position.set(x * side + u * far, y + v * far * 0.6 + 0.08 * grown, z + w * far);
				ball.scale.setScalar(0.12 + 0.55 * grown);
				ball.material.opacity = thick;
				ball.visible = thick > 0.005;
			});
		}
		const names = gone.join();
		if (names === this.#gone) return;
		this.#gone = names;
		this.#car.setGone(new Set(gone));
	}
	dispose() {
		for (const { bag, cover, dust } of this.#all) {
			bag.free();
			cover?.free();
			for (const { material } of dust) material.dispose();
		}
		this.#nylon.map?.dispose();
		this.#nylon.dispose();
		this.#hole.dispose();
		this.#soft.dispose();
	}
}
