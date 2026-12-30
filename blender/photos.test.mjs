import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fit, project, sheet, start } from './photos.mjs';

const near = (a, b) => a.forEach((value, k) => assert.ok(Math.abs(value - b[k]) < 1e-9, `${a} is not ${b}`));

test('the sheet lies, turns, and stands where its sizes say', () => {
	const { 's-a0': [, , place] } = sheet('s', { a0: [0, 0] });
	near(place({}), [15, -15, 0]);
	near(place({ sX: 100, sZ: 7, sTurn: 90 }), [115, 15, 7]);
	near(place({ sLean: 90 }), [15, 0, -15]);
});

test('a sheet that leans gives an unknown box its scale', () => {
	const truth = { long: 640, wide: 410, high: 260, sX: -180, sY: 520, sZ: 40, sTurn: 23, sLean: 30 };
	const guess = { long: 600, wide: 440, high: 280, sX: -150, sY: 490, sZ: 20, sTurn: 15, sLean: 22 };
	const box = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]];
	const size = [4000, 3000];
	const PHOTOS = Object.fromEntries([[-1400, 300, 900], [600, 1900, 1000], [1700, -700, 1100]].map((eye, i) => {
		const photo = { size, eye, at: [250, 350, 80] };
		const see = (where) => [...project(start(photo), size, where(truth)), where];
		const points = Object.fromEntries(box.map((c, k) => [`box${k}`, see((s) => [c[0] * s.long, c[1] * s.wide, c[2] * s.high])]));
		const blank = sheet('s', Object.fromEntries(['a0', 'b1', 'c3', 'd2', 'a2', 'd0'].map((key) => [key, [0, 0]])));
		for (const [key, [, , where]] of Object.entries(blank)) points[key] = see(where);
		return [`photo${i}`, { ...photo, eye: eye.map((v) => v * 1.05), points }];
	}));
	for (const { name, value } of fit({ SIZES: guess, PHOTOS }).sizes) assert.ok(Math.abs(value - truth[name]) < 3, `${name}: ${value}, not ${truth[name]}`);
});
