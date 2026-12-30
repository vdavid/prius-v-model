/** The road and the land in three.js: squares and stretches that come ahead of the car and go behind it. */
import {
	BufferAttribute,
	BufferGeometry,
	Color,
	CylinderGeometry,
	DoubleSide,
	Group,
	InstancedMesh,
	Matrix4,
	Mesh,
	MeshBasicMaterial,
	MeshLambertMaterial,
	MeshStandardMaterial,
	NoColorSpace,
	PlaneGeometry,
	RepeatWrapping,
	Vector3,
	type Texture
} from 'three';
import type { Game } from '../game';
import { EDGE, forest, height, TILE, type TreeKind, type Yard } from '../land';
import { hash, mix, noise, smooth } from '../random';
import { HALF, hills, type Road } from '../road';
import { TREES, windowPicture, yard } from './plants';
import { box, merge, paint, picture } from './shapes';
import { HAZE } from './sky';

const STRETCH = 80;
const [FAR, BACK] = [460, 90];
/** The land's grid. */
const CELL = 4;
/** What lies beside the road, from its edge out. The last one goes below the land, so that no gap shows. */
const OUT = [
	HALF - 0.12,
	HALF + 0.25,
	HALF + 0.6,
	HALF + 1.1,
	HALF + 1.9,
	HALF + 2.8,
	HALF + 4.2,
	HALF + 6,
	EDGE,
	EDGE + 3
];

/** 12 m of the road from above. Lines by the Swedish rules: 1 m and 2 m of gap at the edge, 3 m and 9 m in the middle. */
const [ACROSS, ALONG] = [64, 72];
function asphalt() {
	const [w, h] = [HALF * 2 * ACROSS, 12 * ALONG];
	return picture(w, h, (context) => {
		context.fillStyle = '#34383d';
		context.fillRect(0, 0, w, h);
		for (let k = 0; k < 26000; k++) {
			const light = 30 + hash(k, 1) * 60;
			context.fillStyle = `rgb(${light} ${light + 3} ${light + 7} / 0.32)`;
			context.fillRect(hash(k, 2) * w, hash(k, 3) * h, 2, 2);
		}
		// Four tracks where wheels have dried and polished it, and a bit of frost between.
		for (const d of [-2.65, -1.05, 1.05, 2.65]) {
			const x = (HALF + d) * ACROSS;
			const track = context.createLinearGradient(x - 34, 0, x + 34, 0);
			track.addColorStop(0, 'rgb(18 20 23 / 0)');
			track.addColorStop(0.5, 'rgb(18 20 23 / 0.6)');
			track.addColorStop(1, 'rgb(18 20 23 / 0)');
			context.fillStyle = track;
			context.fillRect(x - 34, 0, 68, h);
		}
		for (let k = 0; k < 5200; k++) {
			const side = hash(k, 5) < 0.5 ? 0 : 1;
			const x = side ? w - hash(k, 6) ** 3 * 62 : hash(k, 6) ** 3 * 62;
			context.fillStyle = `rgb(160 175 192 / ${0.12 + 0.4 * hash(k, 8)})`;
			context.fillRect(x, hash(k, 7) * h, 2 + hash(k, 9) * 4, 2 + hash(k, 10) * 5);
		}
		for (let k = 0; k < 900; k++) {
			context.fillStyle = `rgb(150 165 182 / ${0.2 * hash(k, 11)})`;
			context.fillRect(w / 2 + (hash(k, 12) - 0.5) * 70, hash(k, 13) * h, 3, 5);
		}
		const line = (d: number, wide: number, from: number, long: number) => {
			context.fillStyle = '#b4bcc3';
			context.fillRect((HALF + d - wide / 2) * ACROSS, from * ALONG, wide * ACROSS, long * ALONG);
		};
		for (let k = 0; k < 4; k++) for (const d of [-3.6, 3.6]) line(d, 0.12, k * 3 + 1, 1);
		line(0, 0.13, 4, 3);
		// Worn.
		for (let k = 0; k < 2600; k++) {
			context.fillStyle = 'rgb(48 52 57 / 0.7)';
			const d = [-3.6, 0, 3.6][k % 3];
			context.fillRect((HALF + d + (hash(k, 14) - 0.5) * 0.16) * ACROSS, hash(k, 15) * h, 2, 2);
		}
	});
}
/** Smooth where wheels run, so that lights mirror there a little. */
function shine() {
	const texture = picture(128, 4, (context) => {
		for (let x = 0; x < 128; x++) {
			const d = Math.abs((x / 127) * HALF * 2 - HALF);
			const track = Math.max(0, 1 - Math.abs(d - 1.05) / 0.5, 1 - Math.abs(d - 2.65) / 0.5);
			const rough = 240 - 60 * track;
			context.fillStyle = `rgb(0 ${rough} 0)`;
			context.fillRect(x, 0, 1, 4);
		}
	});
	texture.colorSpace = NoColorSpace;
	return texture;
}
function grain() {
	const texture = picture(128, 128, (context) => {
		context.fillStyle = '#e4e4e4';
		context.fillRect(0, 0, 128, 128);
		for (let k = 0; k < 2400; k++) {
			const light = 175 + hash(k, 21) * 80;
			context.fillStyle = `rgb(${light} ${light} ${light} / 0.5)`;
			const size = 1 + hash(k, 22) * 3;
			context.fillRect(hash(k, 23) * 128, hash(k, 24) * 128, size, size);
		}
	});
	texture.wrapS = texture.wrapT = RepeatWrapping;
	return texture;
}
const SNOW = new Color('#a9b8ca');
const STUBBLE = new Color('#5a5648');
const MOSS = new Color('#28322d');
const GRAVEL = new Color('#55585c');
const color = new Color();
const scale = new Vector3();

