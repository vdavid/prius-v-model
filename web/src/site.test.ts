/** What `prepare/` made of the repo, and that the site can use it. Needs `pnpm prepare-data` first, as `pnpm build` does. */
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { expect, test } from 'vitest';
import { course as readCourse } from '../prepare/facts.ts';
import { folder, MOST } from '../prepare/lab-tests.ts';
import { assemblies, root } from '../prepare/repo.ts';
import { LAYERS, ORDER } from './car/layers';
import { Motion, type Joint } from './car/motion';
import { WHEEL_RPM } from './car/rpm';
import { speedOf } from './course/generator/gears';
import type { Manifest, PartFacts, Progress } from './facts';
import course from './generated/course.en.json';
import manifestJson from './generated/manifest.json';
import progressJson from './generated/progress.json';
import { T } from './texts';
import { search } from './words';

const manifest = manifestJson as unknown as Manifest;
const progress = progressJson as Progress;
const open = <T>(url: string) =>
	JSON.parse(gunzipSync(readFileSync(join(root, 'web/public', url))).toString()) as T;
const parts = open<PartFacts[]>(manifest.facts.en);
const motion = new Motion(open<{ joints: Joint[]; couplings: never[] }>(manifest.motion));

test('every assembly is there, and small enough for Cloudflare', () => {
	expect(manifest.files.map(({ name }) => name)).toEqual(assemblies().map(([name]) => name));
	for (const { name, bytes } of manifest.files) expect(bytes, name).toBeLessThan(25 * 1024 * 1024);
	for (const name of ORDER.flat()) expect(manifest.files.map((one) => one.name)).toContain(name);
});
test('the lab’s results stay small, since git keeps every version of them', () => {
	const sizes = readdirSync(folder).map((name) => statSync(join(folder, name)).size);
	expect(sizes.reduce((sum, one) => sum + one, 0)).toBeLessThan(MOST);
});
test('every layer has parts and files', () => {
	for (const { id } of LAYERS) {
		expect(
			parts.some(({ layer }) => layer === id),
			id
		).toBe(true);
		expect(
			manifest.files.some(({ layers }) => layers.includes(id)),
			id
		).toBe(true);
	}
});
test('the site has words for all that the parts list says', () => {
	for (const { id, shape, place, purpose, features, compared } of parts) {
		if (compared) expect(T.car.compared[compared.kind], `${id}: ${compared.kind}`).toBeDefined();
		expect(T.car.shapes[shape], `${id}: ${shape}`).toBeDefined();
		expect(T.car.places[place], `${id}: ${place}`).toBeDefined();
		for (const { sure } of [...(purpose ? [purpose] : []), ...features])
			expect(T.car.sure[sure], `${id}: ${sure}`).toBeDefined();
	}
});
test('the numbers add up', () => {
	const { snapshot } = progress;
	expect(progress.modeled).toBe(parts.length);
	expect(snapshot.systems.reduce((sum, { named }) => sum + named, 0)).toBe(snapshot.named);
	const placed = Object.values(snapshot.placed).reduce((sum, one) => sum + one, 0);
	expect(snapshot.systems.reduce((sum, { modeled }) => sum + modeled, 0)).toBe(placed);
	expect(placed).toBeLessThanOrEqual(snapshot.named);
	for (const { id } of snapshot.systems) expect(progress.systems[id], id).toBeDefined();
});
test('the course has its units', () => {
	expect(course.groups).toHaveLength(readCourse().length);
	expect(course.children).toHaveLength(6);
	for (const { name, lessons } of course.groups.flatMap((one) => one.units))
		expect(lessons.length, name).toBeGreaterThan(0);
	// What the units say has to be there, or the page has empty lines.
	for (const { name, model, car, gaps } of course.groups.flatMap((one) => one.units))
		expect([model, car, gaps].every(Boolean), name).toBe(true);
});
test('the lesson’s numbers come out of the car’s own gears', () => {
	const at = (kmh: number, rpm: number) =>
		motion.follow({ 'differential-turn': kmh * WHEEL_RPM, 'crankshaft-turn': rpm }, true);
	expect(at(50, 0)['power-split-sun-turn']).toBeCloseTo(-4044, -0.5);
	expect(at(50, 0)['ring-gear-turn']).toBeCloseTo(1556, -0.5);
	expect(at(0, 1000)['power-split-sun-turn']).toBeCloseTo(3600);
	expect(at(50, 1123)['power-split-sun-turn']).toBeCloseTo(0, -1.5);
	expect(Math.round(at(90, 1800)['power-split-sun-turn'] / 100)).toBe(-8);
	for (const kmh of [0, 35, 120])
		for (const rpm of [0, 1500, 3000])
			expect(speedOf({ kmh, rpm })).toBeCloseTo(at(kmh, rpm)['power-split-sun-turn'], -1);
});
test('what the Move tab opens exists, and one door moves alone', () => {
	for (const id of [
		'front-door-turn',
		'rear-door-turn',
		'hood-turn',
		'hood-prop-rod-turn',
		'tailgate-turn',
		'steering-wheel-turn',
		'wiper-crank-turn',
		'front-hub-turn',
		'rear-hub-turn'
	])
		expect(motion.joints.has(id), id).toBe(true);
	for (const id of ['front-door-turn', 'rear-door-turn', 'hood-turn', 'tailgate-turn'])
		expect(motion.joints.get(id)!.limits!.max, id).toBeGreaterThan(30);
	const pose = motion.pose({ 'front-door-turn/front-door-left': 40 });
	expect(pose.get('front-door-left')?.turn).toBe(40);
	expect(pose.get('front-door-right')?.turn ?? 0).toBe(0);
});
test('search finds the plain name first', () => {
	expect(search(parts, 'front caliper')[0].id).toBe('front-caliper');
	expect(search(parts, 'zzz')).toEqual([]);
});
