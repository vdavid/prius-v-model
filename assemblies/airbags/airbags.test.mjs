/** node --test assemblies/airbags/airbags.test.mjs. Fails when the cabin has changed so much that `node blender/airbags-open.mjs` has to run again. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { gunzipSync } from 'node:zlib';
import { read } from '../../blender/airbag-cloth.mjs';
import { BAGS, FILE, cabin, roomOf } from '../../blender/airbags-open.mjs';

const raw = gunzipSync(readFileSync(FILE)), bags = read(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length));
const volume = ({ frames, faces }, k) => {
	const p = frames[k];
	let sum = 0;
	for (let i = 0; i < faces.length; i += 3) {
		const [a, b, c] = [faces[i] * 3, faces[i + 1] * 3, faces[i + 2] * 3];
		sum += p[a] * (p[b + 1] * p[c + 2] - p[b + 2] * p[c + 1]) + p[a + 1] * (p[b + 2] * p[c] - p[b] * p[c + 2]) + p[a + 2] * (p[b] * p[c + 1] - p[b + 1] * p[c]);
	}
	return (sum / 6) * 1000;
};

test('it stays small enough to load with the drive', () => assert.ok(readFileSync(FILE).length < 300e3));
test('front bags fill, and then lose their gas. The curtain keeps its own', () => {
	const most = (id) => Math.max(...bags[id].frames.map((_, k) => volume(bags[id], k))), last = (id) => volume(bags[id], bags[id].frames.length - 1);
	// Published for European bags: some 35 and 65 l (cita-airbag-test).
	assert.ok(most('driver') > 28 && most('driver') < 42, `driver ${most('driver')}`);
	assert.ok(most('passenger') > 42 && most('passenger') < 80, `passenger ${most('passenger')}`);
	for (const id of ['driver', 'passenger', 'knee', 'side']) assert.ok(last(id) < most(id) * 0.35, `${id} ends with ${last(id)} l`);
	assert.ok(last('curtain') > most('curtain') * 0.7);
});
test('nothing of them is in the wheel, the dashboard, the windshield, or a seat', async () => {
	const pieces = await cabin();
	for (const id of Object.keys(BAGS)) {
		const room = roomOf(id, pieces), first = bags[id].times.findIndex((ms) => ms > bags[id].times.at(-9) - 1);
		let deep = 0, many = 0;
		for (const one of bags[id].frames.slice(first)) for (let i = 0; i < one.length; i += 3) {
			const d = room.at(one[i] * 1000, one[i + 1] * 1000, one[i + 2] * 1000);
			deep = Math.min(deep, d);
			if (d < -4) many++;
		}
		assert.ok(deep > -30 && many < one(bags[id]) * 0.01, `${id}: ${many} points up to ${-deep.toFixed(0)} mm deep. Run node blender/airbags-open.mjs`);
	}
});
const one = ({ frames }) => (frames[0].length / 3) * 9;
