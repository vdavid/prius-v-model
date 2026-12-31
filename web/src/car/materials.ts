/** The car's materials for a dark studio. The files bring the light ones of materials/, by name, and what mirrors gets its own here. */
import {
	Color,
	DoubleSide,
	MeshPhysicalMaterial,
	MeshStandardMaterial,
	type Material,
	type WebGLProgramParametersWithUniforms
} from 'three';
import { nap, NAPS } from './nap';

/** Materials that mirror, so their shapes are always the near ones, with finer normals. */
export const GLOSSY = new Set(['paint-car', 'glass-clear', 'glass-tinted']);

/**
 * Each shape in a batch has a color of its own. Up to 1 it darkens, and what's above 1 is light of its own: black paint times any color stays
 * black, so that's the only way to show which part is meant.
 */
function lightable<T extends Material>(material: T): T {
	const cloth = NAPS[material.name];
	material.onBeforeCompile = (shader: WebGLProgramParametersWithUniforms) => {
		shader.fragmentShader = shader.fragmentShader
			.replace(
				'#include <color_fragment>',
				'#ifdef USE_COLOR_ALPHA\ndiffuseColor.rgb *= min(vColor.rgb, vec3(1.0));\n#endif'
			)
			.replace(
				'#include <emissivemap_fragment>',
				'#include <emissivemap_fragment>\n#ifdef USE_COLOR_ALPHA\ntotalEmissiveRadiance += max(vColor.rgb - 1.0, vec3(0.0));\n#endif'
			);
		if (cloth) nap(shader, cloth);
	};
	material.customProgramCacheKey = () => (cloth ? `lightable ${material.name}` : 'lightable');
	return material;
}

const clear = (color: string, opacity: number, roughness = 0.03) =>
	new MeshPhysicalMaterial({
		color,
		opacity,
		roughness,
		transparent: true,
		depthWrite: false,
		side: DoubleSide
	});

function own(name: string): Material | undefined {
	switch (name) {
		case 'paint-car':
			// Black, as in photos of the car: the studio's lights in the clear coat draw it.
			return new MeshPhysicalMaterial({
				color: '#07080a',
				metalness: 0.3,
				roughness: 0.42,
				clearcoat: 1,
				clearcoatRoughness: 0.035,
				side: DoubleSide
			});
		case 'glass-clear':
			return clear('#0b1013', 0.3);
		case 'glass-tinted':
			return clear('#040506', 0.86);
		case 'lamp-clear':
			return clear('#dfe8ee', 0.16);
		case 'chrome':
			// A true mirror would show the dark room, and the badges would be gone.
			return new MeshStandardMaterial({ color: '#d3d8dc', metalness: 0.72, roughness: 0.2 });
		case 'lamp-red':
			return clear('#9c0f16', 0.88, 0.08);
		default:
			return undefined;
	}
}

export class Materials {
	readonly #made = new Map<string, Material>();
	/** A layer that one looks through: only its edges light up, like on an X-ray. */
	readonly ghost = lightable(
		new MeshStandardMaterial({
			color: '#000000',
			transparent: true,
			opacity: 1,
			depthWrite: false,
			side: DoubleSide
		})
	);

	constructor() {
		const base = this.ghost.onBeforeCompile;
		this.ghost.onBeforeCompile = (shader, renderer) => {
			base.call(this.ghost, shader, renderer);
			shader.fragmentShader = shader.fragmentShader.replace(
				'#include <opaque_fragment>',
				`float facing = abs(dot(normalize(vNormal), normalize(vViewPosition)));
				float rim = pow(1.0 - facing, 2.6);
				outgoingLight = vec3(0.36, 0.55, 0.72) + totalEmissiveRadiance;
				diffuseColor.a = 0.012 + 0.17 * rim + 0.3 * step(0.001, totalEmissiveRadiance.r);
				#include <opaque_fragment>`
			);
		};
		this.ghost.customProgramCacheKey = () => 'ghost';
	}

	/** The one of that name, if any shape has it. */
	find(name: string) {
		return this.#made.get(name);
	}
	/** One for all shapes that name it. */
	get(from: Material): Material {
		const known = this.#made.get(from.name);
		if (known) return known;
		const made = own(from.name) ?? from.clone();
		made.name = from.name;
		if (made instanceof MeshStandardMaterial && !own(from.name)) {
			// The room is dark, so what's black in daylight would vanish. A little lighter, and it keeps its shape.
			const lift = made.color.getHSL({ h: 0, s: 0, l: 0 }).l < 0.05 ? 0.012 : 0;
			made.color.add(new Color(lift, lift, lift * 1.1));
			if (made.transparent) made.depthWrite = false;
		}
		this.#made.set(from.name, lightable(made));
		return made;
	}

	dispose() {
		this.ghost.dispose();
		for (const one of this.#made.values()) one.dispose();
	}
}
