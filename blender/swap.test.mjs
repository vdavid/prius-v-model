import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Document } from '@gltf-transform/core';
import { swap } from './swap.mjs';

function boxAt(document, name, material, x = 0) {
	const buffer = document.getRoot().listBuffers()[0] ?? document.createBuffer();
	const place = document.createAccessor().setType('VEC3').setArray(new Float32Array([x, 0, 0, x + 1, 0, 0, x, 1, 0])).setBuffer(buffer);
	const one = document.createPrimitive().setAttribute('POSITION', place).setMaterial(document.createMaterial(material));
	return document.createNode(name).setMesh(document.createMesh(name).addPrimitive(one));
}

const near = (got, wanted) => got.forEach((value, k) => assert.ok(Math.abs(value - wanted[k]) < 1e-6, `${got} is not ${wanted}`));

test('a borrowed shape takes over the look, and the node stays what it was', () => {
	const ours = new Document();
	const mount = ours.createNode('mount').setTranslation([5, 0, 0]).setRotation([0, 0, Math.SQRT1_2, Math.SQRT1_2]);
	const head = boxAt(ours, 'head', 'iron-cast').setTranslation([1, 2, 3]).setScale([2, 2, 2]);
	const plug = ours.createNode('plug').setTranslation([0, 1, 0]);
	ours.createScene().addChild(mount.addChild(head.addChild(plug)));
	const [before, place] = [plug.getWorldTranslation(), head.getMatrix()];
	const raw = new Document();
	raw.createScene().addChild(boxAt(raw, 'head', 'iron-cast', 7)).addChild(boxAt(raw, 'pan', 'paint-black'));

	const shapes = { head: { in: 'mount', import: 'scan' }, pan: { in: 'mount', import: 'scan' } };
	swap(ours, raw, shapes, { scan: { may_share: 'no' } });

	assert.equal(head.getMesh(), null, 'our own shape is gone');
	near(head.getMatrix(), place);
	near(plug.getWorldTranslation(), before);
	assert.equal(plug.getParentNode(), head);
	const look = head.listChildren().find((one) => one.getName() === 'look-head');
	assert.deepEqual(look.getExtras(), { borrowed: 'scan', mayShare: 'no' }, 'so that check can find it in a file where it must not be');
	near(look.getWorldMatrix(), mount.getWorldMatrix());
	const pan = mount.listChildren().find((one) => one.getName() === 'pan');
	near(pan.listChildren()[0].getWorldMatrix(), mount.getWorldMatrix());
	assert.equal(ours.getRoot().listScenes().length, 1);
});
