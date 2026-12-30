/** Boxes on the map, turned any way, and whether two of them touch. */
export interface Box {
	x: number;
	z: number;
	/** Radians to the left of +z. */
	heading: number;
	/** Half its length and half its width. */
	long: number;
	wide: number;
}
export function touch(a: Box, b: Box): boolean {
	const [dx, dz] = [b.x - a.x, b.z - a.z];
	const reach = Math.hypot(a.long, a.wide) + Math.hypot(b.long, b.wide);
	if (dx * dx + dz * dz > reach * reach) return false;
	// Two boxes are apart if there's a line between them along a side of one.
	for (const one of [a, b])
		for (const turn of [0, Math.PI / 2]) {
			const [ux, uz] = [Math.sin(one.heading + turn), Math.cos(one.heading + turn)];
			const half = ({ heading, long, wide }: Box) =>
				long * Math.abs(Math.sin(heading) * ux + Math.cos(heading) * uz) +
				wide * Math.abs(Math.cos(heading) * ux - Math.sin(heading) * uz);
			if (Math.abs(dx * ux + dz * uz) > half(a) + half(b)) return false;
		}
	return true;
}
