import { expect, test } from 'vitest';
import { washers } from '../../prepare/washers';
import { Washer, type WasherPack } from './washers';

const pack = await washers();
const LEVEL = 560;
const only = ({ ways }: WasherPack, side: RegExp) =>
	Object.fromEntries(Object.entries(ways).filter(([name]) => side.test(name)));
const front = () => new Washer(only(pack, /right|left/), LEVEL);
const rear = () => new Washer(only(pack, /rear/), LEVEL);
/** Runs it, and says after how many seconds water comes out, and how many ml left the tank. */
function run(one: Washer, seconds: number, on = true) {
	let used = 0;
	let first = Infinity;
	for (let t = 0; t < seconds; t += 0.02) {
		used += one.step(0.02, on, LEVEL);
		if (one.mouths.length) first = Math.min(first, t);
	}
	return { used, first };
}
const inside = (one: Washer) => one.lines.reduce((sum, line) => sum + line.mlAt(line.filled), 0);

test('the way goes through all parts in their order', () => {
	expect(rear().parts.map((one) => one.replace('washer-', ''))).toEqual([
		'hose-rear-1',
		'joint-rear-1',
		'hose-rear-2',
		'joint-rear-2',
		'hose-rear-3',
		'joint-rear-3',
		'hose-rear-4',
		'joint-rear-4',
		'hose-rear-5',
		'hose-rear-bend',
		'hose-rear-6-start',
		'elbow-rear',
		'hose-rear-6',
		'joint-rear-5',
		'hose-rear-7',
		'nozzle-rear'
	]);
	expect(front().parts).toEqual(expect.arrayContaining(['washer-valve', 'washer-nozzle-left']));
	expect(front().branches.map(({ nozzle }) => nozzle)).toEqual([
		'washer-nozzle-right',
		'washer-nozzle-left'
	]);
});

test('water gets to every nozzle, and to the rear one much later', () => {
	const [near, far] = [front(), rear()];
	const [a, b] = [run(near, 8), run(far, 8)];
	expect(near.mouths.map(({ nozzle }) => nozzle)).toEqual([
		'washer-nozzle-right',
		'washer-nozzle-left'
	]);
	expect(far.mouths.map(({ nozzle }) => nozzle)).toEqual(['washer-nozzle-rear']);
	expect(b.first).toBeGreaterThan(a.first * 1.5);
	expect(b.first).toBeLessThan(6);
	for (const { speed } of [...near.mouths, ...far.mouths]) {
		expect(speed).toBeGreaterThan(3);
		expect(speed).toBeLessThan(20);
	}
});

test('what leaves the tank is in the hoses, as long as nothing comes out', () => {
	const one = rear();
	const before = inside(one);
	const { used, first } = run(one, 1);
	expect(first).toBe(Infinity);
	expect(inside(one) - before).toBeCloseTo(used, 0);
});

test('the valve holds the water in front, and in the rear it runs back to the tank’s level', () => {
	const [near, far] = [front(), rear()];
	for (const one of [near, far]) run(one, 8);
	const full = inside(near);
	run(near, 20, false);
	expect(inside(near)).toBe(full);
	expect(run(near, 0.1).first).toBeLessThan(0.05);

	const { used } = run(far, 60, false);
	expect(used).toBeLessThan(-5);
	expect(far.trunk.place(far.trunk.filled)[1]).toBeCloseTo(LEVEL, -1);
	expect(far.mouths).toEqual([]);
});

test('with a part off, water comes out there, and nothing gets behind it', () => {
	for (const node of rear().parts) {
		const one = rear();
		one.take([node], LEVEL);
		run(one, 8);
		expect(one.mouths, node).toHaveLength(1);
		expect(one.mouths[0].nozzle, node).toBeUndefined();
		const { from } = one.trunk.pieces.find((piece) => piece.node === node)!;
		expect(one.trunk.filled, node).toBeLessThanOrEqual(from + 1e-6);
	}
	const one = front();
	one.take(['washer-hose-front-6'], LEVEL);
	run(one, 8);
	expect(one.mouths.filter(({ nozzle }) => nozzle === 'washer-nozzle-left')).toEqual([]);
	expect(one.branches[1].full).toBe(true);
});

test('a hose that’s off below the level empties the tank by itself, and one above it doesn’t', () => {
	const [sill, roof] = [rear(), rear()];
	sill.take(['washer-hose-rear-4'], 900);
	roof.take(['washer-hose-rear-6'], LEVEL);
	for (const one of [sill, roof]) run(one, 8);
	for (let t = 0; t < 10; t += 0.02) sill.step(0.02, false, 900);
	run(roof, 10, false);
	expect(sill.mouths).toHaveLength(1);
	expect(roof.mouths).toEqual([]);
});

test('an empty tank gives nothing', () => {
	const one = front();
	expect(one.step(1, true, undefined)).toBe(0);
	expect(one.mouths).toEqual([]);
});

test('all three nozzles’ ways are free in the model', () => {
	for (const [name, { blocked }] of Object.entries(pack.jets))
		expect(blocked, name).toBeUndefined();
});
