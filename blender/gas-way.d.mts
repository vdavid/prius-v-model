export type At = [number, number, number];
export interface Walk {
	long: number;
	marks: number[];
	at(far: number): At;
}
export const TRUNK: At[];
export const TWIGS: At[][];
export const WAYS: Walk[];
export const HOT: number;
export const COLD: number;
export const DISC: number;
export const MOST: number;
export function walk(points: At[]): Walk;
export function gasOf(engine: { load: number; temp: number; soot?: number }): {
	open: number;
	share: number;
	wanted: number;
	heat: number;
	pull: number;
};
