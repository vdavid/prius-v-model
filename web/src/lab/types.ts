/** What `prepare/lab.ts` hands to the lab's views. */

/** Where a grid of cubes lies: millimeters in the car's axes, `h` a cube's edge. */
export interface Frame {
	n: [number, number, number];
	low: [number, number, number];
	h: number;
}
export type Spot = [number, number, number];

/** What the project's own rain test found, from docs/rain.md. */
export interface RainFound {
	/** Where water stands. */
	stands: { ml: number; deep: number; at: Spot; on: string[] }[];
	/** Where it gets in though it shouldn't. */
	into: { where: string; wide: number; between: string[]; at: Spot }[];
	dry: string[];
}
/** The same for a loop, from docs/leaks.md. */
export interface LoopFound {
	/** Liters, with its tank at its mark. */
	full?: number;
	published?: string;
	leaks: { wide: number; at: Spot; between: string[] }[];
	air?: string;
}
export interface SpringFound {
	/** N/mm, the softest and the stiffest it may be. */
	rate: [number, number];
	/** How much farther the wheel moves than the spring. */
	lever: number;
	length: [number, number];
	free: number;
	solid: number;
}
export interface BalanceFound {
	curb: [number, number];
	front: [number, number];
	/** The most that the car and one axle may carry, in kg. */
	most: number;
	axle: number;
	/** Of the weight's middle, in mm above the ground. */
	high: number;
	springs: { front: SpringFound; rear: SpringFound };
	/** `[degrees, Nm it needs, Nm the struts give]`. */
	gate: { kg: number; steps: [number, number, number][] };
	hood: { kg: number; edge: number; rod: number };
}
export interface Contact {
	parts: [string, string];
	/** `[pose, mm deep, left, up, front]`. */
	seen: [number, number, number, number, number][];
}
export interface ContactRun {
	day: string;
	poses: number[];
	/** How many pairs touch at rest already. They aren't in `found`. */
	rest: number;
	found: Contact[];
}
export interface Pack {
	url: string;
	bytes: number;
	/** When its test ran, and whether the model or the test changed since. */
	day: string;
	old: boolean;
}
export interface Lab {
	/** Results by view, such as `rain-car`. One without any result is missing. */
	packs: Record<string, Pack>;
	rain: Record<string, RainFound>;
	loops: Record<string, LoopFound>;
	balance?: BalanceFound;
	/** Where the washers' ways are (`washing/washers.ts`), read off the model by the build. */
	washers?: string;
}

export interface RainPack extends Frame {
	id: string;
	/** Below this height, water is gone. */
	gone: number;
	dry: { name: string; box: [Spot, Spot] }[];
	sky: boolean;
	lids?: Record<string, { joint: string; node: string }>;
}
export interface LoopPack extends Frame {
	id: string;
	name: string;
	published?: number;
	pumped: boolean;
	from: number[];
	gates: { late: boolean; cubes: number[] }[];
	parts: string[];
	places: { name: string; cube: number }[];
}
