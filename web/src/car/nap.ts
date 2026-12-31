/**
 * Cloth with short, soft hairs: the ceiling, the sun visors, and the carpet. No gloss at all, a bit brighter where one looks along it, and hairs that
 * show close up. From the seat they melt into one calm gray, since the picture has smaller versions of itself for that.
 *
 * Files bring no texture coordinates, so each spot takes them from its place in the car, seen from the side that it faces most. That's one look at
 * one small picture per pixel, and all of the cabin's cloth shares it.
 */
import {
	DataTexture,
	LinearFilter,
	LinearMipmapLinearFilter,
	RedFormat,
	RepeatWrapping,
	UnsignedByteType,
	type WebGLProgramParametersWithUniforms
} from 'three';
import { hairs } from '../../../blender/textures.mjs';

const SIZE = 256;

export interface Nap {
	/** How wide the picture is, in meters. Its hairs are a 20th of that. */
	tile: number;
	/** How much darker it is between hairs, 0 to 1. */
	deep: number;
	/** How far hairs lean out of the cloth: how much they turn the light. */
	rough: number;
	/** How much brighter it gets at its edges. */
	sheen: number;
}
/** By the material's name. The ceiling's hairs are as in our own renders (`nap` in materials/materials.json), and the carpet's are longer. */
export const NAPS: Record<string, Nap> = {
	'fabric-gray': { tile: 0.03, deep: 0.26, rough: 0.00005, sheen: 0.3 },
	'carpet-black': { tile: 0.06, deep: 0.55, rough: 0.00015, sheen: 0.5 }
};

let picture: { texture: DataTexture; middle: number } | undefined;
/** Made once, in some 10 ms, for all scenes of the page. */
function made() {
	if (picture) return picture;
	const high = hairs(SIZE);
	const bytes = new Uint8Array(high.length);
	let sum = 0;
	high.forEach((one, k) => {
		bytes[k] = Math.round(Math.min(one, 1) * 255);
		sum += bytes[k] / 255;
	});
	const texture = new DataTexture(bytes, SIZE, SIZE, RedFormat, UnsignedByteType);
	texture.wrapS = texture.wrapT = RepeatWrapping;
	texture.magFilter = LinearFilter;
	texture.minFilter = LinearMipmapLinearFilter;
	texture.generateMipmaps = true;
	texture.anisotropy = 4;
	texture.needsUpdate = true;
	return (picture = { texture, middle: sum / high.length });
}

const number = (value: number) => value.toFixed(6);

/** Gives a material's shader its hairs. */
export function nap(shader: WebGLProgramParametersWithUniforms, { tile, deep, rough, sheen }: Nap) {
	const { texture, middle } = made();
	shader.uniforms.hairs = { value: texture };
	shader.vertexShader = shader.vertexShader
		.replace('#include <common>', '#include <common>\nvarying vec3 vCloth;')
		.replace(
			'#include <project_vertex>',
			`#include <project_vertex>
			vCloth = transformed;
			#ifdef USE_BATCHING
				vCloth = (batchingMatrix * vec4(vCloth, 1.0)).xyz;
			#else
				vCloth = (modelMatrix * vec4(vCloth, 1.0)).xyz;
			#endif`
		);
	shader.fragmentShader = shader.fragmentShader
		.replace(
			'#include <common>',
			`#include <common>
			varying vec3 vCloth;
			uniform sampler2D hairs;
			float clothHigh;`
		)
		.replace(
			'#include <map_fragment>',
			`#include <map_fragment>
			{
				vec3 dx = dFdx(vCloth), dy = dFdy(vCloth);
				vec3 faces = abs(cross(dx, dy));
				// Which side it faces is a guess per pixel, so the way through the picture's sizes goes by the place itself, or lines would show between two sides.
				bool side = faces.x > max(faces.y, faces.z), top = !side && faces.y > faces.z;
				vec2 at = side ? vCloth.zy : top ? vCloth.xz : vCloth.xy;
				vec2 ax = side ? dx.zy : top ? dx.xz : dx.xy, ay = side ? dy.zy : top ? dy.xz : dy.xy;
				const float often = ${number(1 / tile)};
				clothHigh = textureGrad(hairs, at * often, ax * often, ay * often).r - ${number(middle)};
				diffuseColor.rgb *= 1.0 + ${number(deep)} * clothHigh;
			}`
		)
		.replace(
			'#include <normal_fragment_maps>',
			`#include <normal_fragment_maps>
			{
				// The hairs' slopes, from how their height changes from pixel to pixel.
				vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition);
				vec3 r1 = cross(py, normal), r2 = cross(normal, px);
				float turn = dot(px, r1);
				vec3 slope = sign(turn) * (dFdx(clothHigh) * r1 + dFdy(clothHigh) * r2) * ${number(rough)};
				normal = normalize(abs(turn) * normal - slope);
			}`
		)
		.replace(
			'#include <aomap_fragment>',
			`#include <aomap_fragment>
			{
				float along = 1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0);
				float soft = 1.0 + ${number(sheen)} * along * along * along;
				reflectedLight.directDiffuse *= soft;
				reflectedLight.indirectDiffuse *= soft;
				reflectedLight.directSpecular = reflectedLight.indirectSpecular = vec3(0.0);
			}`
		);
}
