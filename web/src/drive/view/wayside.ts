/**
 * What the route has and the endless road hasn't: strips of tarmac as wide as they are there, painted lines, railings, side roads, tunnels, the
 * bridge over its river, lamps, and the places at both ends. `world.ts` asks for it stretch by stretch.
 */
import {
	BufferAttribute,
	BufferGeometry,
	CylinderGeometry,
	DoubleSide,
	Group,
	Mesh,
	MeshBasicMaterial,
	MeshLambertMaterial,
	MeshStandardMaterial,
	NoColorSpace,
	RepeatWrapping,
	SphereGeometry,
	type Color,
	type Material,
	type Texture
} from 'three';
import { height, type Yard } from '../land';
import { hash, mix, smooth } from '../random';
import { LANES, RAMPS, type Route, type Strip } from '../route';
import { cover } from '../surface';
import { carport, home, hut, preschool, villa, yule, yuleLights, type Built } from './plants';
import { box, merge, paint, picture } from './shapes';
import { glow, pool } from './things';

const STRETCH = 80;
/** From the paved edge out. */
const OUT = [
	-0.12, 0.12, 0.25, 0.4, 0.6, 0.85, 1.1, 1.4, 1.75, 2.1, 2.6, 3.1, 3.6, 4.2, 4.8, 5.4, 6.4, 9, 12
];
const GLASS = '#ffcf8a';
const CONCRETE = '#666c73';

/** One lane and 12 m of it from above, without lines. */
function lane() {
	const texture = picture(256, 864, (context) => {
		context.fillStyle = '#34383d';
		context.fillRect(0, 0, 256, 864);
		for (let k = 0; k < 13000; k++) {
			const light = 30 + hash(k, 1) * 60;
			context.fillStyle = `rgb(${light} ${light + 3} ${light + 7} / 0.32)`;
			context.fillRect(hash(k, 2) * 256, hash(k, 3) * 864, 2, 2);
		}
		for (const d of [-0.8, 0.8]) {
			const x = 128 + (d / 3.6) * 256;
			const track = context.createLinearGradient(x - 34, 0, x + 34, 0);
			track.addColorStop(0, 'rgb(18 20 23 / 0)');
			track.addColorStop(0.5, 'rgb(18 20 23 / 0.6)');
			track.addColorStop(1, 'rgb(18 20 23 / 0)');
			context.fillStyle = track;
			context.fillRect(x - 34, 0, 68, 864);
		}
		for (let k = 0; k < 900; k++) {
			context.fillStyle = `rgb(150 165 182 / ${0.2 * hash(k, 11)})`;
			context.fillRect(((hash(k, 12) - 0.5) * 50 + 256) % 256, hash(k, 13) * 864, 3, 5);
		}
	});
	texture.wrapS = texture.wrapT = RepeatWrapping;
	texture.anisotropy = 16;
	return texture;
}
function shine() {
	const texture = picture(64, 4, (context) => {
		for (let x = 0; x < 64; x++) {
			const d = Math.abs((x / 63 - 0.5) * 3.6);
			const track = Math.max(0, 1 - Math.abs(d - 0.8) / 0.5);
			context.fillStyle = `rgb(0 ${240 - 60 * track} 0)`;
			context.fillRect(x, 0, 1, 4);
		}
	});
	texture.colorSpace = NoColorSpace;
	texture.wrapS = texture.wrapT = RepeatWrapping;
	return texture;
}

/** Quads in one mesh, each corner with what the materials here want to know. */
class Quads {
	readonly at: number[] = [];
	readonly normal: number[] = [];
	readonly uv: number[] = [];
	readonly tint: number[] = [];
	readonly cover: number[] = [];
	readonly index: number[] = [];
	get count() {
		return this.at.length / 3;
	}
	push(
		place: number[],
		normal: number[],
		uv: number[],
		more: { tint?: number[]; cover?: number[] }
	) {
		this.at.push(...place);
		this.normal.push(...normal);
		this.uv.push(...uv);
		if (more.tint) this.tint.push(...more.tint);
		if (more.cover) this.cover.push(...more.cover);
		return this.count - 1;
	}
	/** Between two rows of corners, seen from above: `a` is behind and `b` ahead, both from right to left. */
	between(a: number, b: number, many: number) {
		for (let j = 0; j < many - 1; j++)
			this.index.push(a + j, b + j, a + j + 1, a + j + 1, b + j, b + j + 1);
	}
	mesh(material: Material) {
		const geometry = new BufferGeometry();
		const set = (name: string, from: number[], size: number) =>
			from.length && geometry.setAttribute(name, new BufferAttribute(new Float32Array(from), size));
		set('position', this.at, 3);
		set('normal', this.normal, 3);
		set('uv', this.uv, 2);
		set('color', this.tint, 3);
		set('cover', this.cover, 4);
		geometry.setIndex(this.index);
		const mesh = new Mesh(geometry, material);
		mesh.userData.own = true;
		return mesh;
	}
}

