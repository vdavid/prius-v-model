import assert from 'node:assert/strict';
import { test } from 'node:test';
import { COLD, DISC, gasOf, HOT, MOST, WAYS } from './gas-way.mjs';

test('the four ways are about equally long, and pass the cooler before the valve', () => {
	const long = WAYS.map((one) => one.long);
	assert.ok(Math.max(...long) - Math.min(...long) < 0.01, long.join());
	assert.ok(0 < HOT && HOT < COLD && COLD < DISC && DISC < long[0]);
});
test('the valve is shut in a cold engine and when it idles, and open under load', () => {
	assert.equal(gasOf({ load: 40, temp: 20 }).open, 0);
	assert.equal(gasOf({ load: 0, temp: 90 }).open, 0);
	assert.ok(gasOf({ load: 100, temp: 90 }).share > MOST - 0.1);
});
test('soot makes it open farther, and still less gets through', () => {
	const [clean, dirty] = [0, 90].map((soot) => gasOf({ load: 60, temp: 90, soot }));
	assert.ok(dirty.open > clean.open && dirty.share < clean.share / 2 && dirty.heat > clean.heat);
});
