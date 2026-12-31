/**
 * How everything in the car hangs together, without its shapes: the files' nodes, joined and mirrored by the same rules as on the site
 * (`src/car/car.ts`). For `things.ts`, which needs to know what's on a door before anybody opens the site.
 */
import { readFileSync } from 'node:fs';
import { Box3, Matrix4, Object3D, Vector3 } from 'three';
import { addRight } from '../../blender/right.mjs';
import { CORNERS, homeOf, listOf, seasonOf, shown } from '../src/car/pieces.ts';
import type { Season } from '../src/car/season.ts';
import { assemblies, joins, json, type RawPart } from './repo.ts';

interface GlbNode {
	name?: string;
	children?: number[];
	mesh?: number;
	matrix?: number[];
	translation?: [number, number, number];
	rotation?: [number, number, number, number];
	scale?: [number, number, number];
	extras?: Record<string, unknown>;
}
interface Glb {
	scenes: { nodes: number[] }[];
	nodes: GlbNode[];
	meshes: { primitives: { attributes: { POSITION: number } }[] }[];
	accessors: { min: number[]; max: number[] }[];
}
/** What the site hides, marks, and moves as one: a part's node, or a shape that belongs to no part. */
export interface Piece {
	node: string;
	/** A part's id. */
	part?: string;
	file: string;
	/** Of the two sets of wheels, the one it belongs to. */
	season?: Season;
	/** All nodes that it hangs on, from the nearest up. */
	on: string[];
	/** In meters: + is the car's left. */
	middle: [number, number, number];
}

/** Only the first chunk of a .glb: names, places, and boxes, without a single triangle. */
function open(file: string): Glb {
	const bytes = readFileSync(file);
	return JSON.parse(bytes.toString('utf8', 20, 20 + bytes.readUInt32LE(12)));
}

function build(name: string, { scenes, nodes, meshes, accessors }: Glb): Object3D {
	const make = (at: number): Object3D => {
		const { name: own, children, mesh, matrix, translation, rotation, scale, extras } = nodes[at];
		const node = new Object3D();
		node.name = own ?? '';
		node.userData = { ...extras, file: name };
		if (matrix) node.applyMatrix4(new Matrix4().fromArray(matrix));
		if (translation) node.position.fromArray(translation);
		if (rotation) node.quaternion.fromArray(rotation);
		if (scale) node.scale.fromArray(scale);
		if (mesh !== undefined) {
			const box = new Box3();
			for (const { attributes } of meshes[mesh].primitives) {
				const { min, max } = accessors[attributes.POSITION];
				box.union(new Box3(new Vector3().fromArray(min), new Vector3().fromArray(max)));
			}
			// A copy of the node keeps only what JSON has.
			node.userData.box = [...box.min.toArray(), ...box.max.toArray()];
		}
		for (const one of children ?? []) node.add(make(one));
		return node;
	};
	const root = new Object3D();
	root.name = `file-${name}`;
	root.userData.file = name;
	for (const at of scenes[0].nodes) root.add(make(at));
	return root;
}

export function pieces(list: RawPart[]): Piece[] {
	const top = new Object3D();
	const battery = json<{ points: { id: string; at: number[] }[] }>('frame/points.json').points.find(
		({ id }) => id === 'hybrid-battery-floor'
	)!;
	for (const [name, file] of assemblies()) {
		if (name === 'hardware') continue;
		const root = build(name, open(file));
		if (name === 'hybrid-battery') root.position.fromArray(battery.at.map((v) => v / 1000));
		top.add(root);
	}
	top.updateMatrixWorld(true);
	const nodes = new Map<string, Object3D>();
	for (const node of listOf(top))
		if (node.name && !nodes.has(node.name)) nodes.set(node.name, node);
	for (const [node, onto] of joins()) {
		const [one, other] = [nodes.get(node), nodes.get(onto)];
		if (one && other) other.attach(one);
	}
	addRight(top, CORNERS);
	top.updateMatrixWorld(true);

	const partOf = new Map(list.flatMap(({ id, nodes = [] }) => nodes.map((node) => [node, id])));
	const found = new Map<Object3D, { part?: string; box: Box3 }>();
	for (const node of listOf(top)) {
		const { box, shape } = node.userData as { box?: number[]; shape?: unknown };
		if ((!box && typeof shape !== 'string') || !shown(node)) continue;
		const { home, part } = homeOf(node, partOf, top);
		const one = found.get(home) ?? { part, box: new Box3() };
		found.set(home, one);
		one.box.union(
			box
				? new Box3().setFromArray(box).applyMatrix4(node.matrixWorld)
				: new Box3().expandByPoint(new Vector3().setFromMatrixPosition(node.matrixWorld))
		);
	}
	return [...found].map(([home, { part, box }]) => {
		const on: string[] = [];
		for (let up = home.parent; up && up !== top; up = up.parent) if (up.name) on.push(up.name);
		return {
			node: home.name,
			part,
			file: String(home.userData.file),
			season: seasonOf(home),
			on,
			middle: box.getCenter(new Vector3()).toArray()
		};
	});
}
