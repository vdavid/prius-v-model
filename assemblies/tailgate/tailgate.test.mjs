/** The tailgate's insides: nodes, pivots, and the struts, which have to be as long as their makers say. `node --test assemblies/tailgate` */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { follow } from '../../blender/couplings.mjs';
import { badJoints, open } from '../../blender/gltf.mjs';
import { motions, nodesOf } from '../../blender/motions.mjs';

const root = join(import.meta.dirname, '../..');
const [mine, body, fittings] = await Promise.all(['tailgate', 'body', 'outside-fittings'].map((name) => open(join(root, `assemblies/${name}/${name}.glb`))));
const joins = JSON.parse(readFileSync(join(import.meta.dirname, 'joins.json'), 'utf8'));
const at = (file, name) => file.nodes.get(name)?.getWorldTranslation().map((v) => v * 1000) ?? assert.fail(`no node ${name}`);
const apart = (a, b) => Math.hypot(...a.map((v, k) => v - b[k]));

test('every part has its nodes, and turns around its own pivot', () => {
	assert.deepEqual(badJoints(mine.nodes), []);
	const own = JSON.parse(readFileSync(join(root, 'parts/doors.json'), 'utf8')).assemblies.find(({ id }) => id === 'tailgate').parts.filter(({ id }) => id.startsWith('tailgate-') && id !== 'tailgate-panel');
	assert.ok(own.length > 15);
	for (const part of own) assert.deepEqual([...(part.nodes ?? []), ...(part.motion ?? []).flatMap(nodesOf)].filter((name) => !mine.nodes.has(name) && !fittings.nodes.has(name)), [], part.id);
	for (const [one, onto] of Object.entries(joins.body)) assert.ok(apart(at(mine, one), at(body, onto)) < 0.1, `${one} and ${onto} are apart: rebuild both`);
});

test('the struts reach from ball to ball, from 450 to 615.5 mm', () => {
	const [hinge, top, foot] = ['tailgate-insides', 'tailgate-strut-left', 'tailgate-strut-rod-left'].map((name) => at(mine, name));
	const opens = motions().get('tailgate-turn').limits.max;
	assert.ok(Math.abs(apart(top, foot) - 450) < 0.5);
	for (const deg of [0, 5, 20, 45, 70, opens]) {
		const t = (deg * Math.PI) / 180;
		const [y, z] = [top[1] - hinge[1], top[2] - hinge[2]];
		const now = [top[0], hinge[1] + y * Math.cos(t) - z * Math.sin(t), hinge[2] + z * Math.cos(t) + y * Math.sin(t)];
		const values = follow({ 'tailgate-turn': deg });
		assert.ok(Math.abs(apart(now, foot) - 450 - values['tailgate-strut-rod-slide']) < 1.5, `at ${deg} the balls are ${apart(now, foot).toFixed(1)} apart, and the strut is ${(450 + values['tailgate-strut-rod-slide']).toFixed(1)} long`);
		const way = Math.atan2(foot[2] - now[2], foot[1] - now[1]) - Math.atan2(foot[2] - top[2], foot[1] - top[1]);
		const turned = ((((way - t) * 180) / Math.PI + 540) % 360) - 180;
		assert.ok(Math.abs(turned - values['tailgate-strut-turn']) < 0.6, `at ${deg} the strut should have turned by ${turned.toFixed(1)}`);
	}
	assert.ok(Math.abs(follow({ 'tailgate-turn': opens })['tailgate-strut-rod-slide'] - 165.5) < 0.5);
});
