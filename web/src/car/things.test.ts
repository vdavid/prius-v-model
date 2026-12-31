/** Every thing of prepare/things-list.ts finds its parts in today's models, and its links keep their names. */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { Box3, Vector3 } from 'three';
import { expect, test } from 'vitest';
import { parts as readParts, root } from '../../prepare/repo.ts';
import { findThings } from '../../prepare/things.ts';
import { read, write, type View } from './address';
import { spread, stacked } from './apart';
import manifest from '../generated/manifest.json';
import { Looking } from './looking.svelte';
import { Things } from './things';

const list = readParts();
const { data, problems } = findThings(list);
const things = new Things(data);
const nameOf = new Map(list.map(({ id, name }) => [id, name]));
const partsOf = (ref: string) => things.partsOf(things.find(ref)!.pieces);
const nodesOf = (ref: string) => things.nodesOf(things.find(ref)!.pieces);

test('every line of the list finds something, and the site has what it finds', () => {
	expect(problems).toEqual([]);
	const file = readFileSync(join(root, 'web/public', manifest.things.en));
	expect(JSON.parse(gunzipSync(file).toString())).toEqual(JSON.parse(JSON.stringify(data)));
	expect(things.all.length).toBeGreaterThan(100);
});
test('no two things are the same', () => {
	const seen = new Map<string, string>();
	for (const { id, name, pieces } of things.all) {
		const key = pieces.join();
		expect(seen.get(key), `${id} has what ${seen.get(key)} has`).toBeUndefined();
		seen.set(key, id);
		expect(name, id).toMatch(/^[A-Z0-9]/);
	}
});
test('left and right have the same parts', () => {
	const only = {
		'drivers-door': ['front-door-master-switch', 'mirror-switch'],
		'passengers-door': ['front-door-passenger-window-switch']
	};
	for (const [left, right] of [
		['left-mirror', 'right-mirror'],
		['drivers-door', 'passengers-door'],
		['rear-left-door', 'rear-right-door'],
		['front-left-wheel', 'front-right-wheel'],
		['rear-left-wheel', 'rear-right-wheel'],
		['left-headlight', 'right-headlight']
	]) {
		const without = (id: string) =>
			partsOf(id)
				.filter((part) => !(only[id as keyof typeof only] ?? []).includes(part))
				.sort();
		expect(without(left), left).toEqual(without(right));
		const [one, other] = [nodesOf(left), nodesOf(right)];
		expect([...one].filter((node) => other.has(node))).toEqual([]);
	}
});
test('a thing has what’s inside it', () => {
	expect(partsOf('left-mirror')).toEqual(
		expect.arrayContaining(['door-mirror-glass', 'mirror-turn-signal', 'mirror-fold-motor'])
	);
	expect(partsOf('front-left-wheel')).toEqual(
		expect.arrayContaining(['tire', 'front-caliper', 'front-brake-disc'])
	);
	expect(partsOf('tailgate')).toEqual(expect.arrayContaining(['rear-window', 'rear-wiper-motor']));
	expect(nodesOf('right-drive-shaft')).not.toContain('look-drive-shaft-right');
});
test('a path goes from the biggest to the smallest, each inside the one before', () => {
	const glass = things.at('mirror-glass-left')!;
	expect(glass.ref).toBe('door-mirror-glass@left-mirror');
	expect(things.path(glass).map(({ id }) => id)).toEqual(['drivers-door', 'left-mirror']);
	for (const thing of things.all) {
		const path = things.path(things.find(thing.id)!);
		for (const [k, one] of path.entries()) {
			const inner = new Set(one.pieces);
			for (const piece of path[k + 1]?.pieces ?? thing.pieces) expect(inner).toContain(piece);
		}
	}
});
test('names stand for one thing each, and unknown ones for none', () => {
	// A part may be called like a thing. Then the thing has the short name.
	expect(things.find('hood')?.thing?.name).toBe('Hood');
	expect(things.find('part:hood')?.part).toBe('hood');
	expect(things.refOf('hood')).toBe('part:hood');
	for (const id of data.parts) {
		expect(things.find(things.refOf(id))?.part).toBe(id);
		expect(nameOf.has(id), id).toBe(true);
	}
	for (const [node, part] of data.pieces) {
		const found = things.at(node)!;
		expect(found.part, node).toBe(data.parts[part]);
		expect(things.nodesOf(found.pieces), node).toContain(node);
		expect(things.find(found.ref), found.ref).toEqual(found);
	}
	for (const ref of ['', 'nonsense', 'tire@left-mirror', 'tire@nonsense', '__proto__'])
		expect(things.find(ref), ref).toBeUndefined();
	const renamed = new Things({
		...data,
		things: [{ id: 'a', name: 'A', was: ['b'], pieces: [0] }],
		known: []
	});
	expect(renamed.find('b')?.ref).toBe('a');
});
test('the search has other words for things', () => {
	expect(things.search('side mirror').other[0].id).toBe('left-mirror');
	expect(things.search('passenger seat').named[0].id).toBe('passengers-seat');
	expect(things.search('exhaust pipe').other[0].id).toBe('exhaust');
});
test('an address says what shows, and reads back the same', () => {
	const none: View = { hide: [], off: [], apart: 0, through: false };
	expect(write(none)).toBe('');
	expect(write({ ...none, show: 'left-mirror', pick: 'left-mirror', apart: 0.5 })).toBe(
		'?show=left-mirror&apart=0.5'
	);
	const all: View = {
		show: 'drivers-door',
		pick: 'door-mirror-glass@left-mirror',
		hide: ['part:hood', 'tire'],
		off: ['body', 'doors'],
		apart: 1,
		through: true
	};
	expect(read(write(all))).toEqual(all);
	const engine = { ...none, off: read('?layers=engine').off };
	expect(engine.off).toHaveLength(14);
	expect(write(engine)).toBe('?layers=engine');
	expect(read(write({ ...none, off: [...engine.off, 'engine'] })).off).toHaveLength(15);
	expect(read('?apart=x&layers=&hide=,')).toEqual({ ...none, show: undefined, pick: undefined });
	const long = Array.from({ length: 200 }, (_, k) => `some-part-${k}`);
	expect(write({ ...none, hide: long })).toBe('');
});
test('pieces come apart along one line, clear of each other', () => {
	const plate = (z: number, wide = 1) =>
		new Box3(new Vector3(-wide, -wide, z), new Vector3(wide, wide, z + 0.1));
	const boxes = [plate(0.2), plate(0), plate(0.1), plate(0.05, 0.2)];
	expect(stacked(boxes)).toBe('z');
	const ways = spread(boxes, 'z');
	const apart = boxes.map((box, k) => box.clone().translate(ways[k]));
	for (const [k, one] of apart.entries())
		for (const other of apart.slice(k + 1)) expect(one.intersectsBox(other)).toBe(false);
	const order = [...apart.keys()].sort((a, b) => apart[a].min.z - apart[b].min.z);
	expect(order).toEqual([1, 3, 2, 0]);
	expect(spread([], 'x')).toEqual([]);
});
test('a second tap picks the next bigger thing, and hiding can be undone', () => {
	const look = new Looking();
	look.things = things;
	const taps = Array.from({ length: 4 }, () => look.tap('mirror-glass-left')?.ref);
	expect(taps).toEqual([
		'door-mirror-glass@left-mirror',
		'left-mirror',
		'drivers-door',
		'door-mirror-glass@left-mirror'
	]);
	look.hide(look.picked!);
	expect(look.picked).toBeUndefined();
	expect(look.count).toBe(1);
	expect(look.goneNodes).toEqual(new Set(['mirror-glass-left']));
	look.hide(things.find('hood')!);
	look.showAll();
	expect(look.count).toBe(0);
	look.undo();
	expect(look.gone).toEqual(['door-mirror-glass@left-mirror', 'hood']);
	look.undo();
	look.unhide(things.find('left-mirror')!);
	expect(look.count).toBe(0);
	look.only = things.find('left-mirror');
	look.hide(things.find('left-mirror')!);
	expect(look.only).toBeUndefined();
});
