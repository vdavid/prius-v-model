/** The doors' insides: nodes, pivots, and the lifter, strap, and latch as they move. `node --test assemblies/doors` */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { follow } from '../../blender/couplings.mjs';
import { badJoints, open } from '../../blender/gltf.mjs';
import { scene } from '../../blender/scene.mjs';
import { nodesOf, parts } from '../../blender/motions.mjs';

const root = join(import.meta.dirname, '../..');
const [doors, glass, body, fittings] = await Promise.all(['doors', 'glass', 'body', 'outside-fittings'].map((name) => open(join(root, `assemblies/${name}/${name}.glb`))));
const joins = JSON.parse(readFileSync(join(import.meta.dirname, 'joins.json'), 'utf8'));
const at = (file, name) => file.nodes.get(name)?.getWorldTranslation().map((v) => v * 1000) ?? assert.fail(`no node ${name}`);
const apart = (a, b) => Math.hypot(...a.map((v, k) => v - b[k]));
const limit = (id) => [...parts().values()].flatMap((part) => part.motion ?? []).find((one) => one.id === id).limits.max;
const both = ['front', 'rear'];

test('every part of the insides has its nodes, on both sides, and turns around its own pivot', () => {
	assert.deepEqual(badJoints(doors.nodes), []);
	const others = new Map([...glass.nodes, ...body.nodes, ...fittings.nodes]);
	// Wires and switches of the doors are in other lists, and in other files.
	const mine = JSON.parse(readFileSync(join(root, 'parts/doors.json'), 'utf8')).assemblies.flatMap(({ parts = [] }) => parts);
	for (const part of mine) {
		if (!/^(front|rear)-door-/.test(part.id)) continue;
		const names = [...(part.nodes ?? []), ...(part.motion ?? []).flatMap(nodesOf)];
		assert.deepEqual(names.filter((name) => !doors.nodes.has(name) && !others.has(name)), [], part.id);
	}
	for (const which of both) for (const name of ['lock', 'lining', 'speaker', 'lifter-arm']) {
		const [left, right] = ['left', 'right'].map((hand) => at(doors, `${which}-door-${name}-${hand}`));
		assert.ok(apart(left, [-right[0], right[1], right[2]]) < 0.1, name);
	}
});

test('the parts list has the curves that the builds worked out', () => {
	const { stdout, status } = spawnSync('node', [join(import.meta.dirname, 'write-motion.mjs'), '--check'], { encoding: 'utf8' });
	assert.equal(status, 0, `${stdout}Run write-motion.mjs`);
});

test('what hangs on a door has its origin on the hinge', () => {
	for (const [mine, onto] of Object.entries(joins.body)) assert.ok(apart(at(doors, mine), at(body, onto)) < 0.1, `${mine} and ${onto} are apart: rebuild both`);
});

test('the arm carries the rail at every height of the window', () => {
	for (const which of both) {
		const pivot = at(doors, `${which}-door-lifter-arm-left`);
		const cross = at(doors, `${which}-door-lifter-cross-arm-left`);
		const rail = at(doors, `${which}-door-lifter-rail-left`);
		// The arms' plane leans with the glass: `up` is the way up in it.
		const [dx, dy, dz] = cross.map((v, k) => v - pivot[k]);
		const [half, high] = [Math.hypot(dx, dy, dz), Math.hypot(dx, dy)];
		assert.ok(Math.abs(half - 140) < 0.5, `half an arm is ${half}`);
		const up = [dx / high, dy / high];
		const start = Math.asin(high / half);
		const axis = at(glass, `${which}-door-window-left`);
		const down = limit(`${which}-door-window-turn`);
		for (const share of [0, 0.25, 0.5, 0.75, 1]) {
			const values = follow({ [`${which}-door-window-turn`]: down * share });
			const end = 2 * half * Math.sin(start + (values[`${which}-door-lifter-arm-turn`] * Math.PI) / 180);
			const [x, y, t] = [rail[0] - axis[0], rail[1] - axis[1], (-down * share * Math.PI) / 180];
			const height = (axis[0] + x * Math.cos(t) - y * Math.sin(t) - pivot[0]) * up[0] + (axis[1] + y * Math.cos(t) + x * Math.sin(t) - pivot[1]) * up[1];
			// This sum turns the glass in a plane, and its axis is slanted by up to 7 degrees.
			assert.ok(Math.abs(end - height) < 4, `${which} window at ${share}: the arm's end is at ${end.toFixed(0)}, the rail at ${height.toFixed(0)}`);
			assert.ok(Math.abs(values[`${which}-door-lifter-cross-arm-turn`] + 2 * values[`${which}-door-lifter-arm-turn`]) < 1e-6);
		}
	}
});

