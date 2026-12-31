/**
 * What one can pick, show alone, hide, and link to: a thing such as a door, one part, or a part within a thing, such as the left mirror's glass.
 * Knows nothing of three.js: it talks in names of nodes, which `Car` turns into shapes. The build makes the data: prepare/things.ts.
 */
import type { Season } from './season.ts';

export interface Thing {
	id: string;
	name: string;
	also?: string;
	was?: string[];
	axis?: 'x' | 'y' | 'z';
	/** Its face is to the rear, as a dashboard's. */
	back?: true;
	/** Numbers in `ThingsData.pieces`. */
	pieces: number[];
}
export interface ThingsData {
	/** Ids of all parts that have a shape. */
	parts: string[];
	files: string[];
	/** Node, its part's number or -1, and its file's number. */
	pieces: [string, number, number][];
	things: Thing[];
	/** The well-known ones, by id. */
	known: string[];
	/** What only one set of wheels has. */
	summer: number[];
	winter: number[];
}

/** `left-mirror`, `front-caliper`, or `door-mirror-glass@left-mirror`: a string, so that it fits into an address and can be compared. */
export type Ref = string;

/** A thing, or a part, and where in the car it is. */
export interface Found {
	ref: Ref;
	thing?: Thing;
	/** A part's id. */
	part?: string;
	pieces: ReadonlySet<number>;
}

const PART = 'part:';

export class Things {
	readonly all: Thing[];
	readonly known: Thing[];
	readonly #data: ThingsData;
	readonly #byId = new Map<string, Thing>();
	readonly #sets = new Map<Thing, ReadonlySet<number>>();
	readonly #ofPart = new Map<string, number[]>();
	readonly #at = new Map<string, number>();
	readonly #found = new Map<Ref, Found | undefined>();

