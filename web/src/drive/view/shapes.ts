/** Small helpers for shapes with a color at each corner, so that one material and one draw do for a whole tree or house. */
import {
	BoxGeometry,
	BufferAttribute,
	BufferGeometry,
	CanvasTexture,
	Color,
	SRGBColorSpace,
	Vector3
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

type Paint = string | ((at: Vector3) => Color);

/** Gives a shape its color, by corner. Faces stay flat, since each has corners of its own. */
export function paint(geometry: BufferGeometry, how: Paint): BufferGeometry {
	const flat = geometry.index ? geometry.toNonIndexed() : geometry;
	for (const name of Object.keys(flat.attributes))
		if (name !== 'position') flat.deleteAttribute(name);
	flat.computeVertexNormals();
	const at = flat.getAttribute('position');
	const colors = new Float32Array(at.count * 3);
	const one = typeof how === 'string' ? new Color(how) : undefined;
	const spot = new Vector3();
	for (let k = 0; k < at.count; k++)
		(one ?? (how as (at: Vector3) => Color)(spot.fromBufferAttribute(at, k))).toArray(
			colors,
			k * 3
		);
	flat.setAttribute('color', new BufferAttribute(colors, 3));
	return flat;
}
export const merge = (all: BufferGeometry[]) => mergeGeometries(all)!;
/** A box by its size and its middle. */
export const box = (size: [number, number, number], at: [number, number, number], how: Paint) =>
	paint(new BoxGeometry(...size).translate(...at), how);

/** Triangles and quads from their corners, counterclockwise from outside. */
export function faces(corners: number[][][], how: Paint): BufferGeometry {
	const flat = corners.flatMap(([a, b, c, d]) => (d ? [a, b, c, a, c, d] : [a, b, c]));
	const geometry = new BufferGeometry();
	geometry.setAttribute('position', new BufferAttribute(new Float32Array(flat.flat()), 3));
	return paint(geometry, how);
}

export function picture(
	wide: number,
	high: number,
	draw: (context: CanvasRenderingContext2D) => void
): CanvasTexture {
	const canvas = document.createElement('canvas');
	canvas.width = wide;
	canvas.height = high;
	draw(canvas.getContext('2d')!);
	const texture = new CanvasTexture(canvas);
	texture.colorSpace = SRGBColorSpace;
	texture.anisotropy = 8;
	return texture;
}
/** A soft round spot, white in the middle and gone at the edge. */
export const spot = (stops: [number, number][]) =>
	picture(128, 128, (context) => {
		const gradient = context.createRadialGradient(64, 64, 0, 64, 64, 64);
		for (const [at, alpha] of stops) gradient.addColorStop(at, `rgb(255 255 255 / ${alpha})`);
		context.fillStyle = gradient;
		context.fillRect(0, 0, 128, 128);
	});
