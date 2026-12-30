/** The little math that a body in space needs. Like the car: x to its left, y up, z forward. */
export type V = [number, number, number];
/** x, y, z, w. */
export type Turn = [number, number, number, number];

export const dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V, b: V): V => [
	a[1] * b[2] - a[2] * b[1],
	a[2] * b[0] - a[0] * b[2],
	a[0] * b[1] - a[1] * b[0]
];
/** a + b × k. */
export const plus = (a: V, b: V, k = 1): V => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const unit = (a: V): V => {
	const long = Math.hypot(...a) || 1;
	return [a[0] / long, a[1] / long, a[2] / long];
};
/** Where a turned body's left, up, and forward point. */
export function axes([x, y, z, w]: Turn): [V, V, V] {
	return [
		[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
		[2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
		[2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]
	];
}
/** Turned on by `by`, in radians around each of the world's axes. */
export function turned([x, y, z, w]: Turn, by: V): Turn {
	const [a, b, c] = [by[0] / 2, by[1] / 2, by[2] / 2];
	return even([
		x + a * w + b * z - c * y,
		y - a * z + b * w + c * x,
		z + a * y - b * x + c * w,
		w - a * x - b * y - c * z
	]);
}
export function between(a: Turn, b: Turn, t: number): Turn {
	const same = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1;
	return even(a.map((one, k) => one * same * (1 - t) + b[k] * t) as Turn);
}
function even(a: Turn): Turn {
	const long = Math.hypot(...a);
	return a.map((one) => one / long) as Turn;
}
