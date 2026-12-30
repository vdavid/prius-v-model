/** `node --test blender/`: textures are laid on a shape that brings no coordinates. */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as T from 'three';
import { lay } from '../materials/dress.mjs';

test('each side of a box gets the texture in its real size, and corners between sides are doubled', () => {
	// A box with 8 shared corners, as packing may leave them.
	const box = new T.BoxGeometry(1, 1, 1);
	const corners = [0, 1].flatMap((x) => [0, 1].flatMap((y) => [0, 1].map((z) => [x, y, z])));
	const shared = new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(new Float32Array(corners.flat()), 3));
	shared.setAttribute('normal', new T.BufferAttribute(new Float32Array(corners.flat().map((c) => (c - 0.5) * 1.1547)), 3));
	const find = (v) => corners.findIndex((one) => one.every((c, k) => c - 0.5 === box.attributes.position.getComponent(v, k)));
	shared.setIndex(new T.BufferAttribute(new Uint16Array(Array.from(box.index.array, find)), 1));
	// All normals point at a corner, so make one side's lean clearly.
	for (let v = 0; v < 8; v++) shared.attributes.normal.setXYZ(v, corners[v][0] - 0.5, (corners[v][1] - 0.5) * 0.1, (corners[v][2] - 0.5) * 0.1);
	lay(shared, 0.02);
	const { position, uv } = shared.attributes;
	assert.equal(uv.count, position.count);
	for (let i = 0; i < shared.index.count; i++) assert.ok(shared.index.getX(i) < position.count);
	for (let v = 0; v < uv.count; v++) assert.ok([uv.getX(v), uv.getY(v)].every((one) => one === 0 || Math.abs(one - 0.02) < 1e-7));
	assert.equal(shared.index.count, 36);
});
