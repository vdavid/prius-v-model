/** The evening: a sky with the last light in it, what the car's paint mirrors, and falling snow. */
import {
	BackSide,
	BufferAttribute,
	BufferGeometry,
	Color,
	Mesh,
	Points,
	PMREMGenerator,
	Scene,
	ShaderMaterial,
	SphereGeometry,
	Vector3,
	type WebGLRenderer,
	type WebGLRenderTarget
} from 'three';
import { random } from '../random';

/** A time of the day: `haze` is what everything far away fades into, and `sun` where it is below the horizon, on the map. */
export interface Hour {
	haze: string;
	middle: string;
	high: string;
	glow: string;
	sun: Vector3;
	/** 0 to 1: how many stars are left. */
	stars: number;
	/** What the sky throws on the land, from above and back up from the snow. */
	above: string;
	below: string;
	light: number;
	last: number;
	/** And what gets into the cabin by the windows, of the sky's light and of the sun's: `cabin.ts`. */
	cabin: { sky: number; sun: number };
}
const evening: Hour = {
	haze: '#3b4a5f',
	middle: '#22364f',
	high: '#0a1322',
	glow: '#e08a52',
	// To the left of where the road leads.
	sun: new Vector3(0.62, 0, 0.78).normalize(),
	stars: 1,
	above: '#a3b2c8',
	below: '#4a515c',
	light: 2.3,
	last: 0.3,
	cabin: { sky: 0.7, sun: 0.5 }
};
/** The route is one short afternoon in late December: a low sun on the way there, and dusk on the way back, some 12° further to the west. */
export const HOURS = {
	evening,
	there: {
		haze: '#93a3b8',
		middle: '#6c8db5',
		high: '#36598c',
		glow: '#ffc58a',
		sun: new Vector3(-0.89, 0, -0.45).normalize(),
		stars: 0,
		above: '#d2d9e2',
		below: '#7f838a',
		light: 3.1,
		last: 2.8,
		cabin: { sky: 0.3, sun: 0.06 }
	},
	back: { ...evening, sun: new Vector3(-0.78, 0, -0.63).normalize() }
} satisfies Record<string, Hour>;
export type HourName = keyof typeof HOURS;

const sky = (more: number, hour: Hour) =>
	new ShaderMaterial({
		side: BackSide,
		depthWrite: false,
		uniforms: {
			haze: { value: new Color(hour.haze) },
			middle: { value: new Color(hour.middle) },
			high: { value: new Color(hour.high) },
			glow: { value: new Color(hour.glow) },
			sunk: { value: hour.sun },
			stars: { value: hour.stars },
			more: { value: more }
		},
		vertexShader: `varying vec3 way;
			void main() {
				way = position;
				gl_Position = projectionMatrix * vec4(mat3(modelViewMatrix) * position, 1.0);
				gl_Position.z = gl_Position.w * 0.99999;
			}`,
		fragmentShader: `varying vec3 way;
			uniform vec3 haze, middle, high, glow, sunk;
			uniform float more, stars;
			float star(vec2 at) {
				vec2 cell = floor(at);
				float pick = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
				vec2 off = fract(at) - 0.5 - 0.6 * (vec2(fract(pick * 91.7), fract(pick * 57.3)) - 0.5);
				return step(0.93, pick) * smoothstep(0.09, 0.0, length(off)) * fract(pick * 1234.5);
			}
			void main() {
				vec3 to = normalize(way);
				float up = max(to.y, 0.0);
				vec3 color = mix(haze, middle, smoothstep(0.02, 0.28, up));
				color = mix(color, high, smoothstep(0.2, 0.85, up));
				float near = max(dot(normalize(vec3(to.x, 0.0001, to.z)), sunk), 0.0);
				color += glow * pow(near, 5.0) * exp(-up * 9.0) * smoothstep(-0.02, 0.05, to.y) * 0.62;
				color += stars * vec3(0.75, 0.82, 0.95) * star(vec2(atan(to.x, to.z) * 40.0, to.y * 60.0)) * smoothstep(0.22, 0.6, up);
				if (to.y < 0.0) color = mix(color, haze * 0.55, smoothstep(0.0, -0.25, to.y));
				gl_FragColor = vec4(color * more, 1.0);
				#include <tonemapping_fragment>
				#include <colorspace_fragment>
			}`
	});

