/** The road and the land in three.js: squares and stretches that come ahead of the car and go behind it. */
import {
	BufferAttribute,
	BufferGeometry,
	Color,
	CylinderGeometry,
	DoubleSide,
	Group,
	InstancedMesh,
	LineBasicMaterial,
	LineSegments,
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
import type { Region } from '../game';
import {
	clearing,
	EDGE,
	forest,
	ground,
	height,
	lane,
	pocket,
	shore,
	siteAt,
	SITES,
	TILE,
	type Yard
} from '../land';
import { hash, mix, noise, smooth } from '../random';
import { HALF, type Road } from '../road';
import { OFFENDED, type Punctures } from '../punctures';
import { cover } from '../surface';
import { icePicture, PORTAL, portal, windowPicture, yard, yule, yuleLights } from './plants';
import { box, merge, paint, picture } from './shapes';
import { HOURS, type HourName } from './sky';
import { glow, pool } from './things';
import type { Forest } from './trees';
import { Wayside } from './wayside';

const STRETCH = 80;
const [FAR, BACK] = [460, 90];
/** And as far back as mirrors show it. */
const MIRRORED = 200;
/** The land's grid. */
const CELL = 4;
/** What lies beside the road, from its edge out, fine where the wheels feel it. The last one goes below the land, so that no gap shows. */
const OUT = [
	HALF - 0.12,
	...[0.12, 0.25, 0.4, 0.6, 0.85, 1.1, 1.4, 1.75, 2.1, 2.6, 3.1, 3.6, 4.2, 4.8, 5.4, 6.4].map(
		(out) => HALF + out
	),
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
/** Across the road, for snow and ice on it. */
const ROAD = Array.from({ length: 33 }, (_, k) => (k / 16 - 1) * HALF);
/** Draws packed snow and ice over the tarmac, where `surface.ts` has them. Their edges are frayed by noise. */
function covered(material: MeshStandardMaterial) {
	material.onBeforeCompile = (shader) => {
		shader.vertexShader = shader.vertexShader
			.replace(
				'#include <common>',
				`#include <common>
				attribute vec4 cover;
				varying vec4 vCover;`
			)
			.replace('#include <begin_vertex>', '#include <begin_vertex>\nvCover = cover;');
		shader.fragmentShader = shader.fragmentShader
			.replace(
				'#include <common>',
				`#include <common>
				varying vec4 vCover;
				float pick(vec2 at) { return fract(sin(dot(mod(at, 289.0), vec2(127.1, 311.7))) * 43758.5453); }
				float rough2(vec2 at) {
					vec2 i = floor(at), f = fract(at);
					f = f * f * (3.0 - 2.0 * f);
					return mix(mix(pick(i), pick(i + vec2(1, 0)), f.x), mix(pick(i + vec2(0, 1)), pick(i + vec2(1, 1)), f.x), f.y);
				}
				float snowy, icy;`
			)
			.replace(
				'#include <map_fragment>',
				`#include <map_fragment>
				float coarse = rough2(vCover.zw * vec2(3.0, 1.3)), fine = rough2(vCover.zw * vec2(17.0, 11.0));
				snowy = smoothstep(0.38, 0.62, vCover.x + 0.34 * (coarse - 0.5) + 0.22 * (fine - 0.5));
				icy = smoothstep(0.35, 0.6, vCover.y + 0.2 * (coarse - 0.5));
				vec3 packed_ = vec3(0.33, 0.4, 0.49) * (0.82 + 0.2 * coarse + 0.14 * fine);
				float crack = smoothstep(0.06, 0.0, abs(rough2(vCover.zw * vec2(1.7, 1.1) + 40.0) - 0.5));
				vec3 glass = mix(vec3(0.1, 0.17, 0.24), vec3(0.3, 0.42, 0.52), 0.55 * coarse + 0.45 * crack);
				diffuseColor.rgb = mix(mix(diffuseColor.rgb, packed_, snowy * 0.94), glass, icy);`
			)
			.replace(
				'#include <roughnessmap_fragment>',
				`#include <roughnessmap_fragment>
				roughnessFactor = mix(mix(roughnessFactor, 1.0, snowy), 0.16 + 0.12 * fine, icy);`
			);
	};
}
const SNOW = new Color('#a9b8ca');
const STUBBLE = new Color('#5a5648');
const MOSS = new Color('#28322d');
const GRAVEL = new Color('#55585c');
const color = new Color();

export class World {
	readonly group = new Group();
	readonly #punctures: Punctures;
	readonly #hour: HourName;
	readonly #tiles = new Map<string, Group>();
	readonly #stretches = new Map<number, Group>();
	readonly #textures: Texture[] = [asphalt(), shine(), grain(), windowPicture(), icePicture()];
	readonly #road: MeshStandardMaterial;
	readonly #ground: MeshLambertMaterial;
	readonly #painted = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
	readonly #sticks = new MeshBasicMaterial({ vertexColors: true });
	readonly #windows: MeshBasicMaterial;
	readonly #forest: Forest;
	/** Lakes and power lines, by number. */
	readonly #sites = new Map<number, Group>();
	/** What only the route has. */
	readonly #wayside?: Wayside;
	readonly #portal = portal();
	readonly #yule = yule();
	readonly #lights = yuleLights();
	readonly #warm = new MeshBasicMaterial({
		color: new Color('#ffcf8a').multiplyScalar(1.6),
		fog: false
	});
	readonly #wire = new LineBasicMaterial({ color: '#0d1015', transparent: true, opacity: 0.75 });
	readonly #ice: MeshStandardMaterial;
	readonly #yards = new Map<Yard['kind'], ReturnType<typeof yard>>();
	readonly #stick: BufferGeometry;
	readonly #far = new Mesh(
		new PlaneGeometry(2400, 2400).rotateX(-Math.PI / 2),
		new MeshBasicMaterial()
	);

	/** With `later`, it's not to be seen yet, and gets made piece by piece, by `step`. */
	constructor(
		readonly region: Region,
		punctures: Punctures,
		forest: Forest,
		hour: HourName = 'evening',
		later = false
	) {
		this.#punctures = punctures;
		this.#hour = hour;
		this.#forest = forest;
		const [map, rough, grains, windows, ice] = this.#textures;
		ice.wrapS = ice.wrapT = RepeatWrapping;
		this.#ice = new MeshStandardMaterial({ map: ice, roughness: 0.34, envMapIntensity: 0.75 });
		map.wrapT = map.wrapS = rough.wrapT = RepeatWrapping;
		map.anisotropy = 16;
		this.#road = new MeshStandardMaterial({
			map,
			roughness: 1,
			roughnessMap: rough,
			envMapIntensity: 0.4
		});
		covered(this.#road);
		this.#ground = new MeshLambertMaterial({ vertexColors: true, map: grains });
		this.#windows = new MeshBasicMaterial({ map: windows });

		for (const kind of ['house', 'barn', 'bales'] as const) this.#yards.set(kind, yard(kind));
		// Orange sticks show the plow where the road is, all winter long.
		this.#stick = merge([
			paint(new CylinderGeometry(0.022, 0.022, 1.5, 6).translate(0, 0.75, 0), '#96451a'),
			box([0.052, 0.1, 0.052], [0, 1.32, 0], '#dfe6ee')
		]);
		if (region.route)
			this.#wayside = new Wayside(region.route, covered, {
				ground: this.#ground,
				windows: this.#windows,
				look: (x, z, out, at) => this.#look(x, z, out + HALF, at)
			});
		this.#far.material.color.set(HOURS[this.#hour].haze);
		this.group.add(this.#far);
		this.group.visible = !later;
		if (!later) this.step(true);
	}
	/** The woods are shared, so only the one that shows has its trees in them. */
	show(shows: boolean) {
		this.group.visible = shows;
		if (!shows) return;
		this.step(true);
		this.#plant();
	}
	#plant() {
		this.#forest.plant(
			[...this.#tiles.keys()].map(
				(key) => this.region.plot(...(key.split('|').map(Number) as [number, number])).trees
			)
		);
	}

	/** Whether mirrors show the road behind the car. */
	mirrored = false;
	/** Makes what's missing: all of it at once, or one piece per frame. */
	step(all = false) {
		const { s, road } = this.region;
		const nth = Math.floor(s / STRETCH);
		// Somebody back there may be in the picture's corner.
		const back = this.mirrored ? MIRRORED : this.#punctures.offended ? OFFENDED : BACK;
		const [from, to] = [nth - Math.ceil(back / STRETCH), nth + Math.ceil(FAR / STRETCH)];
		for (const [key, one] of this.#stretches)
			if (key < from || key > to) this.#drop(this.#stretches, key, one);
		let made = 0;
		for (let k = from; k <= to; k++) {
			if (this.#stretches.has(k)) continue;
			this.#stretches.set(k, this.#stretch(road, k));
			if (!all && ++made) break;
		}
		const site = Math.floor(s / SITES);
		for (const [key, one] of this.#sites)
			if (key < site - 1 || key > site + 1) this.#drop(this.#sites, key, one);
		for (let k = site - 1; k <= site + 1; k++)
			if (!this.#sites.has(k)) this.#sites.set(k, this.#site(road, k));
		const wanted = new Set<string>();
		const around = (x: number, z: number) => {
			const [i, j] = [Math.floor(x / TILE), Math.floor(z / TILE)];
			for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) wanted.add(`${i + u}|${j + v}`);
		};
		for (let along = s - (this.mirrored ? MIRRORED : BACK); along < s + FAR; along += TILE / 2) {
			const { x, z } = road.at(along);
			around(x, z);
		}
		// Side roads, once one can see into them.
		for (const { s: at, x, z, heading, long } of this.region.route?.arms ?? [])
			if (at > s - BACK && at < s + FAR / 2)
				for (let far = TILE; far <= long; far += TILE)
					around(x + Math.sin(heading) * far, z + Math.cos(heading) * far);
		let changed = false;
		for (const [key, one] of this.#tiles)
			if (!wanted.has(key)) {
				this.#drop(this.#tiles, key, one);
				changed = true;
			}
		for (const key of wanted) {
			if (this.#tiles.has(key)) continue;
			if (!all && made++) break;
			const [i, j] = key.split('|').map(Number);
			this.#tiles.set(key, this.#tile(i, j));
			changed = true;
		}
		if (changed && this.group.visible) this.#plant();
		const here = road.at(s + 150);
		this.#far.position.set(here.x, here.y - 16, here.z);
	}
	#drop<Key>(from: Map<Key, Group>, key: Key, group: Group) {
		from.delete(key);
		group.removeFromParent();
		group.traverse((one) => {
			if (one instanceof InstancedMesh) one.dispose();
			else if ((one instanceof Mesh || one instanceof LineSegments) && one.userData.own)
				one.geometry.dispose();
		});
	}

	/** The snow's color, and what looks through it. */
	#look(x: number, z: number, d: number, at: { s: number; d: number }) {
		const open = Math.max(
			lane(this.region.road, at),
			clearing(x, z),
			smooth(1.5, 1.2, shore(this.region.road, at))
		);
		const wood = forest(x, z) * this.region.road.thin(x, z) * (1 - 0.8 * open);
		const patch = noise(x, z, 9, 11);
		const rows = 0.5 + 0.5 * Math.sin(x * 1.3 + noise(x, z, 60, 12) * 8);
		color.copy(SNOW).lerp(STUBBLE, (1 - wood) * smooth(0.45, 0.95, 0.6 * patch + 0.4 * rows) * 0.7);
		color.lerp(MOSS, wood * (0.35 + 0.55 * patch));
		// Next to the road it's gray with grit.
		const near = Math.abs(d) - HALF;
		if (near < 2)
			color.lerp(GRAVEL, (1 - smooth(0.1, 1.6, near)) * (0.45 + 0.4 * noise(x, z, 1.7, 13)));
		// Plowed, and driven on.
		const flat = pocket(this.region.road, at.s, at.d);
		if (flat) color.lerp(GRAVEL, flat * (0.35 + 0.5 * noise(x, z, 2.2, 14)));
		return color;
	}
	#site(road: Road, k: number): Group {
		const group = new Group();
		this.group.add(group);
		const site = siteAt(road, k);
		if (site?.kind === 'lake') {
			// Rings from the middle of the lake to below its shore.
			const middle = 24 + site.wide;
			const [at, uv, index]: number[][] = [[], [], []];
			const [rings, sides] = [8, 48];
			const start = road.place(site.s, middle * site.side);
			group.position.set(start.x, site.level + 0.03, start.z);
			for (let i = 0; i <= rings; i++)
				for (let j = 0; j <= sides; j++) {
					const [far, turn] = [(i / rings) * 1.14, (j / sides) * Math.PI * 2];
					const d = (middle + Math.sin(turn) * far * site.wide) * site.side;
					const { x, z } = road.place(site.s + Math.cos(turn) * far * site.long, d);
					at.push(x - start.x, 0, z - start.z);
					uv.push(x / 38, z / 38);
					if (i === rings || j === sides) continue;
					const n = i * (sides + 1) + j;
					index.push(
						...(site.side > 0
							? [n, n + sides + 1, n + 1, n + 1, n + sides + 1, n + sides + 2]
							: [n, n + 1, n + sides + 1, n + 1, n + sides + 2, n + sides + 1])
					);
				}
			const geometry = new BufferGeometry();
			geometry.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
			geometry.setAttribute(
				'normal',
				new BufferAttribute(
					new Float32Array(at.length).map((_, n) => (n % 3 === 1 ? 1 : 0)),
					3
				)
			);
			geometry.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
			geometry.setIndex(index);
			const ice = new Mesh(geometry, this.#ice);
			ice.userData.own = true;
			group.add(ice);
		} else if (site) {
			// Poles far enough from the road, and wires that sag between them.
			const spots = [-118, -40, 38, 116].map((d) => {
				const { x, z } = road.place(site.s + site.slant * d, d);
				return new Vector3(x, height(road, x, z), z);
			});
			const way = spots[2].clone().sub(spots[1]);
			const turn = Math.atan2(way.x, way.z);
			const start = spots[1];
			group.position.copy(start);
			const at: number[] = [];
			spots.forEach((spot, n) => {
				const pole = new Mesh(this.#portal, this.#painted);
				pole.position.copy(spot).sub(start);
				pole.rotation.y = turn;
				group.add(pole);
				const next = spots[n + 1];
				if (!next) return;
				for (const off of PORTAL.wires) {
					const along = (t: number) => {
						const one = spot.clone().lerp(next, t).sub(start);
						one.y += PORTAL.high - PORTAL.hangs - 2.6 * 4 * t * (1 - t);
						return [one.x + Math.cos(turn) * off, one.y, one.z - Math.sin(turn) * off];
					};
					for (let m = 0; m < 14; m++) at.push(...along(m / 14), ...along((m + 1) / 14));
				}
			});
			const wires = new BufferGeometry();
			wires.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
			const lines = new LineSegments(wires, this.#wire);
			lines.userData.own = true;
			group.add(lines);
		}
		return group;
	}

	#stretch(road: Road, k: number): Group {
		if (this.#wayside) {
			const made = this.#wayside.stretch(k);
			this.#marks(road, k, made);
			this.group.add(made);
			return made;
		}
		const group = new Group();
		const start = road.at(k * STRETCH);
		group.position.set(start.x, start.y, start.z);
		const mesh = (across: number[], own: 'road' | 'ground') => {
			const wide = across.length;
			const long = own === 'road' ? 1 : 2;
			const steps = STRETCH / long;
			const count = (steps + 1) * wide;
			const at = new Float32Array(count * 3);
			const normal = new Float32Array(count * 3);
			const uv = new Float32Array(count * 2);
			const tint = new Float32Array(count * 3);
			const white = new Float32Array(own === 'road' ? count * 4 : 0);
			for (let i = 0; i <= steps; i++) {
				const s = k * STRETCH + i * long;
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
						up =
							far > EDGE ? ground(road, x, z, { s, d }) - 0.9 : lift(d) - (far < HALF ? 0.04 : 0);
						if (far <= EDGE) tilt = (lift(d + 0.2) - lift(d - 0.2)) / 0.4;
					}
					at.set([x - start.x, up - start.y, z - start.z], n * 3);
					const [sin, cos] = [Math.sin(heading), Math.cos(heading)];
					const all = Math.hypot(1, slope, tilt);
					normal.set(
						[(-tilt * cos - slope * sin) / all, 1 / all, (tilt * sin - slope * cos) / all],
						n * 3
					);
					if (own === 'road') {
						uv.set([(d + HALF) / (HALF * 2), s / 12], n * 2);
						const { snow, ice } = cover(road, s, d);
						// It starts over every 36 stretches, so that the shader's numbers stay small.
						white.set([snow, ice, d, s - Math.floor(k / 36) * 36 * STRETCH], n * 4);
					} else {
						uv.set([x / 2.4, z / 2.4], n * 2);
						this.#look(x, z, d, { s, d }).toArray(tint, n * 3);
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
			else geometry.setAttribute('cover', new BufferAttribute(white, 4));
			geometry.setIndex(index);
			const made = new Mesh(geometry, own === 'road' ? this.#road : this.#ground);
			made.userData.own = true;
			group.add(made);
		};
		mesh(ROAD, 'road');
		mesh(OUT, 'ground');
		mesh(OUT.map((d) => -d).reverse(), 'ground');

		this.#marks(road, k, group);
		this.group.add(group);
		return group;
	}
	/** Those along the road's edge, on both sides. */
	#marks(road: Road, k: number, group: Group) {
		const { route } = this.region;
		const start = group.position;
		const sticks: Matrix4[] = [];
		for (let s = Math.ceil((k * STRETCH) / 40) * 40; s < (k + 1) * STRETCH; s += 40)
			for (const side of [-1, 1]) {
				if (route && (s < 20 || s > route.long - 60 || route.rails(s).length)) continue;
				const d = side * (road.half(s) + 0.75);
				const spot = road.place(s, d);
				if (road.deck(s, d, spot.x, spot.z).out < 0.5) continue;
				const { x, z } = road.place(s, d);
				const lean = (hash(s, d, 60) - 0.5) * 0.16;
				sticks.push(
					new Matrix4()
						.makeRotationZ(lean)
						.setPosition(x - start.x, height(road, x, z, { s, d }) - start.y - 0.05, z - start.z)
				);
			}
		if (sticks.length) group.add(this.#many(this.#stick, this.#sticks, sticks));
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

	/** A spruce in the yard with lights on it, as many have until 13 January, and light from the windows on the snow. */
	#feast(): Group {
		const group = new Group();
		group.position.set(6.6, 0, 3.4);
		const lights = new Mesh(this.#lights, this.#warm);
		group.add(new Mesh(this.#yule, this.#painted), lights, glow('#ffc070', 5.5, [0, 1.6, 0], 0.3));
		for (const [x, z] of [
			[-1.7, -1.8],
			[-1.7, -5.1],
			[-11.5, -1.8],
			[-11.5, -5.1]
		]) {
			const light = pool('#ff9a4a', 3.4, 3.4, z, 0.3);
			light.position.x = x;
			light.position.y = 0.12;
			group.add(light);
		}
		return group;
	}
	#tile(i: number, j: number): Group {
		const { road } = this.region;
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
				const place = road.find(x, z);
				const { d } = place;
				const far = Math.abs(d);
				const up = ground(road, x, z, place);
				const wet = shore(road, place) < 2.4;
				// The stretches have their own ground, so this one stays below it.
				const { route } = this.region;
				if (route) {
					// Below all that's paved, and close below what lies beside it.
					const { y: paved, out, island } = road.deck(place.s, d, x, z);
					const near = road.skirt(place.s) > 5 && !island;
					let level = up;
					if (near && out < 12) {
						const own = road.deck(place.s, d).out < out + 0.01;
						const free = smooth(0, 9, out);
						level =
							mix(paved, up, free) -
							(own ? mix(1.6, 0.4, smooth(4, 12, out)) : mix(0.35, 0.05, free));
					} else if (island) level = paved - 2;
					const sunk = route.sunk(place.s, d);
					at.set([u * CELL, Math.min(level, sunk ?? Infinity), v * CELL], k * 3);
				} else
					at.set(
						[
							u * CELL,
							up - (far < EDGE + 1 ? mix(2.4, 0.5, smooth(5, EDGE + 1, far)) : 0),
							v * CELL
						],
						k * 3
					);
				const land = wet
					? (u: number, v: number) => ground(road, u, v)
					: (u: number, v: number) => road.land(u, v);
				const [a, b] = [
					(land(x + 1, z) - land(x - 1, z)) / 2,
					(land(x, z + 1) - land(x, z - 1)) / 2
				];
				const long = Math.hypot(a, 1, b);
				normal.set([-a / long, 1 / long, -b / long], k * 3);
				uv.set([x / 2.4, z / 2.4], k * 2);
				this.#look(x, z, Math.max(far, 9), place).toArray(tint, k * 3);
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
		const land = new Mesh(geometry, this.#ground);
		land.userData.own = true;
		group.add(land);

		const { yards } = this.region.plot(i, j);
		for (const { kind, x, y, z, turn, half } of yards) {
			const own = this.#wayside?.building({ kind, x, y, z, turn, half });
			const home = own ?? new Group();
			if (!own) {
				const { solid, lit } = this.#yards.get(kind)!;
				home.add(new Mesh(solid, this.#painted));
				if (lit) home.add(new Mesh(lit, this.#windows));
			}
			if (kind === 'house' || (kind === 'villa' && hash(x, z, 52) < 0.6)) home.add(this.#feast());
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
		for (const [key, one] of this.#sites) this.#drop(this.#sites, key, one);
		for (const one of this.#textures) one.dispose();
		for (const one of [
			this.#road,
			this.#ground,
			this.#painted,
			this.#sticks,
			this.#windows,
			this.#ice,
			this.#wire,
			this.#far.material
		])
			one.dispose();
		this.#wayside?.dispose();
		this.#portal.dispose();
		this.#yule.dispose();
		this.#lights.dispose();
		this.#warm.dispose();
		for (const { solid, lit } of this.#yards.values()) {
			solid.dispose();
			lit?.dispose();
		}
		this.#stick.dispose();
		this.#far.geometry.dispose();
	}
}
