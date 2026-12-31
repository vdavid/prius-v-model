import assert from 'node:assert/strict';
import { join } from 'node:path';
import { test } from 'node:test';
import { seats } from '../../blender/seats.test.mjs';
import { POSES, blocks, fits, sizes, space } from './space.mjs';

const it = await seats(join(import.meta.dirname, 'load-floor.glb'), ['boot-trim', 'cabin-trim']);
const near = (value, wanted, within, what) => assert.ok(Math.abs(value - wanted) <= within, `${what}: ${value.toFixed(0)}, not ${wanted}`);
const [seven, five, two] = Object.values(POSES).map(space);

test('nodes and joints agree with the parts list', () => it.agrees());

test('the load space has the published sizes', () => {
	// Backs lean, so a few cm above the floor each length is up to 35 shorter than at it.
	near(sizes(seven).length, 375, 45, 'length with all seats');
	near(sizes(five).length, 985, 45, 'length with five');
	near(sizes(two).length, 1830, 60, 'length with two');
	near(sizes(five).between, 995, 25, 'between the arches');
	near(sizes(five).widest, 1580, 20, 'behind the arches');
});

test('the headlining leaves the published heights', () => {
	near(sizes(seven).height, 730, 15, 'height with all seats');
	near(sizes(five).height, 775, 25, 'height with five');
});

test('and the published volumes, within a sixth', () => {
	// Toyota counts blocks of one liter, which also leave gaps between them. So the small space comes out bigger.
	for (const [free, liters] of [[seven, 232], [five, 784], [two, 1750]]) near(sizes(free).volume, liters, liters / 6, 'liters');
});

test('with all seats up, Toyota’s 232 blocks lie between what we could stack and all the free room', () => {
	const { length, volume } = sizes(seven), stacked = blocks(seven, length);
	assert.ok(stacked < 232 && volume > 232, `${stacked} blocks, ${volume.toFixed(0)} l`);
});

test('a box fits only when the seats are down', () => {
	const box = [1500, 900, 500];
	assert.equal(fits(seven, ...box), null);
	assert.equal(fits(five, ...box), null);
	assert.ok(fits(two, ...box));
	assert.equal(fits(two, 1000, 1200, 300), null, 'too wide for the tailgate');
});