export class Wayside {
	readonly #route: Route;
	readonly #textures: Texture[] = [lane(), shine()];
	readonly #tarmac: MeshStandardMaterial;
	readonly #paint: MeshStandardMaterial;
	readonly #solid = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
	readonly #warm = new MeshBasicMaterial({ color: '#ffdca6', side: DoubleSide });
	readonly #dark = new MeshBasicMaterial({ color: '#05070a', side: DoubleSide });
	readonly #water = new MeshStandardMaterial({
		color: '#0a1119',
		roughness: 0.16,
		metalness: 0.1,
		envMapIntensity: 1.1
	});
	readonly #built = new Map<string, BufferGeometry | Built>();
	readonly #windows: MeshBasicMaterial;
	readonly #snow: MeshLambertMaterial;
	readonly #look: (x: number, z: number, out: number, at: { s: number; d: number }) => Color;

	constructor(
		route: Route,
		covered: (material: MeshStandardMaterial) => void,
		given: {
			ground: MeshLambertMaterial;
			windows: MeshBasicMaterial;
			look: (x: number, z: number, out: number, at: { s: number; d: number }) => Color;
		}
	) {
		this.#route = route;
		this.#windows = given.windows;
		this.#snow = given.ground;
		this.#look = given.look;
		const [map, roughnessMap] = this.#textures;
		this.#tarmac = new MeshStandardMaterial({
			map,
			roughness: 1,
			roughnessMap,
			envMapIntensity: 0.4
		});
		this.#paint = new MeshStandardMaterial({
			color: '#b4bcc3',
			roughness: 0.8,
			envMapIntensity: 0.4,
			polygonOffset: true,
			polygonOffsetFactor: -2,
			polygonOffsetUnits: -2
		});
		covered(this.#tarmac);
		covered(this.#paint);
	}
	#once<T extends BufferGeometry | Built>(name: string, make: () => T): T {
		if (!this.#built.has(name)) this.#built.set(name, make());
		return this.#built.get(name) as T;
	}

	/** All of 80 m. */
	stretch(k: number): Group {
		const group = new Group();
		const route = this.#route;
		const [from, to] = [Math.max(k * STRETCH, -16), Math.min((k + 1) * STRETCH, route.long + 16)];
		if (from >= to) return group;
		const start = route.at(from);
		group.position.set(start.x, start.y, start.z);
		this.#strips(group, start, from, to);
		this.#sides(group, start, from, to);
		this.#lines(group, start, from, to);
		this.#rails(group, start, from, to);
		this.#dress(group, start, from, to);
		return group;
	}
	/** Every meter from there to there, and the end. */
	#rows(from: number, to: number, step: number) {
		const all = [];
		for (let s = from; s < to - 1e-6; s += step) all.push(s);
		all.push(to);
		return all;
	}

	#strips(group: Group, o: V3, from: number, to: number) {
		const route = this.#route;
		const quads = new Quads();
		const rows = this.#rows(from, to, 1);
		for (const slot of [0, 1, 2] as const) {
			const wide = Math.max(
				...rows.map((s) => route.strips(s)[slot]).map((one) => (one ? one.to - one.from : 0))
			);
			if (!wide) continue;
			const many = 2 * Math.ceil(wide / 0.6) + 1;
			let before: { at: number; strip: Strip } | undefined;
			for (const s of rows) {
				const strip = route.strips(s)[slot];
				if (!strip) {
					before = undefined;
					continue;
				}
				const main = route.mouth(s) >= 0 && slot === 1;
				const middle = route.lane(s);
				const slope = (route.at(s + 1).y - route.at(s - 1).y) / 2;
				const first = quads.count;
				for (let j = 0; j < many; j++) {
					const d = strip.from + ((strip.to - strip.from) * j) / (many - 1);
					const { x, z, heading } = route.place(s, d);
					const lanes = main
						? [LANES[0], LANES[1] - LANES[0]]
						: [middle, slot === 1 ? 2 * middle : 3.6];
					const { snow, ice } = cover(route, s, d);
					quads.push(
						[x - o.x, strip.y - o.y, z - o.z],
						[-Math.sin(heading) * slope, 1, -Math.cos(heading) * slope],
						[middle ? (Math.abs(d) - lanes[0]) / lanes[1] + 0.5 : d / 3.6 + 0.5, s / 12],
						{ cover: [snow, ice, d, s % 2880] }
					);
				}
				if (before) quads.between(before.at, first, many);
				before = { at: first, strip };
			}
		}
		group.add(quads.mesh(this.#tarmac));
	}
	/** Snow beside it, and between its parts. */
	#sides(group: Group, o: V3, from: number, to: number) {
		const route = this.#route;
		const quads = new Quads();
		const walls = new Quads();
		const rows = this.#rows(from, to, 2);
		const corner = (
			into: Quads,
			s: number,
			d: number,
			y: number,
			tilt: number,
			out: number,
			tint?: number[]
		) => {
			const { x, z, heading } = route.place(s, d);
			return into.push(
				[x - o.x, y - o.y, z - o.z],
				[-tilt * Math.cos(heading), 1, tilt * Math.sin(heading)],
				[x / 2.4, z / 2.4],
				{ tint: tint ?? this.#look(x, z, out, { s, d }).toArray() }
			);
		};
		const { bridge } = route;
		for (const side of [1, -1]) {
			let before: number | undefined;
			for (const s of rows) {
				// On the bridge there's nothing beside the road.
				if (s > bridge.from + 1 && s < bridge.to - 1) {
					before = undefined;
					continue;
				}
				const half = route.half(s);
				const { curve } = route.at(s);
				// Inside of a tight corner, all lines meet in its middle.
				const most = curve * side > 0 ? 0.96 / (curve * side) : Infinity;
				const lift = (d: number) => {
					const { x, z } = route.place(s, d);
					return height(route, x, z, { s, d });
				};
				const row = OUT.map((out) => Math.min(half + out, most) * side);
				const first = quads.count;
				for (const d of side > 0 ? row : row.reverse()) {
					const out = Math.abs(d) - half;
					const { x, z } = route.place(s, d);
					const paved = route.deck(s, d, x, z).out < 0;
					const y = lift(d) - (paved ? 0.05 : out > 8 ? (out > 10 ? 0.9 : 0.02) : 0);
					const tilt = out < 8 ? (lift(d + 0.2) - lift(d - 0.2)) / 0.4 : 0;
					corner(quads, s, d, y, tilt, Math.max(paved ? 0.2 : out, 0));
				}
				if (before !== undefined) quads.between(before, first, OUT.length);
				before = first;
			}
		}
		// Between the ramps, and between a ramp and the motorway below it.
		const gray = [0.13, 0.145, 0.165];
		for (const part of [0, 1, -1]) {
			let before: { at: number; wall: number } | undefined;
			for (const s of rows) {
				const u = route.mouth(s);
				const strips = route.strips(s);
				const inner = strips[2] ? -strips[2].to : 0;
				const { y } = route.at(s);
				if (!strips[0] || (part ? u < 0 || inner <= 8.02 : u > 0)) {
					before = undefined;
					continue;
				}
				const first = quads.count;
				let wall = 0;
				if (!part) {
					for (let j = 0; j < 7; j++) {
						const t = j / 3 - 1;
						const hump = Math.min(inner / 6, 0.35) * (1 - t * t);
						corner(quads, s, inner * t, y - 0.03 + hump, 0, 1);
					}
				} else {
					const low = route.low(s);
					const edge = Math.max(inner - 0.75, 8.02);
					const row = part > 0 ? [edge, inner + 0.1] : [-inner - 0.1, -edge];
					for (const d of row) corner(quads, s, d, y - 0.03, 0, 0.6);
					// The wall itself, from both sides alike.
					wall = walls.count;
					corner(walls, s, part * edge, y + 0.12, 0, 0, gray);
					corner(walls, s, part * edge, low - 0.1, 0, 0, gray);
					const foot = quads.count;
					const ledge = part > 0 ? [7.95, edge] : [-edge, -7.95];
					for (const d of ledge) corner(quads, s, d, low - 0.02, 0, 0.5);
					if (before) {
						quads.between(before.at, first, 2);
						quads.between(before.at + 2, foot, 2);
						walls.index.push(before.wall, wall, before.wall + 1, before.wall + 1, wall, wall + 1);
					}
				}
				if (before && !part) quads.between(before.at, first, 7);
				before = { at: first, wall };
			}
		}
		if (quads.count) group.add(quads.mesh(this.#snow));
		if (walls.count) group.add(walls.mesh(this.#solid));
	}

	// ---------------------------------------------------------------- Paint

	#lines(group: Group, o: V3, from: number, to: number) {
		const route = this.#route;
		const quads = new Quads();
		const spot = (s: number, d: number, y?: number) => {
			const { x, y: high, z } = route.place(s, d);
			const { snow, ice } = cover(route, s, d);
			return quads.push([x - o.x, (y ?? high) + 0.012 - o.y, z - o.z], [0, 1, 0], [0, 0], {
				cover: [snow, ice, d, s % 2880]
			});
		};
		const line = (a: number, b: number, off: (s: number) => number, wide: number, low = false) => {
			const [first, last] = [Math.max(a, from), Math.min(b, to)];
			if (last - first < 0.05) return;
			let before: number | undefined;
			for (const s of this.#rows(first, last, 2)) {
				const [d, y] = [off(s), low ? route.low(s) : undefined];
				const now = spot(s, d - wide / 2, y);
				spot(s, d + wide / 2, y);
				if (before !== undefined) quads.between(before, now, 2);
				before = now;
			}
		};
		for (let s = Math.floor(from / 12) * 12; s < to; s += 12) {
			const { kind } = route.section(s + 1);
			const u = route.mouth(s);
			if (kind === 'driveway' || kind === 'street' || kind === 'school' || kind === 'yard')
				continue;
			if (u < RAMPS.parts) {
				// None within a corner.
				if (Math.abs(route.at(s + 3).curve) > 0.02) continue;
				line(s + 4, s + 7, () => 0, 0.13);
				for (const side of [1, -1]) {
					const edge = (at: number) => side * (route.half(at) - 0.4);
					if (kind === 'bridge') line(s, s + 12, edge, 0.12);
					else for (let k = 0; k < 4; k++) line(s + k * 3 + 1, s + k * 3 + 2, edge, 0.12);
				}
				continue;
			}
			for (const side of [1, -1]) {
				const strip = (at: number) => route.strips(at)[2] ?? { from: -4, to: 0 };
				line(s, s + 12, (at) => side * (-strip(at).from - 0.35), 0.18);
				if (u < RAMPS.joins)
					line(s, s + 12, (at) => side * Math.max(-strip(at).to + 0.3, 0.2), 0.18);
				if (u < -12) continue;
				line(s, s + 12, () => side * 1.1, 0.18, true);
				line(s + 4, s + 7, () => side * 4.5, 0.15, true);
				if (u > RAMPS.joins && u < RAMPS.moved)
					for (const k of [0, 3, 6, 9]) line(s + k, s + k + 1.5, () => side * 7.95, 0.25, true);
				else if (u > 0) line(s, s + 12, () => side * 7.95, 0.18, true);
			}
		}
		// The crossing, and triangles where a small road meets a big one.
		const { village, major, spots } = route;
		if (village.crossing >= from && village.crossing < to)
			for (let d = -3.5; d <= 3.5; d += 1)
				line(village.crossing - 1.5, village.crossing + 1.5, () => d, 0.5);
		const there = route.leg === 'there';
		for (const [s, toward] of [
			[major.from - (there ? 32 : 30), 1],
			[major.to + (there ? 30 : 32), -1]
		])
			if (s >= from && s < to && this.#minor(s))
				for (let d = 0.35; d < route.half(s) - 0.3; d += 0.75) {
					const off = -toward * d;
					const [a, b] = [off - 0.25, off + 0.25];
					const first = spot(s + toward * 0.3, toward > 0 ? a : b);
					spot(s + toward * 0.3, toward > 0 ? b : a);
					spot(s - toward * 0.3, off);
					quads.index.push(first, first + 1, first + 2, first, first + 2, first + 1);
				}
		if (spots[0].s >= from && spots[0].s < to)
			for (let d = -8.1; d <= 8.2; d += 2.7) line(spots[0].s - 2.6, spots[0].s + 2.6, () => d, 0.1);
		if (quads.count) group.add(quads.mesh(this.#paint));
	}
	#minor(s: number) {
		const { kind } = this.#route.section(s);
		return ['street', 'school', 'village', 'local'].includes(kind);
	}

	// ---------------------------------------------------------------- Rails

	#rails(group: Group, o: V3, from: number, to: number) {
		const route = this.#route;
		const quads = new Quads();
		const posts: BufferGeometry[] = [];
		type Row = { d: number; kind: string; y: number };
		const rows = this.#rows(from, to, 2).map((s) => ({
			s,
			all: route.rails(s).map((one): Row => ({
				...one,
				y: one.kind === 'wire' ? route.low(s) : route.at(s).y
			}))
		}));
		const band = (
			a: number,
			b: number,
			one: Row,
			other: Row,
			low: number,
			high: number,
			tint: number[]
		) => {
			const first = quads.count;
			for (const [s, { d, y }] of [
				[a, one],
				[b, other]
			] as const) {
				const { x, z, heading } = route.place(s, d);
				const side = Math.sign(d) || 1;
				for (const up of [low, high])
					quads.push(
						[x - o.x, y + up - o.y, z - o.z],
						[-side * Math.cos(heading), 0.35, side * Math.sin(heading)],
						[0, 0],
						{ tint }
					);
			}
			quads.index.push(first, first + 1, first + 2, first + 2, first + 1, first + 3);
		};
		const steel = [0.3, 0.33, 0.36];
		for (let n = 0; n < rows.length - 1; n++) {
			const [a, b] = [rows[n], rows[n + 1]];
			for (const one of a.all) {
				const other = b.all.find(
					({ kind, d }) => kind === one.kind && d * one.d >= 0 && Math.abs(d - one.d) < 1
				);
				if (!other) continue;
				if (one.kind === 'beam') band(a.s, b.s, one, other, 0.45, 0.76, steel);
				else if (one.kind === 'wire')
					for (const up of [0.5, 0.64, 0.78]) band(a.s, b.s, one, other, up, up + 0.022, steel);
				else {
					for (const up of [0.35, 0.68]) band(a.s, b.s, one, other, up, up + 0.05, steel);
					band(a.s, b.s, one, other, 1.02, 1.12, steel);
					// The bridge's own edge.
					band(a.s, b.s, one, other, -1, 0.16, [0.16, 0.175, 0.19]);
				}
				const { x, z, heading } = route.place(a.s, one.d);
				const at: [number, number, number] = [x - o.x, one.y - o.y, z - o.z];
				const wire = one.kind === 'wire';
				const high = wire ? 0.86 : one.kind === 'beam' ? 0.74 : 1.1;
				posts.push(
					box([0.07, high + 0.2, 0.09], [0, high / 2 - 0.1, 0], wire ? '#9aa2a9' : '#6f7780')
						.rotateY(heading)
						.translate(...at)
				);
				if (wire && n % 6 === 0)
					posts.push(box([0.1, 0.12, 0.1], [0, 0.82, 0], '#e2a010').translate(...at));
			}
		}
		if (quads.count) group.add(quads.mesh(this.#solid));
		if (posts.length) {
			const mesh = new Mesh(merge(posts), this.#solid);
			mesh.userData.own = true;
			group.add(mesh);
		}
	}

	// ---------------------------------------------------------------- What stands there

	#dress(group: Group, o: V3, from: number, to: number) {
		const route = this.#route;
		const here = (s: number) => s >= from && s < to;
		const put = (what: Group | Mesh, s: number, d: number, turn = 0, y?: number) => {
			const { x, z, heading } = route.place(s, d);
			const up = y ?? height(route, x, z, { s, d });
			what.position.set(x - o.x, up - o.y, z - o.z);
			what.rotation.y = heading + turn;
			group.add(what);
			return what;
		};
		const { bridge, motorway, sections } = route;
		// Lamps: in the village on both sides in turn, and fewer on the small roads.
		for (const { kind, from: a, to: b } of sections) {
			const gap = { village: 38, street: 56, school: 56, local: 60, yard: 30 }[kind as string];
			if (!gap) continue;
			for (let s = a + 16, n = 0; s < b; s += gap, n++) {
				if (!here(s)) continue;
				const side = kind === 'village' && n % 2 ? 1 : -1;
				const d = side * (route.half(s) + 1.7);
				const { x, z } = route.place(s, d);
				if (route.deck(s, d, x, z).out < 0.8) continue;
				put(this.#lamp(kind === 'village' || kind === 'local'), s, d, side > 0 ? Math.PI : 0);
			}
		}
		if (here((bridge.from + bridge.to) / 2))
			put(this.#river(), (bridge.from + bridge.to) / 2, 0, 0, bridge.water);
		for (const s of [bridge.from, bridge.to])
			if (here(s))
				put(
					new Mesh(
						this.#once('comb', () =>
							merge([
								box([8.7, 0.02, 0.5], [0, 0.008, 0], '#23272b'),
								...Array.from({ length: 29 }, (_, k) =>
									box([0.12, 0.012, 0.34], [k * 0.3 - 4.2, 0.02, 0], '#737b83')
								)
							])
						),
						this.#solid
					),
					s,
					0,
					0,
					route.at(s).y
				);
		for (const [s, turn] of [
			[motorway.from, 0],
			[motorway.to, Math.PI]
		])
			if (here(s)) put(this.#tunnel(route.at(s).y - route.low(s)), s, 0, turn, route.low(s));
		route.arms.forEach((arm, k) => {
			if (!here(arm.s)) return;
			const road = this.#arm(k);
			road.position.set(arm.x - o.x, arm.y - o.y, arm.z - o.z);
			road.rotation.y = arm.heading;
			group.add(road);
		});
		// The house's own things, and the preschool's.
		const [first, last] = route.leg === 'there' ? [0, route.long] : [route.long, 0];
		const way = route.leg === 'there' ? 1 : -1;
		const turned = way > 0 ? 0 : Math.PI;
		const at = (s: number) => Math.min(Math.max(s, 0), route.long - 0.01);
		if (here(at(first))) {
			put(this.#garden(), first, 0, turned, route.at(first).y);
		}
		if (here(at(last))) put(this.#play(), last, 0, turned, route.at(last).y);
	}
	#lamp(tall: boolean) {
		const high = tall ? 7.4 : 5;
		const group = new Group();
		group.add(
			new Mesh(
				this.#once(`lamp-${tall}`, () =>
					merge([
						paint(
							new CylinderGeometry(0.05, 0.08, high + 0.4, 8).translate(0, high / 2 - 0.2, 0),
							'#4b535b'
						),
						box([1.6, 0.06, 0.06], [0.75, high, 0], '#4b535b'),
						box([0.62, 0.08, 0.24], [1.6, high - 0.02, 0], '#5b636b')
					])
				),
				this.#solid
			),
			glow('#ffd9a0', tall ? 2.6 : 2, [1.6, high - 0.12, 0], 0.8)
		);
		const light = pool('#d9a866', tall ? 15 : 11, tall ? 19 : 13, 0, 0.34);
		light.position.x = 2.4;
		light.position.y = 0.09;
		group.add(light);
		return group;
	}
	/** Open water in the middle, and ice at its banks. Its own zero is the water's level. */
	#river() {
		const quads = new Quads();
		const banks = new Quads();
		let before: number[] | undefined;
		for (let v = -420; v <= 420; v += 12) {
			// As `river` in `route.ts` winds.
			const bent = -22 * Math.sin(v / 75) * smooth(15, 90, Math.abs(v));
			const row = (into: Quads, a: number, b: number, tint: number[]) => {
				const first = into.count;
				for (const u of [b, a])
					into.push([v, tint.length ? 0.05 : 0, bent + u], [0, 1, 0], [v / 9, u / 9], { tint });
				return first;
			};
			const rough = (n: number) => 27 + 5 * hash(v, n, 61);
			const now = [
				row(quads, -46, 46, []),
				row(banks, -56, -rough(1), [0.3, 0.36, 0.44]),
				row(banks, rough(2), 56, [0.3, 0.36, 0.44])
			];
			if (before)
				now.forEach((at, k) => {
					const into = k ? banks : quads;
					const was = before![k];
					into.index.push(was, was + 1, at, at, was + 1, at + 1);
				});
			before = now;
		}
		const group = new Group();
		const water = quads.mesh(this.#water);
		const ice = banks.mesh(this.#solid);
		const pillars = new Mesh(
			this.#once('pillars', () =>
				merge(
					[-24, 24].flatMap((z) => [
						box([6.4, 0.9, 1.6], [0, 6.8, z], CONCRETE),
						...[-2.2, 2.2].map((x) =>
							paint(new CylinderGeometry(0.6, 0.7, 9.4, 14).translate(x, 2, z), CONCRETE)
						)
					])
				)
			),
			this.#solid
		);
		const beam = new Mesh(
			this.#once('beams', () =>
				merge([-2.6, 2.6].map((x) => box([0.9, 1, 142], [x, 7.2, 0], '#50565c')))
			),
			this.#solid
		);
		group.add(water, ice, pillars, beam);
		return group;
	}
	/** Its mouth toward the motorway, which is ahead, and 46 m of it behind. Zero is the motorway's level. */
	#tunnel(deep: number) {
		const group = new Group();
		const [wide, high] = [9.3, 5.5];
		const long = 46;
		group.add(
			new Mesh(
				this.#once('mouth', () =>
					merge([
						// The wall around it, with a parapet that has snow on it.
						box([2 * wide, deep - high + 0.9, 0.7], [0, (deep + high + 0.9) / 2, -0.35], CONCRETE),
						box([2 * wide + 5, 0.14, 0.9], [0, deep + 0.96, -0.35], '#9fb0c2'),
						...[-1, 1].flatMap((side) => [
							box([2.4, deep + 1, 0.7], [side * (wide + 1.2), (deep + 0.9) / 2, -0.35], CONCRETE),
							box([0.3, high, long], [side * (wide + 0.1), high / 2, -long / 2], '#4d5359')
						]),
						box([2 * wide, 0.3, long], [0, high + 0.1, -long / 2 - 0.4], '#30353a'),
						box([2 * wide, 0.2, long], [0, -0.11, -long / 2], '#1b1e22')
					])
				),
				this.#solid
			),
			new Mesh(
				this.#once('tunnel-lights', () =>
					merge(
						[-5, 5].flatMap((x) =>
							Array.from({ length: 7 }, (_, k) =>
								box([0.3, 0.06, 2.6], [x, high - 0.12, -4 - k * 6.4], '#ffffff')
							)
						)
					)
				),
				this.#warm
			)
		);
		const end = new Mesh(
			this.#once('tunnel-end', () => box([2 * wide, high, 0.1], [0, high / 2, -long], '#000000')),
			this.#dark
		);
		group.add(end);
		for (const z of [-7, -21, -35]) {
			const light = pool('#c98f4c', 20, 15, z, 0.5);
			light.position.y = 0.05;
			group.add(light);
		}
		return group;
	}
	#arm(k: number) {
		const arm = this.#route.arms[k];
		const quads = new Quads();
		const steps = Math.ceil(arm.long / 2);
		const many = 13;
		let before: number | undefined;
		for (let n = 0; n <= steps; n++) {
			const z = (arm.long * n) / steps;
			const first = quads.count;
			for (let j = 0; j < many; j++) {
				const x = arm.half * ((2 * j) / (many - 1) - 1);
				const lane = arm.half / 2;
				const edge = Math.abs(x) > arm.half - 0.5 ? 0.9 : 0;
				const track = Math.abs(Math.abs(Math.abs(x) - lane) - 0.8) < 0.45;
				// It begins with what lies on ours there.
				const ours = cover(this.#route, arm.s, x).snow;
				const white = mix(
					ours,
					Math.max(edge, (track ? 0.2 : 0.62) + 0.5 * (n / steps) ** 2),
					smooth(0, 14, z)
				);
				quads.push([x, 0.02, z], [0, 1, 0], [(Math.abs(x) - lane) / (2 * lane) + 0.5, z / 12], {
					cover: [white, 0, x, z]
				});
			}
			if (before !== undefined) quads.between(before, first, many);
			before = first;
		}
		const group = new Group();
		group.add(quads.mesh(this.#tarmac));
		if (arm.half < 3.5) return group;
		const lines = new Quads();
		const dash = (x: number, from: number, long: number) => {
			const rows = [from, from + long].map((z) => {
				const more = { cover: [0.25 + 0.75 * (z / arm.long) ** 2, 0, x, z] };
				const first = lines.push([x - 0.065, 0.034, z], [0, 1, 0], [0, 0], more);
				lines.push([x + 0.065, 0.034, z], [0, 1, 0], [0, 0], more);
				return first;
			});
			lines.between(rows[0], rows[1], 2);
		};
		for (let z = 16; z < arm.long - 8; z += 12) dash(0, z, 3);
		for (let z = 16; z < arm.long - 8; z += 3) for (const side of [-1, 1]) dash(side * 3.6, z, 1);
		group.add(lines.mesh(this.#paint));
		return group;
	}

	// ---------------------------------------------------------------- Both ends of the way

	/** Around the house, by the driveway's start: +z leads to the street, and the house is on the left. */
	#garden() {
		const group = new Group();
		group.add(
			new Mesh(
				this.#once('garden', () => {
					const hedge = (x: number, z: number, long: number, along: 'x' | 'z') => {
						const size = (wide: number, high: number): [number, number, number] =>
							along === 'x' ? [long, high, wide] : [wide, high, long];
						return [
							box(size(0.8, 1.2), [x, 0.5, z], '#1f2b22'),
							box(size(0.95, 0.24), [x, 1.18, z], '#9fb0c2')
						];
					};
					return merge([
						...hedge(-10.6, 25.2, 12, 'x'),
						...hedge(11, 25.6, 14, 'x'),
						...hedge(18.4, 14, 23, 'z'),
						// The mailbox at the street.
						box([0.08, 1.1, 0.08], [3.6, 0.5, 26.8], '#5a4a3c'),
						box([0.36, 0.3, 0.44], [3.6, 1.18, 26.8], '#2f5a3a'),
						box([0.42, 0.06, 0.5], [3.6, 1.36, 26.8], '#a9b8c8'),
						// A flagpole, with a pennant as on ordinary days.
						paint(new CylinderGeometry(0.035, 0.06, 9, 8).translate(5.4, 4.5, 20), '#b5bdc5'),
						paint(new SphereGeometry(0.1, 8, 6).translate(5.4, 9.05, 20), '#c9a03a'),
						box([0.02, 1.7, 0.16], [5.4, 7.7, 20.12], '#1f4f8f'),
						box([0.024, 1.7, 0.05], [5.4, 7.7, 20.12], '#d9b02c')
					]);
				}),
				this.#solid
			)
		);
		const tree = new Group();
		tree.position.set(5.6, 0, 16);
		tree.add(
			new Mesh(this.#once('yule', yule), this.#solid),
			new Mesh(this.#once('yule-lights', yuleLights), this.#warm),
			glow(GLASS, 5.5, [0, 1.6, 0], 0.3)
		);
		group.add(tree);
		for (const [x, z] of [
			[2.9, 6],
			[2.9, 12],
			[-2.9, 18]
		])
			group.add(...this.#lantern(x, z));
		return group;
	}
	/** A candle in a lantern on the snow, as one puts them out for guests. */
	#lantern(x: number, z: number) {
		const body = new Mesh(
			this.#once('lantern', () =>
				merge([
					box([0.24, 0.04, 0.24], [0, 0.12, 0], '#22262a'),
					box([0.24, 0.05, 0.24], [0, 0.48, 0], '#22262a'),
					...[-0.1, 0.1].flatMap((a) =>
						[-0.1, 0.1].map((b) => box([0.02, 0.36, 0.02], [a, 0.3, b], '#22262a'))
					)
				])
			),
			this.#solid
		);
		const flame = new Mesh(
			this.#once('flame', () => box([0.06, 0.14, 0.06], [0, 0.24, 0], '#ffffff')),
			this.#warm
		);
		const light = pool('#ff9a4a', 2.6, 2.6, z, 0.3);
		light.position.x = x;
		light.position.y = 0.1;
		for (const one of [body, flame]) one.position.set(x, 0, z);
		return [body, flame, light, glow('#ffb060', 0.9, [x, 0.3, z], 0.8)];
	}
	/** The preschool's yard, from the parking lot's end at zero: a fence, sledges, a swing, a sandbox, and a snowman. */
	#play() {
		const group = new Group();
		group.add(
			new Mesh(
				this.#once('play', () => {
					const parts: BufferGeometry[] = [];
					const fence = (x: number, z: number, long: number, along: 'x' | 'z') => {
						const at = (off: number, up: number): [number, number, number] =>
							along === 'x' ? [x + off, up, z] : [x, up, z + off];
						const bar: [number, number, number] =
							along === 'x' ? [long, 0.07, 0.04] : [0.04, 0.07, long];
						parts.push(box(bar, at(0, 0.35), '#8d959d'), box(bar, at(0, 0.95), '#8d959d'));
						for (let off = -long / 2; off <= long / 2; off += 0.24)
							parts.push(box([0.07, 1.15, 0.07], at(off, 0.6), '#a3abb3'));
					};
					fence(-6.6, 1.2, 9.4, 'x');
					fence(6.6, 1.2, 9.4, 'x');
					fence(-11.3, 9, 15.6, 'z');
					fence(11.3, 9, 15.6, 'z');
					// The gate stands in the middle.
					for (const x of [-1.8, 1.8])
						parts.push(box([0.14, 1.5, 0.14], [x, 0.75, 1.2], '#7c1f1a'));
					parts.push(box([1.7, 0.9, 0.05], [-0.95, 0.65, 1.2], '#7c1f1a'));
					parts.push(box([1.7, 0.9, 0.05], [0.95, 0.65, 1.2], '#7c1f1a'));
					// The swing: two pairs of legs, a beam, and two seats on chains.
					for (const x of [-9.2, -5.4])
						for (const lean of [-1, 1])
							parts.push(
								box([0.1, 2.5, 0.1], [0, 1.2, 0], '#8a5a2c')
									.rotateX(lean * 0.3)
									.translate(x, 0, 7.6 - lean * 0.36)
							);
					parts.push(box([4, 0.12, 0.12], [-7.3, 2.36, 7.6], '#8a5a2c'));
					for (const x of [-8.2, -6.4]) {
						for (const off of [-0.2, 0.2])
							parts.push(box([0.02, 1.8, 0.02], [x + off, 1.45, 7.6], '#9aa2a9'));
						parts.push(box([0.5, 0.05, 0.2], [x, 0.55, 7.6], '#1d2226'));
					}
					// Sledges against the fence, in the colors they come in.
					['#a3231c', '#1f5aa0', '#d59a16', '#2f7a43'].forEach((color, k) =>
						parts.push(
							box([0.42, 0.08, 0.95], [0, 0, 0], color)
								.rotateX(-1.1)
								.translate(3.2 + k * 0.62, 0.45, 1.75)
						)
					);
					parts.push(box([0.45, 0.1, 1], [2.6, 0.1, 5.4], '#a3231c').rotateY(0.1));
					// The sandbox has its lid of snow.
					parts.push(
						box([2.6, 0.32, 2.6], [7.4, 0.16, 7.4], '#7d5a36'),
						box([2.3, 0.1, 2.3], [7.4, 0.36, 7.4], '#9fb0c2')
					);
					// Somebody built a snowman.
					const snow = '#b4c2d2';
					parts.push(
						paint(new SphereGeometry(0.5, 14, 10).translate(2.2, 0.42, 8.6), snow),
						paint(new SphereGeometry(0.36, 14, 10).translate(2.2, 1.08, 8.6), snow),
						paint(new SphereGeometry(0.25, 14, 10).translate(2.2, 1.58, 8.6), snow),
						paint(
							new CylinderGeometry(0.005, 0.035, 0.24, 6)
								.rotateX(-Math.PI / 2)
								.translate(2.2, 1.57, 8.26),
							'#d0661a'
						),
						box([0.4, 0.04, 0.4], [2.2, 1.79, 8.6], '#15181c'),
						box([0.25, 0.22, 0.25], [2.2, 1.9, 8.6], '#15181c')
					);
					for (const x of [2.11, 2.29])
						parts.push(paint(new SphereGeometry(0.025, 6, 5).translate(x, 1.65, 8.37), '#0a0b0d'));
					return merge(parts);
				}),
				this.#solid
			)
		);
		for (const [x, z] of [
			[-1.3, 3.4],
			[1.3, 5.8],
			[-1.3, 8.2],
			[1.3, 10.6],
			[-1.3, 13]
		])
			group.add(...this.#lantern(x, z));
		return group;
	}
	/** A building that only the route has. */
	building({ kind, x, z }: Yard): Group | undefined {
		const make = {
			home,
			garage: carport,
			shelter: hut,
			preschool,
			villa: () => villa(Math.floor(hash(x, z, 51) * 4))
		}[kind as string];
		if (!make) return;
		const which = kind === 'villa' ? `villa-${Math.floor(hash(x, z, 51) * 4)}` : kind;
		const { solid, lit } = this.#once(which, make as () => Built);
		const group = new Group();
		group.add(new Mesh(solid, this.#solid));
		if (lit) group.add(new Mesh(lit, this.#windows));
		return group;
	}

	dispose() {
		for (const one of this.#built.values()) {
			if (one instanceof BufferGeometry) one.dispose();
			else {
				one.solid.dispose();
				one.lit?.dispose();
			}
		}
		for (const one of [
			...this.#textures,
			this.#tarmac,
			this.#paint,
			this.#solid,
			this.#warm,
			this.#dark,
			this.#water
		])
			one.dispose();
	}
}
interface V3 {
	x: number;
	y: number;
	z: number;
}
