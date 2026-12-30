/** Where each left corner sits, and how a caliper's own directions lie in the build's frame (mm: X rear, Y right, Z up). `build.py` reads the same layout.json. */
import CORNERS from './layout.json' with { type: 'json' };

export { CORNERS };

/** `t` up along the pad, `r` away from the axle, `a` outward from the disc's middle. */
export function place(corner, t, r, a) {
	const { x, z, mount, discMiddle, way, lift } = CORNERS[corner];
	const [c, s] = [Math.cos((lift * Math.PI) / 180), Math.sin((lift * Math.PI) / 180)];
	return [x + way * (r * c - t * s), mount - (a + discMiddle), z + r * s + t * c];
}