test('the strap points through its box however far the door is open', () => {
	for (const which of both) {
		const [hinge, pin, box] = [at(body, `${which}-door-left`), at(doors, `${which}-door-check-strap-left`), at(doors, `${which}-door-check-strap-box-left`)];
		const way = (deg) => {
			const t = (deg * Math.PI) / 180;
			const [x, z] = [box[0] - hinge[0], box[2] - hinge[2]];
			return [x * Math.cos(t) - z * Math.sin(t) + hinge[0] - pin[0], z * Math.cos(t) + x * Math.sin(t) + hinge[2] - pin[2]];
		};
		const angle = ([x, z]) => (Math.atan2(x, -z) * 180) / Math.PI;
		for (const deg of [0, 11, 30, limit(`${which}-door-turn`)]) {
			const turned = follow({ [`${which}-door-turn`]: deg })[`${which}-door-check-strap-turn`];
			assert.ok(Math.abs(angle(way(deg)) - angle(way(0)) - turned) < 0.2, `${which} at ${deg}`);
			assert.ok(Math.hypot(...way(deg)) < 86, 'the strap is too short');
		}
	}
});

test('locked by motor or knob, no handle lifts the pawl', () => {
	for (const which of both) for (const [by, far] of [['lock-wheel', 100], ['inner-lock-knob', 20]]) for (const [handle, pull] of [['handle', 12], ['inner-handle', 35]]) {
		assert.equal(follow({ [`${which}-door-${by}-turn`]: far, [`${which}-door-${handle}-turn`]: pull })[`${which}-door-lock-pawl-turn`] ?? 0, 0, `${which} ${by} ${handle}`);
	}
});

test('either handle lifts the pawl', () => {
	for (const which of both) for (const [handle, by] of [['handle', 12], ['inner-handle', 35]]) assert.ok(follow({ [`${which}-door-${handle}-turn`]: by })[`${which}-door-lock-pawl-turn`] >= 24 - 1e-6 || follow({ [`${which}-door-handle-turn`]: 0, [`${which}-door-inner-handle-turn`]: 0, [`${which}-door-${handle}-turn`]: by })[`${which}-door-lock-pawl-turn`] > 20, handle);
});

test('from the cabin one sees the lining, and not the lifter behind it', async () => {
	const pieces = (await scene(['doors'], { wants: (name) => /door-(lining|lifter|window-motor|film|inner-frame)/.test(name) })).parts();
	const out = [];
	for (const which of both) {
		const lining = pieces.filter(({ name }) => name === `${which}-door-lining-left`);
		assert.ok(lining.length, 'no lining');
		// The lining's innermost place in each square of 8 mm, seen along the car's width.
		const near = new Map();
		const square = (y, z) => `${Math.round(y / 8)},${Math.round(z / 8)}`;
		for (const { points, index } of lining) {
			for (let i = 0; i < index.length; i += 3) {
				const [a, b, c] = [0, 1, 2].map((j) => [0, 1, 2].map((n) => points[index[i + j] * 3 + n]));
				const steps = Math.ceil(Math.max(...[1, 2].map((n) => Math.max(a[n], b[n], c[n]) - Math.min(a[n], b[n], c[n]))) / 4) + 1;
				for (let s = 0; s <= steps; s++) for (let t = 0; s + t <= steps; t++) {
					const [x, y, z] = [0, 1, 2].map((n) => a[n] + ((b[n] - a[n]) * s + (c[n] - a[n]) * t) / steps);
					const key = square(y, z);
					near.set(key, Math.min(near.get(key) ?? 1e9, x));
				}
			}
		}
		for (const { name, points } of pieces.filter(({ name }) => name.startsWith(`${which}-door-`) && /-left/.test(name) && !/lining/.test(name))) {
			let worst = 0;
			for (let i = 0; i < points.length; i += 3) {
				const cover = near.get(square(points[i + 1], points[i + 2]));
				if (cover !== undefined) worst = Math.max(worst, cover - points[i]);
			}
			if (worst > 2) out.push(`${name} ${worst.toFixed(0)} mm`);
		}
	}
	assert.deepEqual(out, [], 'in front of the lining');
});
