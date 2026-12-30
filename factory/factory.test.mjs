import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { test } from 'node:test';
import { attach } from './attach.mjs';
import { toPlane } from './drawing.mjs';
import { solve } from './place.mjs';

const T = createRequire(join(import.meta.dirname, '../blender/package.json'))('three');
const near = (got, wanted, off) => assert.ok(Math.abs(got - wanted) <= off, `${got} is not ${wanted} +- ${off}`);

function scene() {
	const library = new T.Group();
	const bolt = new T.Mesh(new T.BoxGeometry(1, 1, 1), new T.MeshBasicMaterial());
	bolt.name = 'bolt-1';
	bolt.scale.setScalar(0.01); // as packing does
	library.add(bolt);
	const model = new T.Group();
	model.position.set(5, 0, 0);
	const door = new T.Group();
	model.add(door);
	for (const x of [1, 2]) {
		const node = new T.Group();
		node.name = `door-bolt-${x}`;
		node.position.set(x, 0, 0);
		node.userData.shape = 'bolt-1';
		door.add(node);
	}
	return { model, library, door };
}

test('equal shapes are one draw, follow their nodes, and vanish with them', () => {
	const { model, library, door } = scene();
	const fasteners = attach(T, model, library);
	assert.equal(fasteners.draws, 1);
	const set = model.children.find((one) => one.isInstancedMesh);
	const where = (k) => { const m = new T.Matrix4(); set.getMatrixAt(k, m); return { at: new T.Vector3().setFromMatrixPosition(m), size: m.elements[0] }; };
	near(where(1).at.x, 2, 1e-6);
	near(where(1).size, 0.01, 1e-6);
	door.position.y = 1;
	door.children[0].visible = false;
	fasteners.update();
	near(where(1).at.y, 1, 1e-6);
	assert.equal(where(0).size, 0);
	assert.equal(fasteners.find({ object: set, instanceId: 1 }).name, 'door-bolt-2');
});

test('a chain of contacts adds up, and a bolt sits with its head on its face', () => {
	const shapes = [{ id: 'b', sizes: { length: { value: 20 }, head_height: { value: 5 } } }];
	const [plate, bolt] = solve({ axis: 'x', root: { at: [100, 0, 0] }, parts: [
		{ node: 'plate', on: 'root', from: 0, to: 10, faces: { out: 10 } },
		{ node: 'bolt', on: 'plate.out', shape: 'b', way: 1, circle: [50, 90] }
	] }, shapes);
	assert.deepEqual(plate.along, [100, 110]);
	assert.deepEqual(bolt.along, [90, 115]);
	near(bolt.across[0], 50, 1e-9);
	assert.throws(() => solve({ axis: 'x', root: { at: [0, 0, 0] }, parts: [{ node: 'x', on: 'nowhere' }] }, shapes));
});

test('the circle that sets a drawing’s scale has its own size', () => {
	const circle = { diameter: 100, left: 0, right: 84.2, top: 0, bottom: 100 };
	near(toPlane(circle, [84.2, 50 - 0.34 * 50])[0], 50, 1e-6);
	near(toPlane(circle, [84.2, 50 - 0.34 * 50])[1], 0, 1e-6);
});

test('the contacts that we have fit the finished brakes', () => {
	const contacts = JSON.parse(readFileSync(join(import.meta.dirname, 'contacts/front-corner.json'), 'utf8'));
	const shapes = JSON.parse(readFileSync(join(import.meta.dirname, 'shapes.json'), 'utf8'));
	assert.equal(solve(contacts, shapes).length, contacts.parts.length);
});
