/**
 * The forest. Each kind and form is one shape, grown here from cards with painted branches. Near the car the shapes themselves stand, and
 * farther away a picture of each, taken when the drive starts. One fades into the other dot by dot, so nothing jumps.
 */
import {
	BufferAttribute,
	BufferGeometry,
	Color,
	DoubleSide,
	DynamicDrawUsage,
	Group,
	HalfFloatType,
	InstancedBufferAttribute,
	InstancedMesh,
	LinearFilter,
	LinearMipmapLinearFilter,
	Mesh,
	MeshBasicMaterial,
	MeshLambertMaterial,
	OrthographicCamera,
	Scene,
	Vector3,
	WebGLRenderTarget,
	type DataTexture,
	type WebGLProgramParametersWithUniforms,
	type WebGLRenderer
} from 'three';
import { FORMS, type Tree, type TreeKind } from '../land';
import { mix, noise, random, smooth } from '../random';
import { inside, leaves, type Leaf } from './leaves';

const UP = new Vector3(0, 1, 0);
const SNOW = new Color('#aebccd');

/** Collects cards, trunks, and stones into one shape. */
class Growth {
	readonly #at: number[] = [];
	readonly #normal: number[] = [];
	readonly #uv: number[] = [];
	readonly #color: number[] = [];
	readonly #index: number[] = [];
	constructor(readonly next: () => number) {}

