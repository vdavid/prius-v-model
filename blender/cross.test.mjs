import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { globSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { solids } from './cross.mjs';

const box = ({ points }) => [0, 1, 2].map((k) => points.reduce(([low, high], v, i) => (i % 3 === k ? [Math.min(low, v), Math.max(high, v)] : [low, high]), [1e9, -1e9]));
const near = (a, b, off, what) => assert.ok(Math.abs(a - b) <= off, `${what}: ${a} is not ${b} +- ${off}`);

test('the right side is the left one mirrored, each drive shaft is on its own side, and steering moves both', async () => {
	const pieces = await solids(['steering-and-suspension', 'brakes-and-wheels']);
	const get = (name) => box(pieces.find((one) => one.name === name));
	const [left, right] = [get('look-front-knuckle'), get('look-front-knuckle@right')];
	near(left[0][1], -right[0][0], 0.1, 'outside');
	near(left[1][0], right[1][0], 0.1, 'below');
	const names = new Set(pieces.map(({ name }) => name));
	assert.ok(names.has('look-drive-shaft-left') && !names.has('look-drive-shaft-left@right') && names.has('look-drive-shaft-right@right') && !names.has('look-drive-shaft-right'));
	assert.ok(![...names].some((name) => name.includes('winter')), 'one set of wheels');
	const turned = await solids(['steering-and-suspension', 'brakes-and-wheels'], { 'steering-wheel-turn': 595.8 });
	// To the left: the left wheel's front moves inward, and the right one's outward.
	const disc = (list, name) => box(list.find((one) => one.name === name))[0];
	assert.ok(disc(turned, 'front-brake-disc')[0] < disc(pieces, 'front-brake-disc')[0] - 40 && disc(turned, 'front-brake-disc@right')[0] < disc(pieces, 'front-brake-disc@right')[0] - 20);
});

const made = globSync(join(import.meta.dirname, '../private/imports/ai-triposg/parts/front-knuckle.*.stl')).length;
test('a hybrid part stands where ours does, on both sides, and moves along', { skip: !made && 'private/ has none here' }, async () => {
	for (const joints of [{}, { 'steering-wheel-turn': 595.8 }]) {
		const pieces = await solids(['steering-and-suspension'], joints, { hybrids: true });
		for (const side of ['', '@right']) {
			const [hybrid, drawn] = [pieces.find((one) => one.hybrid && one.name === `front-knuckle${side}`), pieces.find((one) => one.drawn && one.name === `look-front-knuckle${side}`)];
			box(hybrid).forEach((ends, k) => ends.forEach((v, i) => near(v, box(drawn)[k][i], 15, `front-knuckle${side}, axis ${k}`)));
		}
	}
	assert.ok(!(await solids(['steering-and-suspension'])).some((one) => one.hybrid || one.drawn), 'only when asked for');
});

test('MEANT and overlaps.json: exact names, `look-` and `@right` left out, and no hose or box is allowed everything', () => {
	const code = `
import sys; sys.path.insert(0, ${JSON.stringify(import.meta.dirname)}); sys.dont_write_bytecode = True
from meant import fits, too_wide
assert fits(('a-hose', 'tank$'), 'tank', 'a-hose-2') and not fits(('a-hose', 'tank$'), 'a-hose', 'tank-cap')
assert fits(('arm', 'nut'), 'look-nut-3@right', 'look-arm@right') and not fits(('look-', 'nut'), 'arm', 'nut')
assert too_wide(('a-hose', '')) and not too_wide(('a-hose-clamp', '')) and not too_wide(('a-hose', 'tank'))
`;
	const { status, stderr } = spawnSync('python3', ['-c', code], { encoding: 'utf8' });
	assert.equal(status, 0, stderr);
	for (const { pair, most, why } of JSON.parse(readFileSync(join(import.meta.dirname, 'overlaps.json'), 'utf8'))) assert.ok(pair.length === 2 && pair.every(Boolean) && most > 0 && why, JSON.stringify(pair));
});
