/** The shapes of what `prepare/` writes for the site. */
import type { LayerId } from './car/layers.ts';
import type { Lang } from './course/types.ts';

export interface Weight {
	/** One number, or the lowest and highest that sources give. */
	kg: number[];
	from: string[];
}
export interface PartFacts {
	id: string;
	name: string;
	/** Its English name, where `name` is in Hungarian: the search finds both. */
	english?: string;
	layer: LayerId;
	nodes: string[];
	quantity?: number;
	number?: string;
	material?: string;
	weight?: Weight;
	/** How true its shape is: docs/format.md, "Grades". */
	shape: string;
	/** How we know where it sits: docs/format.md, `place`. */
	place: string;
	/** The name of the part that its place follows from. */
	beside?: string;
	purpose?: { text: string; sure: string };
	features: { name: string; text: string; sure: string; model: string }[];
	compared?: { kind: string; text: string; sure: string };
}

/** What only the private catalog can tell, written by `pnpm progress`. */
export interface Snapshot {
	date: string;
	named: number;
	placed: {
		reason: number;
		unwritten: number;
		guessed: number;
		room: number;
		shared: number;
	};
	systems: { id: string; named: number; modeled: number }[];
}
export interface Progress {
	snapshot: Snapshot;
	/** Their names by id. */
	systems: Record<string, string>;
	list: number;
	modeled: number;
	shapes: Record<string, number>;
	places: Record<string, number>;
	moving: number;
	joints: number;
	couplings: number;
	reasons: Record<string, number>;
	weights: number;
}

export type Mark = 'ready' | 'fix' | 'missing';
export interface Lesson {
	name: string;
	/** Its name in docs/course.md, which stays in English. */
	plan: string;
	mark: Mark;
	minutes: number;
	goal: string;
}
export type Course = {
	name: string;
	intro: string;
	units: {
		id: string;
		number: number;
		name: string;
		question: string;
		lessons: Lesson[];
		/** What one does with the model, and with one's own car. */
		model: string;
		car: string;
		/** What the model still lacks for it. */
		gaps: string;
	}[];
}[];

export interface CarFile {
	name: string;
	url: string;
	/** As it's loaded, and unpacked. */
	bytes: number;
	raw: number;
	layers: LayerId[];
}
export interface Manifest {
	files: CarFile[];
	/** What the site says about the parts, per language. */
	facts: Record<Lang, string>;
	motion: string;
	/** What people call things, and what's in them: src/car/things.ts. */
	things: Record<Lang, string>;
	/** How the airbags open: assemblies/airbags/open.bin. */
	airbags: { url: string; bytes: number };
	joins: [string, string][];
	/** Where the hybrid battery's file has its origin, in the car's meters. All others share the car's. */
	battery: [number, number, number];
}
