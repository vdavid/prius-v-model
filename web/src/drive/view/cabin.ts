/**
 * The cabin's own light. The sky and the low sun light all things alike, since a shadow for each would be too much for a phone: without this, they
 * shine through roof and doors, and the whole inside glows. So what lies in the cabin gets only the share that comes in by the windows, less the
 * further down it is. That goes by place and not by part, since a material's shapes inside and outside are drawn together.
 */
import { Matrix4, Mesh, MeshStandardMaterial, type Object3D } from 'three';

/** What's seen through lies at the cabin's edge, and is never in its shade. */
const OUTSIDE = /^(glass|lamp)/;
/** So does the paint of the outside. But the bare floor has it, too, since the game goes without the carpet, and its clear coat mirrors the sky. */
const PAINT = /^paint-car/;

const PLACE = `vec4 within = vec4(transformed, 1.0);
	#ifdef USE_BATCHING
		within = batchingMatrix * within;
	#endif
	#ifdef USE_INSTANCING
		within = instanceMatrix * within;
	#endif
	vWithin = (cabinFrom * modelMatrix * within).xyz;`;
/** In the car's own meters: up from the ground, front from midway between the axles. Sides and windshield lean in, and the edges are soft. */
const SHADE = `float wide = 0.8 - 0.42 * max(vWithin.y - 0.95, 0.0);
	float front = 1.3 - 2.2 * max(vWithin.y - 1.0, 0.0);
	float shut = smoothstep(0.0, 0.05, wide - abs(vWithin.x)) * smoothstep(0.0, 0.08, front - vWithin.z) *
		smoothstep(-2.1, -2.0, vWithin.z) * smoothstep(0.15, 0.2, vWithin.y) * smoothstep(1.5, 1.48, vWithin.y);
	#ifdef CABIN_PAINT
		shut *= smoothstep(0.85, 0.75, vWithin.y) * smoothstep(1.15, 1.05, vWithin.z);
	#endif
	float deep = mix(0.08, 1.0, smoothstep(0.4, 1.0, vWithin.y));
	float gets = mix(1.0, cabinSky * deep, shut);
	reflectedLight.indirectDiffuse *= gets;
	reflectedLight.indirectSpecular *= gets;
	float shines = mix(1.0, cabinSun * deep, shut);
	reflectedLight.directDiffuse *= shines;
	reflectedLight.directSpecular *= shines;
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect *= gets;
		clearcoatSpecularDirect *= shines;
	#endif`;

export class Cabin {
	readonly #from = { value: new Matrix4() };
	readonly #sky = { value: 1 };
	readonly #sun = { value: 1 };
	readonly #known = new Set<MeshStandardMaterial>();

	/** For all materials below `car`. Again after more parts came. */
	shade(car: Object3D) {
		car.traverse((one) => {
			if (!(one instanceof Mesh)) return;
			for (const material of [one.material].flat()) {
				if (!(material instanceof MeshStandardMaterial) || OUTSIDE.test(material.name)) continue;
				if (this.#known.has(material)) continue;
				this.#known.add(material);
				const [before, key] = [material.onBeforeCompile, material.customProgramCacheKey()];
				material.onBeforeCompile = (shader, renderer) => {
					before.call(material, shader, renderer);
					Object.assign(shader.uniforms, {
						cabinFrom: this.#from,
						cabinSky: this.#sky,
						cabinSun: this.#sun
					});
					shader.vertexShader = shader.vertexShader
						.replace(
							'#include <common>',
							'#include <common>\nuniform mat4 cabinFrom;\nvarying vec3 vWithin;'
						)
						.replace('#include <project_vertex>', `#include <project_vertex>\n${PLACE}`);
					shader.fragmentShader = shader.fragmentShader
						.replace(
							'#include <common>',
							'#include <common>\nuniform float cabinSky;\nuniform float cabinSun;\nvarying vec3 vWithin;'
						)
						.replace('#include <aomap_fragment>', `#include <aomap_fragment>\n${SHADE}`);
				};
				if (PAINT.test(material.name)) material.defines = { ...material.defines, CABIN_PAINT: '' };
				material.customProgramCacheKey = () => `${key} cabin`;
				material.needsUpdate = true;
			}
		});
	}
	/** How much of the sky's light and of the sun's gets in, from 0 to 1. */
	light({ sky, sun }: { sky: number; sun: number }) {
		this.#sky.value = sky;
		this.#sun.value = sun;
	}
	/** Once per picture, when the car has moved. */
	follow(car: Object3D) {
		this.#from.value.copy(car.matrixWorld).invert();
	}
}