export class Sky {
	readonly mesh = new Mesh(new SphereGeometry(1, 48, 24), sky(1, evening));
	readonly #renderer: WebGLRenderer;
	/** What paint mirrors, by hour. Made when it's needed first. */
	readonly #lights = new Map<HourName, WebGLRenderTarget>();
	#hour: HourName = 'evening';

	constructor(renderer: WebGLRenderer) {
		this.#renderer = renderer;
		this.mesh.frustumCulled = false;
		this.mesh.renderOrder = -100;
	}
	set hour(name: HourName) {
		this.#hour = name;
		const { uniforms } = this.mesh.material;
		const { haze, middle, high, glow, sun, stars } = HOURS[name];
		for (const [key, color] of Object.entries({ haze, middle, high, glow }))
			(uniforms[key].value as Color).set(color);
		uniforms.sunk.value = sun;
		uniforms.stars.value = stars;
	}
	get light() {
		const known = this.#lights.get(this.#hour);
		if (known) return known.texture;
		// The paint is black: it shows what it mirrors, so it gets a brighter evening.
		const room = new Scene();
		const dome = new Mesh(this.mesh.geometry, sky(1.5, HOURS[this.#hour]));
		dome.scale.setScalar(50);
		// Each direction counts, wherever the dome's middle is.
		dome.frustumCulled = false;
		room.add(dome);
		const maker = new PMREMGenerator(this.#renderer);
		const made = maker.fromScene(room, 0, 0.1, 100, { size: 256 });
		maker.dispose();
		dome.material.dispose();
		this.#lights.set(this.#hour, made);
		return made.texture;
	}
	dispose() {
		this.mesh.geometry.dispose();
		this.mesh.material.dispose();
		for (const one of this.#lights.values()) one.dispose();
	}
}

/** Flakes in a box around the camera. One that leaves it on one side comes back on the other. */
const ROOM = new Vector3(36, 16, 60);
export class Snowfall {
	readonly mesh: Points<BufferGeometry, ShaderMaterial>;
	readonly #fallen = new Vector3();

	constructor(count = 2600) {
		const next = random(9);
		const at = new Float32Array(count * 3).map(() => next());
		const geometry = new BufferGeometry();
		geometry.setAttribute('position', new BufferAttribute(at, 3));
		const material = new ShaderMaterial({
			transparent: true,
			depthWrite: false,
			uniforms: {
				room: { value: ROOM },
				off: { value: new Vector3() },
				eye: { value: new Vector3() },
				much: { value: 0 },
				sharp: { value: 1 }
			},
			vertexShader: `uniform vec3 room, off, eye; uniform float much, sharp; varying float seen;
				void main() {
					vec3 from = fract(position + off) * room - 0.5 * room;
					vec4 at = viewMatrix * vec4(eye + from, 1.0);
					float far = -at.z;
					seen = step(fract(position.x * 7.13 + position.y * 3.7), much) * smoothstep(0.6, 2.5, far) * smoothstep(30.0, 14.0, far);
					gl_Position = projectionMatrix * at;
					gl_PointSize = seen > 0.0 ? clamp(sharp * 0.035 / far, 1.0, 9.0) : 0.0;
				}`,
			fragmentShader: `varying float seen;
				void main() {
					float far = length(gl_PointCoord - 0.5) * 2.0;
					gl_FragColor = vec4(0.72, 0.79, 0.88, (1.0 - far * far) * seen * 0.75);
					if (gl_FragColor.a < 0.02) discard;
					#include <colorspace_fragment>
				}`
		});
		this.mesh = new Points(geometry, material);
		this.mesh.frustumCulled = false;
		this.mesh.renderOrder = 40;
	}
	/** `tall`: how many pixels a meter has, one meter away. */
	step(dt: number, eye: Vector3, much: number, tall: number) {
		const { uniforms } = this.mesh.material;
		this.mesh.visible = much > 0.01;
		if (!this.mesh.visible) return;
		this.#fallen.x += 0.7 * dt;
		this.#fallen.y -= 1.5 * dt;
		// Flakes hang in the air, and the car drives through them.
		uniforms.off.value.copy(this.#fallen).sub(eye).divide(ROOM);
		for (const axis of ['x', 'y', 'z'] as const) uniforms.off.value[axis] %= 1;
		uniforms.off.value.addScalar(1);
		uniforms.eye.value.copy(eye);
		uniforms.much.value = much;
		uniforms.sharp.value = tall;
	}
	dispose() {
		this.mesh.geometry.dispose();
		this.mesh.material.dispose();
	}
}