	between(a: number, b: number) {
		return a + (b - a) * this.next();
	}
	corner(at: Vector3, normal: Vector3, leaf: Leaf, u: number, v: number, light: number | Color) {
		this.#at.push(at.x, at.y, at.z);
		this.#normal.push(normal.x, normal.y, normal.z);
		this.#uv.push(...inside(leaf, u, v));
		if (typeof light === 'number') this.#color.push(light, light, light);
		else this.#color.push(light.r, light.g, light.b);
		return this.#at.length / 3 - 1;
	}
	quad(a: number, b: number, c: number, d: number) {
		this.#index.push(a, b, c, a, c, d);
	}
	/** A flat piece with a picture on it: its lower middle, the way up, and the way to its right, as long as it's high and half as long as it's wide. */
	card(leaf: Leaf, foot: Vector3, up: Vector3, right: Vector3, normal: Vector3, low = 1, high = 1) {
		const spot = (u: number, v: number) =>
			foot.clone().addScaledVector(right, u).addScaledVector(up, v);
		this.quad(
			this.corner(spot(-1, 0), normal, leaf, 0, 0, low),
			this.corner(spot(1, 0), normal, leaf, 1, 0, low),
			this.corner(spot(1, 1), normal, leaf, 1, 1, high),
			this.corner(spot(-1, 1), normal, leaf, 0, 1, high)
		);
	}
	/** A round piece of wood along its points, each with its thickness. */
	wood(
		leaf: Leaf,
		points: [at: Vector3, thick: number][],
		sides = 6,
		light: number | Color = 1,
		from = 0,
		to = 1
	) {
		const rows = points.map(([at, thick], k) => {
			const way = points[Math.min(k + 1, points.length - 1)][0]
				.clone()
				.sub(points[Math.max(k - 1, 0)][0])
				.normalize();
			const x =
				Math.abs(way.y) > 0.9
					? new Vector3(1, 0, 0)
					: new Vector3().crossVectors(UP, way).normalize();
			const z = new Vector3().crossVectors(x, way).normalize();
			x.crossVectors(way, z);
			return Array.from({ length: sides + 1 }, (_, n) => {
				const turn = (n / sides) * Math.PI * 2;
				const out = x.clone().multiplyScalar(Math.cos(turn)).addScaledVector(z, Math.sin(turn));
				const v = mix(from, to, k / (points.length - 1));
				return this.corner(at.clone().addScaledVector(out, thick), out, leaf, n / sides, v, light);
			});
		});
		for (let k = 0; k < rows.length - 1; k++)
			for (let n = 0; n < sides; n++)
				this.quad(rows[k][n], rows[k][n + 1], rows[k + 1][n + 1], rows[k + 1][n]);
	}
	/** A stone with snow on it. */
	stone(size: Vector3, seed: number, base: string) {
		const [rings, sides] = [10, 16];
		const spot = (k: number, n: number) => {
			const [a, b] = [(k / rings) * Math.PI * 0.62, (n / sides) * Math.PI * 2];
			const way = new Vector3(Math.sin(a) * Math.cos(b), Math.cos(a), Math.sin(a) * Math.sin(b));
			const rough = 0.8 + 0.42 * noise(way.x * 2 + 9, way.z * 2 + way.y * 1.7 + 9, 1, seed);
			return way.multiplyScalar(rough).multiply(size);
		};
		// Edges stay, but only as far as ice has left them.
		const slope = (k: number, n: number) => {
			const [a, b] = [
				spot(k + 0.5, n).sub(spot(Math.max(k - 0.5, 0.02), n)),
				spot(Math.max(k, 0.3), n + 0.5).sub(spot(Math.max(k, 0.3), n - 0.5))
			];
			const normal = b.cross(a).normalize();
			return normal.dot(spot(k, n)) < 0 ? normal.negate() : normal;
		};
		const tone = new Color(base);
		for (let k = 0; k < rings; k++)
			for (let n = 0; n < sides; n++) {
				const [p, q, r, s] = [
					[k, n],
					[k + 1, n],
					[k + 1, n + 1],
					[k, n + 1]
				].map(([i, j]) => {
					const normal = slope(i, j);
					const color = tone
						.clone()
						.multiplyScalar(0.7 + 0.6 * noise(i * 0.9 + 20, (j % sides) * 0.9 + 20, 1, seed))
						.lerp(SNOW, smooth(0.3, 0.6, normal.y));
					return this.corner(spot(i, j), normal, 'plain', 0.5, 0.5, color);
				});
				this.quad(p, q, r, s);
			}
	}
	done(): BufferGeometry {
		const geometry = new BufferGeometry();
		const set = (name: string, from: number[], each: number) =>
			geometry.setAttribute(name, new BufferAttribute(new Float32Array(from), each));
		set('position', this.#at, 3);
		set('normal', this.#normal, 3);
		set('uv', this.#uv, 2);
		set('color', this.#color, 3);
		geometry.setIndex(this.#index);
		return geometry;
	}
}
const around = (turn: number) => new Vector3(Math.cos(turn), 0, Math.sin(turn));

/** Branches in whorls. They hang, and lift their tips. */
function spruce(g: Growth, high: number, wide: number, bare: number, step: number, bark = true) {
	const thick = high * 0.0125 + 0.02;
	if (bark)
		g.wood(
			'darkBark',
			[
				[new Vector3(0, -0.3, 0), thick * 1.35],
				[new Vector3(0, high * 0.12, 0), thick],
				[new Vector3(0, high * 0.97, 0), 0.015]
			],
			6,
			0.8
		);
	let turn = g.next() * 6;
	for (let y = bare; y < high - 0.25; y += step * mix(1, 0.62, y / high)) {
		const t = (y - bare) / (high - bare);
		// Not a cone: fuller below the middle, and each whorl a bit different.
		const reach = (wide * (1 - t) ** 0.82 * smooth(-0.25, 0.12, t) + 0.16) * g.between(0.82, 1.1);
		const count = t > 0.85 ? 4 : 5;
		turn += 0.7;
		for (let k = 0; k < count; k++) {
			const a = turn + ((k + g.between(-0.22, 0.22)) / count) * Math.PI * 2;
			const long = reach * g.between(0.75, 1.12);
			const way = around(a);
			const side = new Vector3(-way.z, 0, way.x);
			const start = y + g.between(-0.34, 0.34) * step;
			// Lower ones hang more, and the ones on top point up.
			const fall = mix(-0.32, 0.55, t ** 1.5);
			const spine = [0, 0.5, 1].map((u) =>
				way
					.clone()
					.multiplyScalar(long * u)
					.setY(start + long * (fall * u + 0.17 * u * u * u - 0.05 * Math.sin(Math.PI * u)))
			);
			const hang = Math.min(long * 0.42 + 0.22, step * 1.9);
			const flat = long * 0.3 + 0.08;
			const normal = way.clone().multiplyScalar(0.75).addScaledVector(UP, 0.55).normalize();
			const lit = [0.34, 0.72, 1.06].map((one) => one * mix(0.78, 1.1, t));
			const below = spine.map((at, n) => [
				g.corner(at.clone().addScaledVector(UP, hang * 0.34), normal, 'spruce', n / 2, 1, lit[n]),
				g.corner(
					at.clone().addScaledVector(UP, -hang * 0.66),
					normal,
					'spruce',
					n / 2,
					0,
					lit[n] * 0.8
				)
			]);
			const above = spine.map((at, n) => [
				g.corner(
					at
						.clone()
						.addScaledVector(side, flat)
						.addScaledVector(UP, -flat * 0.22),
					normal,
					'spruceTop',
					n / 2,
					1,
					lit[n]
				),
				g.corner(
					at
						.clone()
						.addScaledVector(side, -flat)
						.addScaledVector(UP, -flat * 0.22),
					normal,
					'spruceTop',
					n / 2,
					0,
					lit[n]
				)
			]);
			for (const rows of [below, above])
				for (let n = 0; n < 2; n++) g.quad(rows[n][0], rows[n + 1][0], rows[n + 1][1], rows[n][1]);
		}
	}
	// The leader.
	for (const a of [0, 1.57])
		g.card(
			'juniper',
			new Vector3(0, high - 0.7, 0),
			new Vector3(0, 0.95, 0),
			around(a).multiplyScalar(0.2),
			UP
		);
}
/** A bare red trunk and an uneven crown of tufts. */
function pine(g: Growth, high: number, wide: number, bare: number, bend: number) {
	const thick = high * 0.012 + 0.02;
	const trunk = (y: number) => {
		const t = y / high;
		return new Vector3(bend * Math.sin(t * 2.6), y, bend * 0.6 * Math.sin(t * 4 + 1) * t);
	};
	g.wood(
		'pineBark',
		[-0.02, 0.2, 0.45, 0.7, 0.96].map((t) => [trunk(t * high), thick * mix(1.25, 0.28, t)]),
		7,
		1
	);
	const limbs = Math.round(8 + high * 0.62);
	for (let k = 0; k < limbs; k++) {
		const t = (k + g.next() * 0.8) / limbs;
		const y = mix(bare, high * 0.97, t);
		const long = wide * Math.sin(Math.PI * mix(0.24, 0.93, t)) ** 0.8 * g.between(0.6, 1.12);
		const a = k * 2.4 + g.between(-0.4, 0.4);
		const way = around(a);
		const from = trunk(y);
		const end = from
			.clone()
			.addScaledVector(way, long)
			.addScaledVector(UP, long * mix(0.1, 0.9, t) * g.between(0.6, 1.4));
		const middle = from
			.clone()
			.lerp(end, 0.5)
			.addScaledVector(UP, -long * 0.07);
		g.wood(
			'pineBark',
			[
				[from, thick * 0.33],
				[middle, thick * 0.22],
				[end, 0.012]
			],
			3,
			0.85,
			0.6,
			1
		);
		const count = Math.max(2, Math.round(long * 2.1));
		for (let n = 0; n < count; n++) {
			const u = mix(0.42, 1.04, (n + 0.7) / count);
			const size = g.between(0.75, 1.15) * mix(0.62, 1, Math.min(high / 12, 1)) * 1.35;
			const at = from
				.clone()
				.lerp(end, u)
				.add(
					new Vector3(
						g.between(-0.45, 0.45),
						g.between(-0.35, 0.6),
						g.between(-0.45, 0.45)
					).multiplyScalar(size)
				);
			const normal = at
				.clone()
				.sub(trunk(mix(bare, high, 0.5)))
				.normalize()
				.multiplyScalar(0.7)
				.addScaledVector(UP, 0.6)
				.normalize();
			const light = mix(0.62, 1.12, u) * mix(0.75, 1.08, t);
			const turn = g.next() * 3;
			for (const more of [0, 1.05, 2.1]) {
				const right = around(turn + more).multiplyScalar(size * 0.8);
				const up = new Vector3(g.between(-0.2, 0.2), 1, g.between(-0.2, 0.2)).multiplyScalar(size);
				g.card(
					'tuft',
					at.clone().addScaledVector(UP, -size * 0.45),
					up,
					right,
					normal,
					light * 0.72,
					light
				);
			}
		}
	}
	// Dead stubs below the crown.
	for (let k = 0; k < high * 0.35; k++) {
		const from = trunk(mix(high * 0.25, bare, g.next()));
		const end = from
			.clone()
			.addScaledVector(around(g.next() * 6.3), g.between(0.3, 1.1))
			.addScaledVector(UP, g.between(-0.25, 0.1));
		g.wood(
			'darkBark',
			[
				[from, 0.028],
				[end, 0.008]
			],
			3,
			0.8
		);
	}
}
interface Bare {
	bark: Leaf;
	twigs: Leaf;
	high: number;
	/** Where its branches begin, and how long and steep they are. */
	from: number;
	wide: number;
	steep: number;
	branches: number;
	/** How big the cards with twigs are, and how light. */
	card: number;
	light: number;
	lean?: number;
	foot?: Vector3;
	thick?: number;
}
/** A tree without leaves. */
function bare(
	g: Growth,
	{
		bark,
		twigs,
		high,
		from,
		wide,
		steep,
		branches,
		card,
		light,
		lean = 0,
		foot = new Vector3(),
		thick = high * 0.0105 + 0.012
	}: Bare
) {
	const turn = g.next() * 6;
	const trunk = (t: number) =>
		foot
			.clone()
			.addScaledVector(around(turn), lean * t * t + 0.12 * Math.sin(t * 5) * lean)
			.setY(high * t - 0.2);
	g.wood(
		bark,
		[0, 0.2, 0.45, 0.7, 1].map((t) => [trunk(t), Math.max(thick * (1.15 - t), 0.012)]),
		6,
		1
	);
	for (let k = 0; k < branches; k++) {
		const t = mix(from, 0.97, (k + g.next() * 0.7) / branches);
		const long =
			wide * (1.02 - t) ** 0.62 * smooth(from - 0.3, from + 0.18, t) * g.between(0.75, 1.15);
		const way = around(k * 2.4 + g.between(-0.4, 0.4));
		const start = trunk(t);
		const end = start
			.clone()
			.addScaledVector(way, long * Math.cos(steep))
			.addScaledVector(UP, long * Math.sin(steep));
		const middle = start
			.clone()
			.lerp(end, 0.5)
			.addScaledVector(UP, long * 0.09);
		g.wood(
			k % 3 && bark === 'birchBark' ? 'darkBark' : bark,
			[
				[start, thick * 0.42 * (1.1 - t) + 0.008],
				[middle, thick * 0.2 + 0.006],
				[end, 0.007]
			],
			3,
			0.85
		);
		const count = Math.max(2, Math.round((long / card) * 2.1));
		for (let n = 0; n < count; n++) {
			const u = mix(0.35, 1.0, (n + 0.8) / count);
			const at = start.clone().lerp(end, u);
			const size = card * g.between(0.75, 1.15) * mix(1, 0.75, t);
			const right = around(g.next() * 3.14).multiplyScalar(size * 0.52);
			const normal = way.clone().multiplyScalar(0.6).addScaledVector(UP, 0.6).normalize();
			const lit = light * mix(0.8, 1.1, u);
			if (twigs === 'hanging')
				g.card(
					twigs,
					at.clone().addScaledVector(UP, -size * 0.86),
					new Vector3(0, size, 0),
					right,
					normal,
					lit,
					lit
				);
			else
				g.card(
					twigs,
					at.clone().addScaledVector(UP, -size * 0.2),
					new Vector3(way.x * 0.35, 1, way.z * 0.35).multiplyScalar(size),
					right,
					normal,
					lit,
					lit
				);
		}
	}
	if (twigs === 'rising' || high < 6)
		for (const a of [0, 1.57])
			g.card(
				twigs === 'hanging' ? 'rising' : twigs,
				trunk(0.88),
				new Vector3(0, card, 0),
				around(a).multiplyScalar(card * 0.4),
				UP,
				light,
				light
			);
}
/** Three pictures across each other. */
function clump(g: Growth, leaf: Leaf, high: number, wide: number, light = 1) {
	const turn = g.next() * 3;
	for (const more of [0, 1.05, 2.1]) {
		const a = turn + more;
		g.card(
			leaf,
			new Vector3(g.between(-0.1, 0.1) * wide, -0.03, g.between(-0.1, 0.1) * wide),
			new Vector3(0, high, 0),
			around(a).multiplyScalar(wide / 2),
			UP,
			light * 0.75,
			light
		);
	}
}
function cap(g: Growth, at: Vector3, wide: number, high: number) {
	const top = g.corner(at.clone().addScaledVector(UP, high), UP, 'plain', 0.5, 0.5, SNOW);
	const rim = Array.from({ length: 10 }, (_, k) => {
		const way = around((k / 9) * Math.PI * 2);
		return g.corner(
			at
				.clone()
				.addScaledVector(way, wide)
				.addScaledVector(UP, high * 0.35),
			way.multiplyScalar(0.5).addScaledVector(UP, 0.8),
			'plain',
			0.5,
			0.5,
			SNOW
		);
	});
	for (let k = 0; k < 9; k++) g.quad(top, rim[k + 1], rim[k], top);
}

/** All of them, in the order of `FORMS`. */
const SHAPES: Record<TreeKind, ((g: Growth) => void)[]> = {
	spruce: [
		(g) => spruce(g, 19, 2.5, 1.5, 0.62),
		(g) => spruce(g, 12, 2.25, 0.5, 0.55),
		(g) => spruce(g, 16, 3.5, 0.9, 0.66),
		(g) => spruce(g, 4.6, 1.35, 0.15, 0.36),
		(g) => spruce(g, 1.7, 0.62, 0.05, 0.24)
	],
	pine: [
		(g) => pine(g, 18, 2.9, 10.8, 0.25),
		(g) => pine(g, 15, 3.5, 7.4, 0.8),
		(g) => pine(g, 10.5, 2.1, 4.2, 0.15),
		(g) => pine(g, 3.6, 1.15, 0.5, 0.05)
	],
	birch: [
		(g) =>
			bare(g, {
				bark: 'birchBark',
				twigs: 'hanging',
				high: 15,
				from: 0.28,
				wide: 4.6,
				steep: 0.72,
				branches: 19,
				card: 2.7,
				light: 1,
				lean: 0.7
			}),
		(g) => {
			for (const [x, lean] of [
				[-0.25, 1.6],
				[0.25, 1.2]
			])
				bare(g, {
					bark: 'birchBark',
					twigs: 'hanging',
					high: 12 + x * 3,
					from: 0.32,
					wide: 3.4,
					steep: 0.8,
					branches: 12,
					card: 2.3,
					light: 1,
					lean,
					foot: new Vector3(x, 0, x * 0.4)
				});
		},
		(g) =>
			bare(g, {
				bark: 'birchBark',
				twigs: 'hanging',
				high: 11,
				from: 0.42,
				wide: 2.3,
				steep: 0.95,
				branches: 13,
				card: 1.7,
				light: 1,
				lean: 0.5
			}),
		(g) =>
			bare(g, {
				bark: 'darkBark',
				twigs: 'rising',
				high: 3.6,
				from: 0.18,
				wide: 1.2,
				steep: 1.0,
				branches: 9,
				card: 1.0,
				light: 0.95,
				lean: 0.2
			})
	],
	aspen: [
		(g) =>
			bare(g, {
				bark: 'grayBark',
				twigs: 'rising',
				high: 14,
				from: 0.42,
				wide: 3.1,
				steep: 0.75,
				branches: 16,
				card: 2.1,
				light: 1.15,
				lean: 0.35
			})
	],
	alder: [
		(g) => {
			for (const [x, z, lean] of [
				[-0.3, 0, 1.1],
				[0.28, 0.1, 1.5],
				[0, -0.3, 0.9]
			])
				bare(g, {
					bark: 'darkBark',
					twigs: 'rising',
					high: 9.5 + x * 3,
					from: 0.3,
					wide: 2.3,
					steep: 0.6,
					branches: 10,
					card: 1.7,
					light: 0.75,
					lean,
					foot: new Vector3(x, 0, z)
				});
		}
	],
	juniper: [
		(g) => {
			for (let k = 0; k < 9; k++) {
				const a = (k / 9) * Math.PI * 2;
				const out = around(a).multiplyScalar(k % 3 ? 0.24 : 0.08);
				g.card(
					'juniper',
					out,
					new Vector3(out.x * 0.3, g.between(1.3, 2.2), out.z * 0.3),
					around(a + 1.57 + g.between(-0.4, 0.4)).multiplyScalar(0.42),
					around(a).addScaledVector(UP, 0.7).normalize(),
					0.6,
					1.05
				);
			}
		}
	],
	dead: [
		(g) => {
			g.wood(
				'grayBark',
				[
					[new Vector3(0, -0.3, 0), 0.19],
					[new Vector3(0.05, 3, 0), 0.15],
					[new Vector3(0.1, 7.4, 0.05), 0.09],
					[new Vector3(0.16, 8.1, 0.05), 0.02]
				],
				7,
				1
			);
			for (let k = 0; k < 11; k++) {
				const from = new Vector3(0.06, g.between(2.5, 7.4), 0);
				const end = from
					.clone()
					.addScaledVector(around(k * 2.4), g.between(0.4, 1.5))
					.addScaledVector(UP, g.between(-0.2, 0.5));
				g.wood(
					'grayBark',
					[
						[from, 0.045],
						[end, 0.012]
					],
					4,
					0.95
				);
			}
		},
		(g) => {
			g.wood(
				'grayBark',
				[
					[new Vector3(0, -0.3, 0), 0.16],
					[new Vector3(0, 6, 0), 0.09],
					[new Vector3(0, 12.5, 0), 0.015]
				],
				6,
				0.85
			);
			for (let y = 1.6; y < 12; y += 0.42) {
				const long = 1.7 * (1 - y / 13.5) + 0.15;
				for (let k = 0; k < 3; k++) {
					const way = around(y * 5 + k * 2.1 + g.next());
					const end = new Vector3(0, y - long * 0.4, 0).addScaledVector(
						way,
						long * g.between(0.6, 1.1)
					);
					g.wood(
						'grayBark',
						[
							[new Vector3(0, y, 0), 0.02],
							[end, 0.006]
						],
						3,
						0.7
					);
				}
			}
		}
	],
	stump: [
		(g) => {
			g.wood(
				'darkBark',
				[
					[new Vector3(0, -0.15, 0), 0.3],
					[new Vector3(0, 0.12, 0), 0.215],
					[new Vector3(0, 0.42, 0), 0.2]
				],
				9,
				1
			);
			cap(g, new Vector3(0, 0.4, 0), 0.225, 0.17);
		}
	],
	rock: [
		(g) => g.stone(new Vector3(1.05, 0.95, 0.85), 5, '#4d5054'),
		(g) => g.stone(new Vector3(0.72, 0.5, 0.6), 11, '#46494a')
	],
	log: [
		(g) => {
			g.wood(
				'darkBark',
				[
					[new Vector3(-3.2, 0.2, 0), 0.19],
					[new Vector3(0, 0.17, 0.12), 0.16],
					[new Vector3(3.4, 0.2, 0), 0.09]
				],
				7,
				1
			);
			// Snow along its back.
			g.wood(
				'plain',
				[
					[new Vector3(-3.1, 0.29, 0), 0.13],
					[new Vector3(0, 0.25, 0.12), 0.12],
					[new Vector3(3.3, 0.24, 0), 0.07]
				],
				7,
				SNOW
			);
			// Its roots stand up.
			clump(g, 'shrub', 0.01, 0.01);
			g.wood(
				'darkBark',
				[
					[new Vector3(-3.35, -0.1, -0.5), 0.05],
					[new Vector3(-3.3, 0.4, 0), 0.14],
					[new Vector3(-3.4, 0.95, 0.45), 0.03]
				],
				4,
				0.8
			);
		}
	],
	shrub: [(g) => clump(g, 'shrub', 0.6, 1.15, 1.35)],
	grass: [(g) => clump(g, 'grass', 0.62, 0.8)],
	reed: [(g) => clump(g, 'reed', 1.7, 1.5)]
};
/** From how far on each is a picture, or gone if it's small, and over how many meters it changes. */
const NEAR = 54;
const FADE = 12;
/** Taller ones have a picture for far away. */
const TALL = 3;
const LOW: Partial<Record<TreeKind, number>> = {
	rock: 90,
	log: 60,
	stump: 60,
	reed: 80,
	juniper: 90
};

/** Fades each one by its distance from the car, dot by dot, and keeps thin twigs from vanishing far away. */
const fade =
	(eye: { value: Vector3 }, range: { value: number }, way: 'near' | 'far') =>
	(shader: WebGLProgramParametersWithUniforms) => {
		shader.uniforms.eye = eye;
		shader.uniforms.range = range;
		shader.vertexShader = shader.vertexShader
			.replace(
				'#include <common>',
				'#include <common>\nuniform vec3 eye; uniform float range; varying float seen;'
			)
			.replace(
				'#include <begin_vertex>',
				`#include <begin_vertex>
			seen = smoothstep(range + ${(FADE / 2).toFixed(1)}, range - ${(FADE / 2).toFixed(1)}, distance(instanceMatrix[3].xz, eye.xz));
			${way === 'far' ? 'seen = -seen;' : ''}`
			);
		shader.fragmentShader = shader.fragmentShader
			.replace('#include <common>', '#include <common>\nvarying float seen;')
			.replace(
				'#include <map_fragment>',
				`float dots = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
			${way === 'far' ? 'if (dots < -seen) discard;' : 'if (dots >= seen) discard;'}
			#include <map_fragment>
			${
				way === 'far'
					? 'diffuseColor.rgb /= max(sampledDiffuseColor.a, 0.02);'
					: 'vec2 step1 = fwidth(vMapUv) * 2048.0; diffuseColor.a *= 1.0 + 0.32 * max(0.0, log2(max(step1.x, step1.y)));'
			}`
			)
			// Both sides of a card get the same light.
			.replace(
				'#include <normal_fragment_begin>',
				'#include <normal_fragment_begin>\nnormal = normalize(vNormal);'
			);
	};

interface Kind {
	near: InstancedMesh;
	count: number;
	range: { value: number };
	/** Its picture: where in the big one, and its size in meters. */
	far?: { cell: [number, number, number, number]; wide: number; high: number };
}
/** Pictures in the big one, across and down. */
const [ACROSS, DOWN] = [10, 2];
const [MOST, MOST_FAR] = [900, 9000];

export class Forest {
	readonly group = new Group();
	readonly #map: DataTexture;
	readonly #pictures: WebGLRenderTarget;
	readonly #kinds = new Map<string, Kind>();
	readonly #far: InstancedMesh;
	readonly #cells: InstancedBufferAttribute;
	readonly #eye = { value: new Vector3() };
	readonly #materials: MeshLambertMaterial[] = [];
	#last = new Vector3(Infinity, 0, 0);
	#looked = new Vector3();
	#mirrored = 0;
	#trees: Iterable<readonly Tree[]> = [];

	constructor(renderer: WebGLRenderer) {
		this.#map = leaves();
		this.#pictures = new WebGLRenderTarget(2040, 1024, {
			type: HalfFloatType,
			samples: 4,
			generateMipmaps: true,
			minFilter: LinearMipmapLinearFilter,
			magFilter: LinearFilter
		});
		const scene = new Scene();
		const flat = new MeshBasicMaterial({
			map: this.#map,
			vertexColors: true,
			alphaTest: 0.4,
			side: DoubleSide
		});
		const camera = new OrthographicCamera();
		const before = {
			clear: renderer.getClearColor(new Color()),
			alpha: renderer.getClearAlpha(),
			auto: renderer.autoClear
		};
		renderer.setClearColor('#000000', 0);
		renderer.setRenderTarget(this.#pictures);
		renderer.clear();
		renderer.autoClear = false;
		let nth = 0;
		for (const kind of Object.keys(FORMS) as TreeKind[])
			SHAPES[kind].forEach((shape, form) => {
				const g = new Growth(random(kind.length * 31 + form * 7 + kind.charCodeAt(0)));
				shape(g);
				const geometry = g.done();
				geometry.computeBoundingBox();
				const { min, max } = geometry.boundingBox!;
				const tall = max.y > TALL;
				const range = { value: LOW[kind] ?? (tall ? NEAR : 44) };
				const material = new MeshLambertMaterial({
					map: this.#map,
					vertexColors: true,
					alphaTest: 0.42,
					side: DoubleSide
				});
				material.onBeforeCompile = fade(this.#eye, range, 'near');
				material.customProgramCacheKey = () => 'tree-near';
				this.#materials.push(material);
				const near = new InstancedMesh(geometry, material, MOST);
				near.instanceMatrix.setUsage(DynamicDrawUsage);
				near.frustumCulled = false;
				near.count = 0;
				this.group.add(near);
				const made: Kind = { near, count: 0, range };
				if (tall) {
					const half = Math.max(-min.x, max.x, -min.z, max.z);
					const [i, j] = [nth % ACROSS, Math.floor(nth / ACROSS)];
					nth++;
					const mesh = new Mesh(geometry, flat);
					scene.add(mesh);
					Object.assign(camera, {
						left: -half,
						right: half,
						bottom: 0,
						top: max.y,
						near: 0.1,
						far: 60
					});
					camera.position.set(0, 0, 30);
					camera.updateProjectionMatrix();
					this.#pictures.viewport.set(
						(i * 2040) / ACROSS,
						(j * 1024) / DOWN,
						2040 / ACROSS,
						1024 / DOWN
					);
					renderer.setRenderTarget(this.#pictures);
					renderer.render(scene, camera);
					mesh.removeFromParent();
					made.far = {
						cell: [(i + 0.01) / ACROSS, (j + 0.002) / DOWN, 0.98 / ACROSS, 0.996 / DOWN],
						wide: half * 2,
						high: max.y
					};
				}
				this.#kinds.set(`${kind}${form}`, made);
			});
		renderer.setRenderTarget(null);
		renderer.setClearColor(before.clear, before.alpha);
		renderer.autoClear = before.auto;
		flat.dispose();

		const quad = new BufferGeometry();
		quad.setAttribute(
			'position',
			new BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3)
		);
		quad.setAttribute(
			'normal',
			new BufferAttribute(
				new Float32Array(12).map((_, k) => (k % 3 === 1 ? 1 : 0)),
				3
			)
		);
		quad.setAttribute('uv', new BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2));
		quad.setIndex([0, 1, 2, 0, 2, 3]);
		this.#cells = new InstancedBufferAttribute(new Float32Array(MOST_FAR * 4), 4);
		this.#cells.setUsage(DynamicDrawUsage);
		quad.setAttribute('cell', this.#cells);
		const material = new MeshLambertMaterial({
			map: this.#pictures.texture,
			alphaTest: 0.36,
			side: DoubleSide
		});
		const fades = fade(this.#eye, { value: NEAR }, 'far');
		material.onBeforeCompile = (shader) => {
			fades(shader);
			// Each picture turns to whoever looks, around its trunk.
			shader.vertexShader = shader.vertexShader
				.replace('#include <common>', '#include <common>\nattribute vec4 cell;')
				.replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = cell.xy + uv * cell.zw;')
				.replace(
					'#include <beginnormal_vertex>',
					`vec2 to = normalize(cameraPosition.xz - instanceMatrix[3].xz);
					vec3 objectNormal = normalize(vec3(to.x * 0.5 + to.y * position.x, 0.55, to.y * 0.5 - to.x * position.x));`
				)
				.replace(
					'#include <begin_vertex>',
					'#include <begin_vertex>\ntransformed = vec3(to.y * position.x, position.y, -to.x * position.x);'
				);
		};
		material.customProgramCacheKey = () => 'tree-far';
		this.#materials.push(material);
		this.#far = new InstancedMesh(quad, material, MOST_FAR);
		this.#far.instanceMatrix.setUsage(DynamicDrawUsage);
		this.#far.frustumCulled = false;
		this.#far.count = 0;
		this.group.add(this.#far);
	}

	/** What stands on the land now. */
	plant(trees: Iterable<readonly Tree[]>) {
		this.#trees = trees;
		this.#last.x = Infinity;
	}
	/** How much of what's behind shows, in mirrors or on the reversing camera: the cosine of how far to its sides, or 0 for nothing. */
	set mirrored(wide: number) {
		if (wide !== this.#mirrored) this.#last.x = Infinity;
		this.#mirrored = wide;
	}
	/** Sorts them anew after some meters or a turn. `look` is where the camera looks. */
	step(eye: Vector3, look: Vector3) {
		this.#eye.value.copy(eye);
		if (this.#last.distanceToSquared(eye) < 9 && this.#looked.dot(look) > 0.985) return;
		this.#last.copy(eye);
		this.#looked.copy(look);
		for (const one of this.#kinds.values()) one.count = 0;
		const flat = Math.hypot(look.x, look.z) || 1;
		const [lx, lz] = [look.x / flat, look.z / flat];
		const far = this.#far.instanceMatrix.array;
		const cells = this.#cells.array;
		let away = 0;
		for (const trees of this.#trees)
			for (const { kind, form, x, y, z, size, wide, turn } of trees) {
				const [dx, dz] = [x - eye.x, z - eye.z];
				const distance = Math.hypot(dx, dz);
				// Nobody sees what's beside or behind them, but for its light.
				const ahead = dx * lx + dz * lz;
				if (
					distance > 25 &&
					ahead < distance * 0.3 &&
					!(this.#mirrored && ahead < distance * -this.#mirrored)
				)
					continue;
				const one = this.#kinds.get(`${kind}${form}`)!;
				if (distance < one.range.value + FADE / 2 + 4 && one.count < MOST) {
					const [sin, cos] = [Math.sin(turn) * size * wide, Math.cos(turn) * size * wide];
					one.near.instanceMatrix.array.set(
						[cos, 0, -sin, 0, 0, size, 0, 0, sin, 0, cos, 0, x, y, z, 1],
						one.count++ * 16
					);
				}
				if (one.far && distance > NEAR - FADE / 2 - 4 && away < MOST_FAR) {
					const { cell, wide: across, high } = one.far;
					const w = across * size * wide;
					far.set([w, 0, 0, 0, 0, high * size, 0, 0, 0, 0, w, 0, x, y, z, 1], away * 16);
					// Every other one is mirrored.
					if (turn > 3.14) cells.set([cell[0] + cell[2], cell[1], -cell[2], cell[3]], away * 4);
					else cells.set(cell, away * 4);
					away++;
				}
			}
		const send = (what: InstancedBufferAttribute, count: number) => {
			what.clearUpdateRanges();
			what.addUpdateRange(0, count * what.itemSize);
			what.needsUpdate = true;
		};
		for (const { near, count } of this.#kinds.values()) {
			near.count = count;
			near.visible = count > 0;
			if (count) send(near.instanceMatrix, count);
		}
		this.#far.count = away;
		send(this.#far.instanceMatrix as InstancedBufferAttribute, away);
		send(this.#cells, away);
	}
	/** For the look from the console: how many of each stand near, and how many far. */
	get counts() {
		return {
			near: [...this.#kinds].map(([name, { count }]) => `${name} ${count}`),
			far: this.#far.count
		};
	}
	dispose() {
		this.#map.dispose();
		this.#pictures.dispose();
		for (const { near } of this.#kinds.values()) {
			near.geometry.dispose();
			near.dispose();
		}
		this.#far.geometry.dispose();
		this.#far.dispose();
		for (const one of this.#materials) one.dispose();
	}
}
/** One of each, for a look at them. */
export const everyKind = () =>
	(Object.keys(FORMS) as TreeKind[]).flatMap((kind) =>
		FORMS[kind].map((_, form) => ({ kind, form }))
	);
