/** What counts as one piece of the car. The site and the build (`prepare/tree.ts`) both ask here, so that a name means the same to both. */
import type { Object3D } from 'three';
import type { Season } from './season.ts';

/** The right side of these is a mirrored copy: blender/right.mjs. */
export const CORNERS = ['front-left-side', 'rear-left-side'];

const bare = (name: string) => name.replace(/@right$/, '').replace(/^look-/, '');

/** The node that a shape goes with, and its part: the nearest above it that the parts list knows, or else the shape by itself. */
export function homeOf<T>(
	node: Object3D,
	partOf: ReadonlyMap<string, T>,
	top: Object3D
): { home: Object3D; part?: T } {
	for (let at: Object3D | null = node; at && at !== top; at = at.parent) {
		const part = partOf.get(at.name.replace(/@right$/, '')) ?? partOf.get(bare(at.name));
		if (part !== undefined) return { home: at, part };
	}
	return { home: node };
}
/** What only one side has is in the file for the left one, and so in both copies: `side` says which copy keeps it. */
export const shown = (node: Object3D) => {
	for (let one: Object3D | null = node; one; one = one.parent) {
		if (!one.visible) return false;
		const { side } = one.userData as { side?: string };
		if (side && (side === 'right') !== one.name.endsWith('@right')) return false;
	}
	return true;
};
/** Which wheels a node belongs to, if only one set has it. */
export const seasonOf = (node: Object3D): Season | undefined => {
	for (let one: Object3D | null = node; one; one = one.parent)
		if (one.userData.season) return one.userData.season;
	return undefined;
};
export const listOf = (root: Object3D) => {
	const out: Object3D[] = [];
	root.traverse((node) => out.push(node));
	return out;
};
