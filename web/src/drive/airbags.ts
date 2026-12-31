/**
 * Which airbags a hit opens, and what the page says about it. By the European owner's manual of this car, and docs/airbags.md says the rest: front
 * ones open like at 20 to 30 km/h into a wall, side ones like when a car of 1,500 kg comes from beside with that speed, into the cabin.
 */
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

const FACTS = {
	front: [
		'Each was full within some 30 milliseconds. A blink takes three times as long.',
		'Vents at the back let the gas out right away. That makes it a cushion and no ball.',
		'The passenger’s seems to open for an empty seat too: the manual has a key switch for it, and no scale in the seat.',
		'The belts went first: they wind in their slack, and the airbags only help them.',
		'The knee airbag keeps the driver from sliding under the belt.'
	],
	side: [
		'From the side there’s only a hand’s width of room, so these are full in half the time.',
		'The curtain above the windows reaches past the third row, and it has no vents: it stays full for longer.',
		'The side airbag sits in the backrest, so it’s beside you wherever the seat stands. That’s why seat covers need a gap there.'
	],
	roll: [
		'This car has no sensor for rolling over, going by its manual. The ground that hit its side opened them.'
	]
};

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
	#kind?: keyof typeof FACTS;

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
		const wall = Math.round(Math.abs(hit.change * Math.cos(hit.from)) * 3.6);
		const pick = (list: string[]) => list[Math.floor(hit.time * 7) % list.length];
		if (this.#kind) {
			const both = this.open.has('driver') && this.open.size > FRONT.length;
			const text = both
				? 'Airbags opened in front and beside you.'
				: this.#kind === 'front'
					? `The front airbags opened: that was like ${wall} km/h into a wall, and they need about ${NEEDS}.`
					: `The airbags on the ${this.open.has('side') ? 'left' : 'right'} opened, in the seat and above the windows.`;
			return { opened: true, text, fact: pick(FACTS[this.#kind]) };
		}
		const why =
			hit.side === 'rear'
				? 'A hit from behind never opens them, since the seat catches you.'
				: hit.what === 'roll'
					? 'Rolling over by itself doesn’t open them in this car.'
					: hit.side === 'front'
						? `The car lost ${Math.max(wall, 1)} km/h, and they need about ${NEEDS} into a wall. Up to there, the belts do better alone.`
						: 'From the side they need as much as a car that comes with some 25 km/h.';
		return { opened: false, text: 'The airbags stayed in.', fact: why };
	}
}
