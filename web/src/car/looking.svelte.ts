/** What's picked, what shows alone, and what's taken off: the state behind the car's page, without the picture or the page. */
import type { Found, Ref, Thing, Things } from './things';

export class Looking {
	things = $state.raw<Things>();
	picked = $state.raw<Found>();
	/** Nothing else shows. */
	only = $state.raw<Found>();
	/** Taken off, one after the other. */
	gone = $state.raw<readonly Ref[]>([]);
	/** What `gone` was, for undo. */
	#before: (readonly Ref[])[] = [];

	readonly path: Thing[] = $derived(
		this.picked && this.things ? this.things.path(this.picked) : []
	);
	readonly #gonePieces = $derived(this.things?.union(this.gone) ?? new Set<number>());
	readonly goneNodes: ReadonlySet<string> = $derived(
		this.things?.nodesOf(this.#gonePieces) ?? new Set<string>()
	);
	/** How many parts are off. */
	readonly count = $derived(this.things?.partsOf(this.#gonePieces).length ?? 0);

	/** A tap in the car. On what's picked already, it goes on to the next bigger thing, and at last back to the part. */
	tap(node: string | undefined) {
		const part = node === undefined ? undefined : this.things?.at(node);
		if (!part || !this.picked) return (this.picked = part);
		const steps = this.steps(part);
		const at = steps.findIndex(({ ref }) => ref === this.picked!.ref);
		return (this.picked = steps[(at + 1) % steps.length]);
	}
	/** A part and the things around it, the smallest first. What shows alone is the biggest. */
	steps(part: Found): Found[] {
		const around = this.things!.path(part).reverse();
		const end = around.findIndex(({ id }) => id === this.only?.ref);
		return [
			part,
			...(end < 0 ? around : around.slice(0, end + 1)).map(({ id }) => this.things!.find(id)!)
		];
	}
	bigger() {
		const up = this.path.at(-1);
		if (up) this.picked = this.things!.find(up.id);
	}

	hide({ ref, pieces }: Found) {
		if (this.gone.includes(ref)) return;
		this.#set([...this.gone, ref]);
		if (this.picked && [...this.picked.pieces].every((k) => pieces.has(k))) this.picked = undefined;
		if (this.only && [...this.only.pieces].every((k) => this.#gonePieces.has(k)))
			this.only = undefined;
	}
	/** Puts back whatever these are in. */
	unhide({ pieces }: Found) {
		const left = this.gone.filter((ref) =>
			[...(this.things!.find(ref)?.pieces ?? [])].every((k) => !pieces.has(k))
		);
		if (left.length < this.gone.length) this.#set(left);
	}
	showAll() {
		if (this.gone.length) this.#set([]);
	}
	undo() {
		const before = this.#before.pop();
		if (before) this.gone = before;
	}
	#set(gone: Ref[]) {
		this.#before = [...this.#before.slice(-99), this.gone];
		this.gone = gone;
	}
	reset() {
		this.picked = this.only = undefined;
		this.showAll();
	}
}
