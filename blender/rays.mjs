/**
 * Where a pixel of the two engine bay photos is in the bay, in the millimeters of docs/measurements/engine-bay.md:
 *
 *   echo 'tank cap | own 2086 1577 | us 1157 326' | node blender/rays.mjs      # where both lines of sight meet, and how far apart they pass
 *   echo 'washer cap | us 203 645 | y=790' | node blender/rays.mjs             # with one photo, where it meets a plane
 *
 * Pixels are the photo's own: `own` is 4,080 wide, `us` 1,600. The cameras come from the spark plug area's fit (assemblies/spark-plug-area/photos.mjs).
 * A gap over 10 mm means that the two pixels aren't the same thing. The lines meet at a flat angle, so along them it's less sure than across.
 */
import { readFileSync } from 'node:fs';
import L from '../assemblies/spark-plug-area/layout.json' with { type: 'json' };
import { fit } from './photos.mjs';

/** From the frame of kit.py (rear, right, up) to a file's (left, up, front). */
export const car = ([a, b, c]) => [-b, c, -a];
const PHOTO = { own: 'bay-own.jpg', us: 'bay-us.jpg' };
const dot = (a, b) => a.reduce((sum, v, i) => sum + v * b[i], 0);

/** A line of sight: its start and its way, in the bay's axes. */
function ray({ camera: [ex, ey, ez, yaw, pitch, roll, lens], size: [w, h] }, [x, y]) {
	const ahead = [Math.cos(yaw) * Math.cos(pitch), Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch)];
	const right = [Math.sin(yaw), -Math.cos(yaw), 0];
	const up = [right[1] * ahead[2] - right[2] * ahead[1], right[2] * ahead[0] - right[0] * ahead[2], right[0] * ahead[1] - right[1] * ahead[0]];
	const [a, b, c, s] = [x - w / 2, h / 2 - y, Math.cos(roll), Math.sin(roll)];
	const way = ahead.map((v, k) => v * lens * 1000 + right[k] * (c * a + s * b) + up[k] * (c * b - s * a));
	const long = Math.hypot(...way);
	const [left, high, front] = car([ex, ey, ez].map((v) => v * 1000));
	return { at: [left, high - L.lift, front + L.axle + (L.back ?? 0)], way: car(way.map((v) => v / long)) };
}

if (import.meta.filename === process.argv[1]) {
	const told = await import('../assemblies/spark-plug-area/photos.mjs');
	const cameras = Object.fromEntries(fit(told).cameras.map(({ photo, camera }) => [photo, { camera, size: told.PHOTOS[photo].size }]));
	const say = (place) => place.map((v) => v.toFixed(0)).join(', ');
	for (const line of readFileSync(0, 'utf8').split('\n').filter((one) => one.trim())) {
		const [name, ...rest] = line.split('|').map((one) => one.trim());
		const rays = rest.filter((one) => /^(own|us) /.test(one)).map((one) => {
			const [which, ...pixel] = one.split(/\s+/);
			return ray(cameras[PHOTO[which]], pixel.map(Number));
		});
		const plane = rest.find((one) => /^[xyz]=/.test(one));
		if (rays.length === 2) {
			const [a, b] = rays;
			const between = a.at.map((v, i) => v - b.at[i]);
			const [flat, d, e] = [dot(a.way, b.way), dot(a.way, between), dot(b.way, between)];
			const p = a.at.map((v, i) => v + ((flat * e - d) / (1 - flat * flat)) * a.way[i]);
			const q = b.at.map((v, i) => v + ((e - flat * d) / (1 - flat * flat)) * b.way[i]);
			console.log(`${name}: ${say(p.map((v, i) => (v + q[i]) / 2))}, ${Math.hypot(...p.map((v, i) => v - q[i])).toFixed(0)} mm apart`);
		} else if (rays.length === 1 && plane) {
			const [k, value] = ['xyz'.indexOf(plane[0]), Number(plane.slice(2))];
			const [{ at, way }] = rays;
			console.log(`${name}: ${say(at.map((v, i) => v + ((value - at[k]) / way[k]) * way[i]))}, on ${plane}`);
		} else throw new Error(`${name}: give two photos, or one and a plane`);
	}
}
