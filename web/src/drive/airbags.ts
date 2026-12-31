/**
 * Which airbags a hit opens, and what the page says about it. By the European owner's manual of this car, and docs/airbags.md says the rest: front
 * ones open like at 20 to 30 km/h into a wall, side ones like when a car of 1,500 kg comes from beside with that speed, into the cabin.
 */
import { T } from '../texts';
import type { Hit } from './hits';

export type Bag =
	'driver' | 'passenger' | 'knee' | 'side' | 'curtain' | 'side-right' | 'curtain-right';
const FRONT: Bag[] = ['driver', 'passenger', 'knee'];
const BESIDE: Record<'left' | 'right', Bag[]> = {
	left: ['side', 'curtain'],
	right: ['side-right', 'curtain-right']
};

/** The middle of what the manual says, in km/h. */
const NEEDS = 25;
/** How much speed the car has to lose toward its front, in m/s: into a wall, that's all it had. */
const AHEAD = NEEDS / 3.6;
/** How much it has to be pushed sideways. Both cars weigh about the same, so each gets half of the other's speed. */
const ACROSS = NEEDS / 3.6 / 2;
/** Beside the engine or behind the rear doors, sensors feel less of it. By eye. */
const FARTHER = 1.6;
/** The cabin, in meters ahead of the rear axle: from the rear wheels to the front doors' hinges. */
const CABIN = [-0.3, 2.35];

export function opens({ what, change, from, side, along }: Hit): Bag[] {
	const ahead = change * Math.cos(from);
	const out = what !== 'roll' && ahead >= AHEAD ? [...FRONT] : [];
	if (side === 'front' || side === 'rear') return out;
	const inside = along === undefined || (along > CABIN[0] && along < CABIN[1]);
	const needs = inside ? ACROSS : ACROSS * FARTHER;
	if (Math.abs(change * Math.sin(from)) >= needs) out.push(...BESIDE[side]);
	return out;
}

export interface AirbagWords {
	opened: boolean;
	text: string;
	fact: string;
}

/** The airbags of one drive. Each opens once, and a new drive has them all folded. */
export class Airbags {
	/** When each opened, in seconds of the drive: at the hit's first touch. */
	readonly open = new Map<Bag, number>();
	/** The hit that opened the first ones, or else the hardest. */
	#hit?: Hit;
	#kind?: keyof typeof T.drive.airbags.facts;

	feel(hit: Hit) {
		const fresh = opens(hit).filter((bag) => !this.open.has(bag));
		if (!this.open.size && (fresh.length || hit.change > (this.#hit?.change ?? 0))) this.#hit = hit;
		if (!fresh.length) return;
		this.#kind ??= hit.what === 'roll' ? 'roll' : fresh.includes('driver') ? 'front' : 'side';
		for (const bag of fresh) this.open.set(bag, hit.time);
	}
	/** For the end of a drive. Nothing after one that ended without a hit. */
	get words(): AirbagWords | undefined {
		const hit = this.#hit;
		if (!hit) return;
		const t = T.drive.airbags;
		const wall = Math.round(Math.abs(hit.change * Math.cos(hit.from)) * 3.6);
		const pick = (list: string[]) => list[Math.floor(hit.time * 7) % list.length];
		if (this.#kind) {
			const both = this.open.has('driver') && this.open.size > FRONT.length;
			const text = both
				? t.both
				: this.#kind === 'front'
					? t.front(wall, NEEDS)
					: this.open.has('side')
						? t.left
						: t.right;
			return { opened: true, text, fact: pick(t.facts[this.#kind]) };
		}
		const why =
			hit.side === 'rear'
				? t.behind
				: hit.what === 'roll'
					? t.rolled
					: hit.side === 'front'
						? t.light(Math.max(wall, 1), NEEDS)
						: t.beside(NEEDS);
		return { opened: false, text: t.none, fact: why };
	}
}
