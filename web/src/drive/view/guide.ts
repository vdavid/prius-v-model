/**
 * What shows the way on a trip, and isn't there in the real world: green chevrons on the road at junctions and ramps, and a glowing mark where to
 * park. Both lie on the road like paint, so they follow its bends and its height, and other cars hide them. Shape says it all, and color only helps.
 */
import {
	BufferAttribute,
	BufferGeometry,
	Color,
	CylinderGeometry,
	DoubleSide,
	Group,
	Mesh,
	ShaderMaterial
} from 'three';
import type { Game } from '../game';
import { middleOf, parking, SPOT } from '../parking';
import { mix, smooth } from '../random';
import type { Route } from '../route';

const GREEN = new Color('#3dffa0');
/** Under it, so that it stands out from snow. */
const DEEP = new Color('#00392a');
/** Half as wide as a chevron is, in meters. */
const HALF = 1.15;
/** Above the road. */
const UP = 0.045;
/** How fast chevrons flow, in m/s, and how long one breath of the parking mark takes, in seconds. */
const [FLOWS, BREATHES] = [2.6, 2.8];
/** Around the parking mark, for its glow. */
const MORE = 0.7;

const vertex = `
	attribute vec3 spot;
	varying vec3 vSpot;
	void main() {
		vSpot = spot;
		gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
	}`;
const ends = `
	#include <tonemapping_fragment>
	#include <colorspace_fragment>`;

/** A piece of the road's surface, with each corner's place: across, along, and a third number of one's own. */
function strip(
	route: Route,
	from: number,
	to: number,
	step: number,
	across: number[],
	middle: (s: number) => number,
	third: (s: number) => number,
	along: (s: number) => number
) {
	const steps = Math.max(Math.round((to - from) / step), 1);
	const start = route.at(from);
	const [at, spot, index]: number[][] = [[], [], []];
	for (let k = 0; k <= steps; k++) {
		const s = mix(from, to, k / steps);
		for (const off of across) {
			const { x, y, z } = route.place(s, middle(s) + off);
			at.push(x - start.x, y + UP - start.y, z - start.z);
			spot.push(off, along(s), third(s));
		}
		if (!k) continue;
		const wide = across.length;
		for (let j = 0; j < wide - 1; j++) {
			const [a, b] = [(k - 1) * wide + j, k * wide + j];
			index.push(a, b, a + 1, a + 1, b, b + 1);
		}
	}
	const geometry = new BufferGeometry();
	geometry.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
	geometry.setAttribute('spot', new BufferAttribute(new Float32Array(spot), 3));
	geometry.setIndex(index);
	const mesh = new Mesh(geometry);
	mesh.position.set(start.x, start.y, start.z);
	return mesh;
}
const lies = (fragmentShader: string, uniforms: ShaderMaterial['uniforms']) =>
	new ShaderMaterial({
		vertexShader: vertex,
		fragmentShader: fragmentShader + ends + '}',
		uniforms: { green: { value: GREEN }, deep: { value: DEEP }, ...uniforms },
		transparent: true,
		depthWrite: false,
		side: DoubleSide,
		polygonOffset: true,
		polygonOffsetFactor: -4,
		polygonOffsetUnits: -4
	});

export class Guide {
	readonly group = new Group();
	readonly #route: Route;
	/** Where the car is, and how far the chevrons have flowed. */
	readonly #here = { value: 0 };
	readonly #flown = { value: 0 };
	readonly #seen = { value: 0 };
	readonly #full = { value: 0 };
	readonly #breath = { value: 1 };
	readonly #light = { value: 0 };
	readonly #arrows: { mesh: Mesh; from: number; to: number; seen: number }[];
	readonly #mark: Mesh;
	readonly #column: Mesh;
	#last = 0;

	constructor(route: Route) {
		this.#route = route;
		// 6 m from one to the next. Its arms point back, and its edge is soft.
		const chevrons = lies(
			`varying vec3 vSpot;
			uniform vec3 green, deep;
			uniform float here, flown, seen;
			void main() {
				float side = abs(vSpot.x), ahead = vSpot.y - here;
				float along = mod(vSpot.y + side * 1.25 - flown, 6.0);
				float off = max(abs(along - 2.0) - 0.55, side - 1.0);
				float soft = fwidth(off) + 0.02;
				float body = 1.0 - smoothstep(-soft, soft, off);
				float glow = exp(-max(off, 0.0) * 5.5) * smoothstep(${HALF}, 0.95, side);
				float shows = vSpot.z * smoothstep(seen, seen * 0.72, ahead) * smoothstep(-9.0, -1.0, ahead);
				vec3 color = mix(deep, green * 1.5, max(body, glow * 0.45));
				gl_FragColor = vec4(color, shows * max(body * 0.97, glow * 0.6));`,
			{ here: this.#here, flown: this.#flown, seen: this.#seen }
		);
		const wide = [-HALF, -HALF / 2, 0, HALF / 2, HALF];
		this.#arrows = route.turns.map(({ from, to, seen }) => {
			const mesh = strip(
				route,
				from,
				to,
				1,
				wide,
				(s) => -route.lane(s),
				(s) => smooth(from, from + 9, s) * smooth(to, to - 9, s),
				(s) => s
			);
			mesh.material = chevrons;
			mesh.visible = false;
			this.group.add(mesh);
			return { mesh, from, to, seen };
		});

