declare module '*/couplings.mjs' {
	export function follow(
		given: Record<string, number>,
		options?: { speeds?: boolean; all?: unknown; joints?: unknown }
	): Record<string, number>;
}
declare module '*/motions.mjs' {
	export function nodesOf(joint: unknown): string[];
	export function place(joint: unknown, by: number, nth?: number): unknown;
	export function readId(id: string): unknown;
}
declare module '*/airbag-cloth.mjs' {
	import type { Group, Material, Matrix4, BufferGeometry, Mesh, Texture } from 'three';
	/** Milliseconds since its spark. */
	interface Moves {
		set(ms: number): unknown;
		free(): void;
	}
	export interface BagData {
		id: string;
		spark: number;
		times: number[];
	}
	export function read(buffer: ArrayBuffer): Record<string, BagData>;
	export function cloth(
		three: unknown,
		bag: BagData,
		material: Material,
		more?: { mirrored?: boolean; dark?: Material }
	): Moves & { mesh: Mesh; last: number };
	export function weave(
		three: unknown,
		draw: (wide: number, high: number) => HTMLCanvasElement
	): Texture;
	export const TEARS: Record<string, { node: string }>;
	export function flaps(
		three: unknown,
		list: { geometry: BufferGeometry; matrix: Matrix4; material: Material }[],
		id: string
	): Moves & { group: Group };
}
declare module '*/right.mjs' {
	export function addRight(pack: unknown, corners: string[]): void;
}
declare module '*/flow.mjs' {
	export function rims(grid: unknown): Int16Array;
}
declare module '*/leak-systems.mjs' {
	export const SYSTEMS: Record<string, { assemblies: string[] }>;
}
declare module '*/pack.mjs' {
	export function hash(...data: (string | Buffer)[]): string;
}