export class World {
	readonly group = new Group();
	readonly #game: Game;
	readonly #tiles = new Map<string, Group>();
	readonly #stretches = new Map<number, Group>();
	readonly #textures: Texture[] = [asphalt(), shine(), grain(), windowPicture()];
	readonly #road: MeshStandardMaterial;
	readonly #ground: MeshLambertMaterial;
	readonly #painted = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
	readonly #sticks = new MeshBasicMaterial({ vertexColors: true });
	readonly #windows: MeshBasicMaterial;
	readonly #trees = new Map<TreeKind, BufferGeometry>();
	readonly #yards = new Map<Yard['kind'], ReturnType<typeof yard>>();
	readonly #stick: BufferGeometry;
	readonly #far = new Mesh(
		new PlaneGeometry(2400, 2400).rotateX(-Math.PI / 2),
		new MeshBasicMaterial({ color: HAZE })
	);

	constructor(game: Game) {
		this.#game = game;
		const [map, rough, grains, windows] = this.#textures;
		map.wrapT = map.wrapS = rough.wrapT = RepeatWrapping;
		map.anisotropy = 16;
		this.#road = new MeshStandardMaterial({
			map,
			roughness: 1,
			roughnessMap: rough,
			envMapIntensity: 0.4
		});
		this.#ground = new MeshLambertMaterial({ vertexColors: true, map: grains });
		this.#windows = new MeshBasicMaterial({ map: windows });
		for (const kind of Object.keys(TREES) as TreeKind[]) this.#trees.set(kind, TREES[kind]());
		for (const kind of ['house', 'barn', 'bales'] as const) this.#yards.set(kind, yard(kind));
		// Orange sticks show the plow where the road is, all winter long.
		this.#stick = merge([
			paint(new CylinderGeometry(0.022, 0.022, 1.5, 6).translate(0, 0.75, 0), '#96451a'),
			box([0.052, 0.1, 0.052], [0, 1.32, 0], '#dfe6ee')
		]);
		this.group.add(this.#far);
		this.step(true);
	}

	/** Makes what's missing: all of it at once, or one piece per frame. */
	step(all = false) {
		const { s, road } = this.#game;
		const nth = Math.floor(s / STRETCH);
		const [from, to] = [nth - Math.ceil(BACK / STRETCH), nth + Math.ceil(FAR / STRETCH)];
		for (const [key, one] of this.#stretches)
			if (key < from || key > to) this.#drop(this.#stretches, key, one);
		let made = 0;
		for (let k = from; k <= to; k++) {
			if (this.#stretches.has(k)) continue;
			this.#stretches.set(k, this.#stretch(road, k));
			if (!all && ++made) break;
		}
		const wanted = new Set<string>();
		for (let along = s - BACK; along < s + FAR; along += TILE / 2) {
			const { x, z } = road.at(along);
			const [i, j] = [Math.floor(x / TILE), Math.floor(z / TILE)];
			for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) wanted.add(`${i + u}|${j + v}`);
		}
		for (const [key, one] of this.#tiles) if (!wanted.has(key)) this.#drop(this.#tiles, key, one);
		for (const key of wanted) {
			if (this.#tiles.has(key)) continue;
			if (!all && made++) break;
			const [i, j] = key.split('|').map(Number);
			this.#tiles.set(key, this.#tile(i, j));
		}
		const here = road.at(s + 150);
		this.#far.position.set(here.x, here.y - 16, here.z);
	}
	#drop<Key>(from: Map<Key, Group>, key: Key, group: Group) {
		from.delete(key);
		group.removeFromParent();
		group.traverse((one) => {
			if (one instanceof InstancedMesh) one.dispose();
			else if (one instanceof Mesh && one.userData.own) one.geometry.dispose();
		});
	}

	/** The snow's color, and what looks through it. */
	#look(x: number, z: number, d: number) {
		const wood = forest(x, z);
		const patch = noise(x, z, 9, 11);
		const rows = 0.5 + 0.5 * Math.sin(x * 1.3 + noise(x, z, 60, 12) * 8);
		color.copy(SNOW).lerp(STUBBLE, (1 - wood) * smooth(0.45, 0.95, 0.6 * patch + 0.4 * rows) * 0.7);
		color.lerp(MOSS, wood * (0.35 + 0.55 * patch));
		// Next to the road it's gray with grit.
		const near = Math.abs(d) - HALF;
		if (near < 2)
			color.lerp(GRAVEL, (1 - smooth(0.1, 1.6, near)) * (0.45 + 0.4 * noise(x, z, 1.7, 13)));
		return color;
	}

	#stretch(road: Road, k: number): Group {
		const group = new Group();
		const start = road.at(k * STRETCH);
		group.position.set(start.x, start.y, start.z);
		const steps = STRETCH / 2;
		const mesh = (across: number[], own: 'road' | 'ground') => {
			const wide = across.length;
			const count = (steps + 1) * wide;
			const at = new Float32Array(count * 3);
			const normal = new Float32Array(count * 3);
			const uv = new Float32Array(count * 2);
			const tint = new Float32Array(count * 3);
			for (let i = 0; i <= steps; i++) {
				const s = k * STRETCH + i * 2;
				const slope = (road.at(s + 1).y - road.at(s - 1).y) / 2;
				for (let j = 0; j < wide; j++) {
					const n = i * wide + j;
					const d = across[j];
					const { x, y, z, heading } = road.place(s, d);
					const far = Math.abs(d);
					const lift = (at: number) => {
						const spot = road.place(s, at);
						return height(road, spot.x, spot.z, { s, d: at });
					};
					let up = y;
					let tilt = 0;
					if (own === 'ground') {
						up = far > EDGE ? hills(x, z) - 0.9 : lift(d) - (far < HALF ? 0.04 : 0);
						if (far <= EDGE) tilt = (lift(d + 0.2) - lift(d - 0.2)) / 0.4;
					}
					at.set([x - start.x, up - start.y, z - start.z], n * 3);
					const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
					const long = Math.hypot(1, slope, tilt);
					normal.set(
						[(-tilt * cos - slope * sin) / long, 1 / long, (tilt * sin - slope * cos) / long],
						n * 3
					);
					if (own === 'road') uv.set([(d + HALF) / (HALF * 2), s / 12], n * 2);
					else {
						uv.set([x / 2.4, z / 2.4], n * 2);
						this.#look(x, z, d).toArray(tint, n * 3);
					}
				}
			}
			const index: number[] = [];
			for (let i = 0; i < steps; i++)
				for (let j = 0; j < wide - 1; j++) {
					const n = i * wide + j;
					index.push(n, n + wide, n + 1, n + 1, n + wide, n + wide + 1);
				}
			const geometry = new BufferGeometry();
			geometry.setAttribute('position', new BufferAttribute(at, 3));
			geometry.setAttribute('normal', new BufferAttribute(normal, 3));
			geometry.setAttribute('uv', new BufferAttribute(uv, 2));
			if (own === 'ground') geometry.setAttribute('color', new BufferAttribute(tint, 3));
			geometry.setIndex(index);
			const made = new Mesh(geometry, own === 'road' ? this.#road : this.#ground);
			made.userData.own = true;
			group.add(made);
		};
		mesh([-HALF, 0, HALF], 'road');
		mesh(OUT, 'ground');
		mesh(OUT.map((d) => -d).reverse(), 'ground');

		const sticks: Matrix4[] = [];
		for (let s = Math.ceil((k * STRETCH) / 40) * 40; s < (k + 1) * STRETCH; s += 40)
			for (const d of [-HALF - 0.75, HALF + 0.75]) {
				const { x, z } = road.place(s, d);
				const lean = (hash(s, d, 60) - 0.5) * 0.16;
				sticks.push(
					new Matrix4()
						.makeRotationZ(lean)
						.setPosition(x - start.x, height(road, x, z, { s, d }) - start.y - 0.05, z - start.z)
				);
			}
		group.add(this.#many(this.#stick, this.#sticks, sticks));
		this.group.add(group);
		return group;
	}
	#many(
		geometry: BufferGeometry,
		material: MeshBasicMaterial | MeshLambertMaterial,
		places: Matrix4[]
	) {
		const mesh = new InstancedMesh(geometry, material, places.length);
		places.forEach((one, k) => mesh.setMatrixAt(k, one));
		mesh.computeBoundingSphere();
		return mesh;
	}

	#tile(i: number, j: number): Group {
		const { road } = this.#game;
		const group = new Group();
		const [x0, z0] = [i * TILE, j * TILE];
		group.position.set(x0, 0, z0);
		const n = TILE / CELL + 1;
		const at = new Float32Array(n * n * 3);
		const normal = new Float32Array(n * n * 3);
		const uv = new Float32Array(n * n * 2);
		const tint = new Float32Array(n * n * 3);
		for (let v = 0; v < n; v++)
			for (let u = 0; u < n; u++) {
				const k = v * n + u;
				const [x, z] = [x0 + u * CELL, z0 + v * CELL];
				const { d } = road.find(x, z);
				const far = Math.abs(d);
				const up = hills(x, z);
				// The stretches have their own ground, so this one stays below it.
				at.set(
					[u * CELL, up - (far < EDGE + 1 ? mix(2.4, 0.5, smooth(5, EDGE + 1, far)) : 0), v * CELL],
					k * 3
				);
				const [a, b] = [
					(hills(x + 1, z) - hills(x - 1, z)) / 2,
					(hills(x, z + 1) - hills(x, z - 1)) / 2
				];
				const long = Math.hypot(a, 1, b);
				normal.set([-a / long, 1 / long, -b / long], k * 3);
				uv.set([x / 2.4, z / 2.4], k * 2);
				this.#look(x, z, Math.max(far, 9)).toArray(tint, k * 3);
			}
		const index: number[] = [];
		for (let v = 0; v < n - 1; v++)
			for (let u = 0; u < n - 1; u++) {
				const k = v * n + u;
				index.push(k, k + n, k + 1, k + 1, k + n, k + n + 1);
			}
		const geometry = new BufferGeometry();
		geometry.setAttribute('position', new BufferAttribute(at, 3));
		geometry.setAttribute('normal', new BufferAttribute(normal, 3));
		geometry.setAttribute('uv', new BufferAttribute(uv, 2));
		geometry.setAttribute('color', new BufferAttribute(tint, 3));
		geometry.setIndex(index);
		const ground = new Mesh(geometry, this.#ground);
		ground.userData.own = true;
		group.add(ground);

		const { trees, yards } = this.#game.plot(i, j);
		for (const [kind, shape] of this.#trees) {
			const all = trees.filter((one) => one.kind === kind);
			if (!all.length) continue;
			const places = all.map(({ x, y, z, size, turn }) =>
				new Matrix4()
					.makeRotationY(turn)
					.scale(scale.setScalar(size))
					.setPosition(x - x0, y, z - z0)
			);
			group.add(this.#many(shape, this.#painted, places));
		}
		for (const { kind, x, y, z, turn } of yards) {
			const { solid, lit } = this.#yards.get(kind)!;
			const home = new Group();
			home.add(new Mesh(solid, this.#painted));
			if (lit) home.add(new Mesh(lit, this.#windows));
			home.position.set(x - x0, y, z - z0);
			home.rotation.y = turn;
			group.add(home);
		}
		this.group.add(group);
		return group;
	}

	dispose() {
		for (const [key, one] of this.#tiles) this.#drop(this.#tiles, key, one);
		for (const [key, one] of this.#stretches) this.#drop(this.#stretches, key, one);
		for (const one of this.#textures) one.dispose();
		for (const one of [
			this.#road,
			this.#ground,
			this.#painted,
			this.#sticks,
			this.#windows,
			this.#far.material
		])
			one.dispose();
		for (const one of this.#trees.values()) one.dispose();
		for (const { solid, lit } of this.#yards.values()) {
			solid.dispose();
			lit?.dispose();
		}
		this.#stick.dispose();
		this.#far.geometry.dispose();
	}
}
