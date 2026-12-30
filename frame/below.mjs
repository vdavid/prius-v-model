/**
 * Where something is that shows in NHTSA's photos from below, in the car's axes (mm: left, up, front):
 *
 *   node frame/below.mjs --fit                                        # fits the cameras again (15 s), into frame/below-cameras.json
 *   node frame/below.mjs '{"clip": {"26": [269, 636], "69": [1084.4, 674.3]}}'      # two or more photos: also the height
 *   node frame/below.mjs '{"pipe": {"up": 240, "101": [1194, 621]}}'                 # one photo: say the height
 *
 * Photos: 24 (front, near) and 26 (rear, near) of test 8106, both from before the crash. After theirs: 101 of 8108 (all, far; hit from the left, and its floor
 * agrees with 24 and 26 within 20 mm wherever they show it), and 69 of 8110 (all, far; a pole bent its floor by up to 56 mm, so use it only
 * behind the seats). Read pixels off `blender/grid.sh`. "off" is the miss in pixels: above 6, it isn't the same point in both.
 * A list of points under one name goes through them in turn, for lines: {"pipe": {"up": 240, "101": [[1194, 621], [1200, 630]]}}.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fit, project } from '../blender/photos.mjs';

const file = join(import.meta.dirname, 'below-cameras.json');
const FILES = { 24: 'v08106P024.jpg', 26: 'v08106P026.jpg', 101: 'v08108P101.jpg', 69: 'v08110P069.jpg' };
export const cameras = () => JSON.parse(readFileSync(file, 'utf8'));

/** Least squares over the place, with the cameras held. */
export function locate({ up, ...seen }, all = cameras()) {
	const photos = Object.entries(seen);
	let v = [up ?? 250, 0, 0];
	const free = up === undefined ? [0, 1, 2] : [1, 2];
	const miss = (at) => photos.flatMap(([key, [x, y]]) => { const [a, b] = project(all[key], [1600, 1200], at); return [a - x, b - y]; });
	for (let round = 0; round < 20; round++) {
		const now = miss(v);
		const slopes = free.map((k) => miss(v.map((one, i) => one + (i === k ? 0.5 : 0))).map((one, i) => (one - now[i]) / 0.5));
		const n = free.length;
		const m = slopes.map((a, i) => [...slopes.map((b) => a.reduce((sum, one, k) => sum + one * b[k], 0)), -slopes[i].reduce((sum, one, k) => sum + one * now[k], 0)]);
		for (let i = 0; i < n; i++) for (let r = 0; r < n; r++) if (r !== i) { const f = m[r][i] / m[i][i]; m[r] = m[r].map((one, k) => one - f * m[i][k]); }
		free.forEach((k, i) => { v[k] += m[i][n] / m[i][i]; });
	}
	const off = Math.max(...miss(v).map(Math.abs));
	return { at: [-v[2], v[0], -v[1]].map(Math.round), off: +off.toFixed(1) };
}

if (process.argv[1] === import.meta.filename) {
	if (process.argv[2] === '--fit') {
		const { cameras: found } = fit(await import('./far-below.mjs'));
		const by = Object.fromEntries(found.map(({ photo, camera }) => [photo, camera.map((one) => +one.toFixed(6))]));
		writeFileSync(file, `${JSON.stringify(Object.fromEntries(Object.entries(FILES).map(([key, name]) => [key, by[name]])), null, '\t')}\n`);
	} else for (const [name, seen] of Object.entries(JSON.parse(process.argv[2]))) {
		const [key] = Object.keys(seen).filter((one) => one !== 'up');
		if (Array.isArray(seen[key][0])) console.log(name, JSON.stringify(seen[key].map((at) => locate({ up: seen.up, [key]: at }).at)));
		else { const { at, off } = locate(seen); console.log(name, JSON.stringify(at), Object.keys(seen).length > 1 ? `off ${off}` : ''); }
	}
}
