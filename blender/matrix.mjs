/** The few 4×4 matrix sums that swap.mjs needs, column by column as glTF has them. */
export const Matrix4 = {
	identity: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
	multiply: (a, b) => Array.from({ length: 16 }, (_, i) => [0, 1, 2, 3].reduce((sum, k) => sum + a[k * 4 + (i % 4)] * b[(i >> 2) * 4 + k], 0)),
	/** For what moves, turns, and scales, which is all that nodes do. */
	invert(m) {
		const [a, b, c] = [m.slice(0, 3), m.slice(4, 7), m.slice(8, 11)];
		const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
		const dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
		const size = dot(a, cross(b, c));
		const rows = [cross(b, c), cross(c, a), cross(a, b)].map((row) => row.map((value) => value / size));
		const at = rows.map((row) => -dot(row, m.slice(12, 15)));
		return [0, 1, 2].flatMap((k) => [...rows.map((row) => row[k]), 0]).concat(at, 1);
	}
};