		const { s, d } = middleOf(route.goal);
		const [long, half] = [SPOT.long + MORE, SPOT.wide + MORE];
		this.#mark = strip(
			route,
			s - long,
			s + long,
			1,
			[-half, 0, half],
			() => d,
			() => 1,
			(at) => at - s
		);
		this.#mark.material = lies(
			`varying vec3 vSpot;
			uniform vec3 green, deep;
			uniform float full, breath, light;
			void main() {
				vec2 to = abs(vSpot.xy) - vec2(${SPOT.wide}, ${SPOT.long}) + 0.35;
				float off = length(max(to, 0.0)) + min(max(to.x, to.y), 0.0) - 0.35;
				float soft = fwidth(off) + 0.02;
				float line = 1.0 - smoothstep(0.08 - soft, 0.08 + soft, abs(off));
				float glow = exp(-abs(off) * 4.5) * smoothstep(${MORE}, 0.3, off);
				float inner = smoothstep(0.05, -0.1, off);
				float fill = inner * mix(0.1 * breath, 0.42, full);
				float all = max(max(line, glow * mix(0.35, 0.6, breath)), fill);
				gl_FragColor = vec4(mix(deep, green * 1.25, max(line, 0.75 * inner + glow * 0.4)), light * all);`,
			{ full: this.#full, breath: this.#breath, light: this.#light }
		);
		const column = new CylinderGeometry(1, 1, 1, 40, 1, true).translate(0, 0.5, 0);
		this.#column = new Mesh(
			column,
			new ShaderMaterial({
				vertexShader: `varying float high;
					varying float faces;
					void main() {
						high = position.y;
						vec4 at = modelViewMatrix * vec4(position, 1.0);
						faces = abs(dot(normalize(normalMatrix * normal), normalize(at.xyz)));
						gl_Position = projectionMatrix * at;
					}`,
				fragmentShader: `varying float high;
					varying float faces;
					uniform vec3 green;
					uniform float breath, shows;
					void main() {
						float up = 1.0 - high;
						gl_FragColor = vec4(green * 1.3, shows * up * up * mix(0.42, 0.68, breath) * smoothstep(0.0, 0.5, faces));
					${ends}}`,
				uniforms: { green: { value: GREEN }, breath: this.#breath, shows: { value: 0 } },
				transparent: true,
				depthWrite: false,
				side: DoubleSide
			})
		);
		const { x, y, z, heading } = route.place(s, d);
		this.#column.position.set(x, y, z);
		this.#column.rotation.y = heading;
		this.#column.scale.set(SPOT.wide, 8, SPOT.long);
		this.group.add(this.#mark, this.#column);
	}
	/** `still`: nothing flows or breathes. */
	step(game: Game, time: number, still: boolean) {
		const route = this.#route;
		this.group.visible = game.route === route;
		const passed = Math.min(Math.max(time - this.#last, 0), 0.1);
		this.#last = time;
		if (!this.group.visible) return;
		const { s } = game;
		this.#here.value = s;
		this.#flown.value = still ? 0 : (time * FLOWS) % 6;
		for (const { mesh, from, to, seen } of this.#arrows) {
			mesh.visible = s > from - seen && s < to + 9;
			if (mesh.visible) this.#seen.value = seen;
		}
		const { away, inside } = parking(game, route);
		const { uniforms } = this.#column.material as ShaderMaterial;
		this.#full.value += (Number(inside) - this.#full.value) * (1 - Math.exp(-passed / 0.25));
		const breath = still ? 0.7 : 0.5 + 0.5 * Math.cos((time / BREATHES) * Math.PI * 2);
		this.#breath.value = mix(breath, 1, this.#full.value);
		const near = smooth(150, 80, away);
		this.#light.value = near * mix(mix(0.72, 1, breath), 1, this.#full.value);
		// One drives into it, so it's gone by then.
		uniforms.shows.value = near * smooth(5, 16, away);
		this.#mark.visible = near > 0;
		this.#column.visible = uniforms.shows.value > 0;
	}
	/** What shows right now, for `pnpm smoke`. */
	shows() {
		const { visible } = this.group;
		return {
			arrows: visible && this.#arrows.some(({ mesh }) => mesh.visible),
			mark: visible && this.#mark.visible,
			full: this.#full.value
		};
	}
	dispose() {
		this.group.removeFromParent();
		for (const one of [...this.#arrows.map(({ mesh }) => mesh), this.#mark, this.#column]) {
			one.geometry.dispose();
			(one.material as ShaderMaterial).dispose();
		}
	}
}
