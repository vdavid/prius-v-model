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
