/** Draws the rain's drops: beads on the car, streaks in the air, and orange where it should be dry. */
import { BufferAttribute, BufferGeometry, DynamicDrawUsage, Points, ShaderMaterial } from 'three';
import { rgb } from './stage';

export class Drops {
	readonly points: Points<BufferGeometry, ShaderMaterial>;
	readonly #before: BufferAttribute;
	readonly #now: BufferAttribute;
	#since = 0;
	#every = 33;

	constructor(most: number) {
		const geometry = new BufferGeometry();
		this.#before = new BufferAttribute(new Float32Array(most * 4), 4).setUsage(DynamicDrawUsage);
		this.#now = new BufferAttribute(new Float32Array(most * 4), 4).setUsage(DynamicDrawUsage);
		// three.js reads `position` as three numbers, and that's all that the old places need.
		geometry.setAttribute('position', this.#before);
		geometry.setAttribute('now', this.#now);
		geometry.setDrawRange(0, 0);
		const material = new ShaderMaterial({
			transparent: true,
			depthWrite: false,
			uniforms: {
				part: { value: 0 },
				size: { value: 0.006 },
				tall: { value: 800 },
				plane: { value: [0, 0, 0, 1] },
				wind: { value: [0, 0, 0] },
				water: { value: rgb('#8cc4ff') },
				inside: { value: rgb('#ff9a4d') }
			},
			vertexShader: `
				attribute vec4 now;
				uniform float part, size, tall;
				uniform vec4 plane;
				uniform vec3 wind;
				varying float kind;
				varying vec2 way;
				void main() {
					vec4 to = now;
					vec3 at = mix(position, to.xyz, part);
					kind = dot(vec4(at, 1.0), plane) < 0.0 ? 0.0 : to.w;
					vec4 eye = viewMatrix * vec4(at, 1.0);
					gl_Position = projectionMatrix * eye;
					float scale = projectionMatrix[1][1] * tall * 0.5 / max(-eye.z, 0.01);
					vec4 end = projectionMatrix * viewMatrix * vec4(at + wind, 1.0);
					vec2 streak = end.xy / end.w - gl_Position.xy / gl_Position.w;
					way = normalize(streak + vec2(0.0, 1e-5));
					gl_PointSize = kind < 0.5 ? 0.0 : kind < 1.5 ? clamp(0.09 * scale, 4.0, 60.0) : clamp(size * scale, 1.6, 26.0);
					if (kind < 0.5) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
				}`,
			fragmentShader: `
				uniform vec3 water, inside;
				varying float kind;
				varying vec2 way;
				void main() {
					vec2 p = gl_PointCoord * 2.0 - 1.0;
					p.y = -p.y;
					if (kind < 1.5) {
						float along = dot(p, way);
						float aside = abs(p.x * way.y - p.y * way.x);
						float a = smoothstep(0.09, 0.0, aside) * smoothstep(1.0, 0.2, abs(along));
						if (a < 0.02) discard;
						gl_FragColor = vec4(water, a * 0.34);
					} else {
						float r = dot(p, p);
						if (r > 1.0) discard;
						vec3 n = vec3(p, sqrt(1.0 - r));
						float light = 0.5 + 0.5 * max(dot(n, normalize(vec3(-0.3, 0.8, 0.5))), 0.0) + pow(max(dot(n, normalize(vec3(-0.2, 0.6, 0.75))), 0.0), 24.0);
						gl_FragColor = vec4((kind > 2.5 ? inside : water) * light, 0.88);
					}
					#include <colorspace_fragment>
				}`
		});
		this.points = new Points(geometry, material);
		this.points.frustumCulled = false;
		this.points.renderOrder = 30;
	}

	/** New places from the worker. */
	take(from: Float32Array, high: number, time: number) {
		const [before, now] = [this.#before.array as Float32Array, this.#now.array as Float32Array];
		for (let k = 0; k < high * 4; k += 4) {
			// A drop that's new here, or far from where it was, doesn't fly across the picture.
			const fresh =
				!now[k + 3] ||
				!from[k + 3] ||
				Math.abs(from[k + 1] - now[k + 1]) > 0.4 ||
				from[k + 1] > now[k + 1] + 0.05;
			const old = fresh ? from : now;
			before[k] = old[k];
			before[k + 1] = old[k + 1];
			before[k + 2] = old[k + 2];
			now[k] = from[k];
			now[k + 1] = from[k + 1];
			now[k + 2] = from[k + 2];
			now[k + 3] = from[k + 3];
		}
		// Those above are over, so a later one there is new.
		for (let k = high * 4 + 3; k < now.length && now[k]; k += 4) now[k] = 0;
		for (const one of [this.#before, this.#now]) {
			one.clearUpdateRanges();
			one.addUpdateRange(0, high * 4);
			one.needsUpdate = true;
		}
		this.points.geometry.setDrawRange(0, high);
		this.#every = Math.min(Math.max(time - this.#since, 16), 120);
		this.#since = time;
	}
	/** Between the last two places, so that they glide. */
	draw(time: number, plane: number[], tall: number) {
		const { uniforms } = this.points.material;
		uniforms.part.value = Math.min((time - this.#since) / this.#every, 1);
		uniforms.plane.value = plane;
		uniforms.tall.value = tall;
	}
	set({ size, wind }: { size?: number; wind?: [number, number] }) {
		const { uniforms } = this.points.material;
		if (size) uniforms.size.value = size;
		if (wind) uniforms.wind.value = [wind[0] * 0.01, -0.05, wind[1] * 0.01];
	}
	dispose() {
		this.points.geometry.dispose();
		this.points.material.dispose();
	}
}
