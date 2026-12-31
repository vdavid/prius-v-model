/** What the two in the second row say on the way home: seldom, never needed for driving, and always in a good mood. */
import type { Game } from './game';

/** 0 is the bigger one, on the right, and 1 the smaller one behind the driver. */
export interface Line {
	who: 0 | 1;
	text: string;
}
type When =
	| 'in'
	| 'any'
	| 'bridge'
	| 'motorway'
	| 'elk'
	| 'police'
	| 'hedgehog'
	| 'brakes'
	| 'slow'
	| 'crash'
	| 'last'
	| 'home';
const [BIG, SMALL] = [0, 1] as const;
const LINES: Record<When, [who: 0 | 1, text: string][]> = {
	in: [
		[BIG, 'You took ages. I made you a drawing. It’s a potato.'],
		[SMALL, 'I have a stone in my pocket. It’s asleep.'],
		[BIG, 'We had soup. It was brown, but it was fine.']
	],
	any: [
		[SMALL, 'Are we there?'],
		[BIG, 'Do trees get bored?'],
		[SMALL, 'My mitten ran away.'],
		[BIG, 'When I’m big, I’ll drive, and you can sit here.'],
		[SMALL, 'I’m not tired. My eyes are only resting.'],
		[BIG, 'Is the car electric now? Now? And now?'],
		[SMALL, 'I can see the moon. It’s following us.'],
		[BIG, 'I know a song. It has forty verses.']
	],
	bridge: [
		[BIG, 'Do fish know that we’re up here?'],
		[SMALL, 'Hello, water!']
	],
	motorway: [
		[SMALL, 'That truck is very big. I’ll have that one.'],
		[BIG, 'Everybody’s in a hurry. Are they late for soup?']
	],
	elk: [
		[SMALL, 'Big cow!'],
		[BIG, 'That elk looked at me. We’re friends now.']
	],
	police: [[SMALL, 'Blue! Blue! Blue!']],
	hedgehog: [
		[BIG, 'You should say sorry to it.'],
		[SMALL, 'It’s only cross. I’m also cross sometimes.']
	],
	brakes: [
		[SMALL, 'Whee! Again!'],
		[BIG, 'My raisins flew away.']
	],
	slow: [[BIG, 'A snail waved at us.']],
	crash: [
		[SMALL, 'Bump! Do it again!'],
		[BIG, 'We’re fine. My stone woke up, though.']
	],
	last: [
		[BIG, 'I can see our house! No, that’s a barn.'],
		[SMALL, 'I’ll run in first. I’ve already started.']
	],
	home: [
		[SMALL, 'Can we do it again tomorrow?'],
		[BIG, 'That was good driving. You may have half of my raisin.']
	]
};
/** How long one stays, at least that long between two, and how much longer before a word about nothing, in seconds. So what they see comes first. */
const [STAYS, RESTS, MUSES] = [5.5, 49, 16];

/** A word that was said already may come again on the next trip, but not on this one. */
export class Talk {
	line?: Line;
	on = true;
	#since = 0;
	#next = 9;
	readonly #said = new Set<string>();
	/** `pick` is 0 to 1. */
	constructor(private readonly pick: () => number = Math.random) {}

	/** Says something for that, if there's something left to say. */
	say(when: When) {
		if (!this.on) return;
		const left = LINES[when].filter(([, text]) => !this.#said.has(text));
		if (!left.length) return;
		const [who, text] = left[Math.floor(this.pick() * left.length)];
		this.#said.add(text);
		this.line = { who, text };
		this.#since = 0;
		this.#next = RESTS + 14 * this.pick();
	}
	step(dt: number, game: Game) {
		this.#since += dt;
		if (this.#since > STAYS || !this.on) this.line = undefined;
		this.#next -= dt;
		if (this.#next > 0 || game.phase !== 'driving' || !game.route) return;
		const when = this.#sees(game);
		if (when) this.say(when);
	}
	/** What's worth a word right now. */
	#sees({ things, car, s, punctures, route, patrol, outing }: Game): When | undefined {
		const { kind, from } = route!.section(s);
		if (punctures.offended) return 'hedgehog';
		if (things.some((one) => one.kind === 'elk' && Math.abs(one.s - s) < 30)) return 'elk';
		if (patrol.word) return 'police';
		if (car.push < -4.5) return 'brakes';
		if (outing?.pushed) return 'slow';
		if (kind === 'bridge') return 'bridge';
		if (kind === 'motorway' && s > from + 250) return 'motorway';
		if (route!.goal.s - s < 500) return 'last';
		// Nothing to see for a while: a word of their own.
		return this.#next < -MUSES ? 'any' : undefined;
	}
}
