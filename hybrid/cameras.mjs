/**
 * Prints the cameras that an assembly's photos.mjs fits, in the car's axes and millimeters: `node hybrid/cameras.mjs brakes-and-wheels a.jpg b.jpg`.
 * For views.py. Each has its `eye`, the directions `right` and `up` in the photo, `ahead`, the focal length `f` in pixels, and the `size` that counts for.
 */
import { join } from 'node:path';
import { fit } from '../blender/photos.mjs';

const [name, ...wanted] = process.argv.slice(2);
const told = await import(join(import.meta.dirname, '../assemblies', name, 'photos.mjs'));
const only = Object.fromEntries(Object.entries(told.PHOTOS).filter(([key]) => wanted.includes(key)));
const { cameras, points } = fit({ ...told, PHOTOS: only });
// The build's frame is X rear, Y right, Z up; the file's is x left, y up, z front.
const turn = ([x, y, z]) => [-y, z, -x];
const from = told.ORIGIN ?? [0, 0, 0];
const out = cameras.map(({ photo, camera }) => {
	const [x, y, z, yaw, pitch, roll, focal] = camera;
	const ahead = [Math.cos(yaw) * Math.cos(pitch), Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch)];
	const right = [Math.sin(yaw), -Math.cos(yaw), 0];
	const up = [right[1] * ahead[2] - right[2] * ahead[1], right[2] * ahead[0] - right[0] * ahead[2], right[0] * ahead[1] - right[1] * ahead[0]];
	const [c, s] = [Math.cos(roll), Math.sin(roll)];
	return {
		photo, size: only[photo].size, f: focal * 1000, eye: turn([x, y, z].map((v, k) => v * 1000 - from[k])), ahead: turn(ahead),
		right: turn(right.map((v, k) => c * v - s * up[k])), up: turn(right.map((v, k) => s * v + c * up[k])),
		miss: Math.max(...points.filter((one) => one.photo === photo).map((one) => one.miss))
	};
});
console.log(JSON.stringify(out));
