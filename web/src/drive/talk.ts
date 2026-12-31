/**
 * What the two in the second row say on the way home: seldom, never needed for driving, and always in a good mood. The
 * words are in src/texts/.
 */
import { T } from '../texts';
import type { Game } from './game';

/** 0 is the bigger one, on the right, and 1 the smaller one behind the driver. */
export interface Line {
	who: 0 | 1;
	text: string;
}
type When = keyof typeof T.drive.kids;
/** How long one stays, at least that long between two, and how much longer before a word about nothing, in seconds. So what they see comes first. */
const [STAYS, RESTS, MUSES] = [5.5, 49, 16];

/** A word that was said already may come again on the next trip, but not on this one. */
export class Talk {
	line?: Line;
	on = true;
	#since = 0;
	#next = 9;
	#home = false;
	readonly #said = new Set<string>();
	/** `pick` is 0 to 1. */
	constructor(private readonly pick: () => number = Math.random) {}

	/** Says something for that, if there's something left to say. */
	say(when: When) {
		if (!this.on) return;
		const left = T.drive.kids[when].filter(([, text]) => !this.#said.has(text));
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
		if (game.outing?.stage === 'home' && !this.#home) {
			this.#home = true;
			return this.say('home');
		}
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