	constructor(data: ThingsData) {
		this.#data = data;
		this.all = data.things;
		for (const thing of data.things) {
			this.#byId.set(thing.id, thing);
			this.#sets.set(thing, new Set(thing.pieces));
		}
		// An old name never hides a new one.
		for (const thing of data.things)
			for (const id of thing.was ?? []) if (!this.#byId.has(id)) this.#byId.set(id, thing);
		this.known = data.known.map((id) => this.#byId.get(id)!);
		data.pieces.forEach(([node, part], k) => {
			this.#at.set(node, k);
			const id = data.parts[part];
			if (id === undefined) return;
			const list = this.#ofPart.get(id);
			if (list) list.push(k);
			else this.#ofPart.set(id, [k]);
		});
	}

	/** What a name stands for, or `undefined` for one that we don't know. */
	find(ref: Ref): Found | undefined {
		if (!this.#found.has(ref)) this.#found.set(ref, this.#read(ref));
		return this.#found.get(ref);
	}
	#read(ref: Ref): Found | undefined {
		const [name, within] = ref.split('@');
		if (within === undefined && !name.startsWith(PART)) {
			const thing = this.#byId.get(name);
			if (thing) return { ref: thing.id, thing, pieces: this.#sets.get(thing)! };
		}
		const part = name.replace(PART, '');
		const all = this.#ofPart.get(part);
		if (!all) return undefined;
		const own = this.#byId.has(part) ? PART + part : part;
		if (within === undefined) return { ref: own, part, pieces: new Set(all) };
		const thing = this.#byId.get(within);
		if (!thing) return undefined;
		const inside = this.#sets.get(thing)!;
		const pieces = all.filter((k) => inside.has(k));
		if (!pieces.length) return undefined;
		return pieces.length === all.length
			? { ref: own, part, pieces: new Set(all) }
			: { ref: `${own}@${thing.id}`, part, pieces: new Set(pieces) };
	}
	/** The way to write a part, all of it. */
	refOf(part: string): Ref {
		return this.#byId.has(part) ? PART + part : part;
	}
	/** What a tap on a node picks: its part, as far as it's in the smallest thing around it. So the left mirror's glass is one, and the right one's another. */
	at(node: string): Found | undefined {
		const k = this.#at.get(node);
		const part = k === undefined ? undefined : this.#data.parts[this.#data.pieces[k][1]];
		if (part === undefined) return undefined;
		const [smallest] = this.#around(new Set([k!]));
		return this.find(smallest ? `${PART}${part}@${smallest.id}` : PART + part);
	}

	/** All things with all of these pieces in them, the smallest first. */
	#around(pieces: ReadonlySet<number>): Thing[] {
		return this.all
			.filter((thing) => {
				const set = this.#sets.get(thing)!;
				return set.size >= pieces.size && [...pieces].every((k) => set.has(k));
			})
			.sort((a, b) => a.pieces.length - b.pieces.length);
	}
	/** The things around it, the biggest first, each inside the one before. */
	path({ thing, pieces }: Found): Thing[] {
		const out: Thing[] = [];
		let inner = pieces;
		for (const one of this.#around(pieces)) {
			const set = this.#sets.get(one)!;
			if (one === thing || set.size === inner.size) continue;
			if (out.length && ![...inner].every((k) => set.has(k))) continue;
			out.unshift(one);
			inner = set;
		}
		return out;
	}
	/** What's right inside a thing: the biggest things, and the parts that are in none of them. */
	inside({ thing, pieces }: Found): { things: Thing[]; parts: string[] } {
		const things: Thing[] = [];
		const taken = new Set<number>();
		const smaller = this.all
			.filter((one) => one !== thing && one.pieces.length < pieces.size)
			.sort((a, b) => b.pieces.length - a.pieces.length);
		for (const one of smaller) {
			if (!one.pieces.every((k) => pieces.has(k)) || one.pieces.every((k) => taken.has(k)))
				continue;
			things.push(one);
			for (const k of one.pieces) taken.add(k);
		}
		return { things, parts: this.partsOf([...pieces].filter((k) => !taken.has(k))) };
	}
	/** Ids of the parts that these pieces are of. */
	partsOf(pieces: Iterable<number>): string[] {
		const out = new Set<string>();
		for (const k of pieces) {
			const id = this.#data.parts[this.#data.pieces[k][1]];
			if (id !== undefined) out.add(id);
		}
		return [...out];
	}
	/** The wheels that have to be on for these to show, if it matters. */
	seasonOf(pieces: ReadonlySet<number>): Season | undefined {
		for (const season of ['summer', 'winter'] as const) {
			const worn = new Set(this.#data[season]);
			if ([...pieces].every((k) => worn.has(k))) return season;
		}
		return undefined;
	}
	nodesOf(pieces: Iterable<number>): Set<string> {
		return new Set([...pieces].map((k) => this.#data.pieces[k][0]));
	}
	filesOf(pieces: Iterable<number>): Set<string> {
		return new Set([...pieces].map((k) => this.#data.files[this.#data.pieces[k][2]]));
	}
	/** All pieces of several, as one set. */
	union(refs: Iterable<Ref>): Set<number> {
		const out = new Set<number>();
		for (const ref of refs) for (const k of this.find(ref)?.pieces ?? []) out.add(k);
		return out;
	}
	/** Whether a part has a shape at all. A few are only a group of others. */
	has(part: string) {
		return this.#ofPart.has(part);
	}
	/** Those called that, the shortest name first, and those that only have other words for it. */
	search(query: string): { named: Thing[]; other: Thing[] } {
		const split = (text: string) =>
			text
				.toLowerCase()
				.split(/[^\p{L}\d]+/u)
				.filter(Boolean);
		const asked = split(query);
		if (!asked.length) return { named: [], other: [] };
		const phrase = asked.join(' ');
		/** Whether each word asked for begins one of these. */
		const all = (text: string) => {
			const words = split(text);
			return asked.every((one) => words.some((word) => word.startsWith(one)));
		};
		return {
			named: this.all.filter(({ name }) => all(name)).sort((a, b) => a.name.length - b.name.length),
			other: this.all
				.filter(({ id, name, also }) => !all(name) && all(`${name} ${id} ${also ?? ''}`))
				// The same words in the same order count more.
				.sort((a, b) => +(b.also?.includes(phrase) ?? 0) - +(a.also?.includes(phrase) ?? 0))
		};
	}
}
