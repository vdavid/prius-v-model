/** What a lesson is made of. How to add one: web/CLAUDE.md, "Add a lesson". */
import type { Component } from 'svelte';
import type { LayerId } from '../car/layers';
import type { Joints } from '../car/motion';
import type { At, Cut, Look } from '../lab/stage';

export type Lang = 'en' | 'hu';

/**
 * The steps in their order. A lesson may leave some out, but never the guess before the reveal. `where` shows the thing in the car, and so comes
 * before anybody asks what it's for.
 */
export const STEPS = [
	'where',
	'remember',
	'predict',
	'turn',
	'rule',
	'break',
	'check',
	'clean',
	'sure',
	'keep'
] as const;
export type StepId = (typeof STEPS)[number];

export interface Step {
	/** In a guide, any plain word, and then with a `name`. */
	id: string;
	/** Another heading than the usual one, such as “Move it” where nothing turns. */
	name?: string;
	/** Its address on the page, `#mikor`, where people link to it. Otherwise that's the id. */
	at?: string;
	blocks: Block[];
}
/** All texts may have `**bold**` and `[links](/lab/fluids)`. A space between a number and its unit never breaks. */
export type Block =
	| { text: string; quiet?: true }
	| { list: string[] }
	| { equation: string }
	/** An answer that one opens after thinking. */
	| { ask?: string; answer: string }
	| { guess: Guess }
	| { figure: Figure }
	| { model: Model }
	| { journey: Journey }
	/** One of `films.ts`, by its id. */
	| { film: string; caption?: string }
	| { cards: Card[] }
	/** A decision: if this, then that. */
	| { choices: { when: string; then: string }[] }
	/** Few columns, of which the first names the row. */
	| { rows: string[][]; head: string[] }
	/** A box for what only some need, such as where to find something in an app, with a picture of its own. */
	| { aside: Aside }
	/** A line that stands out, for what may hurt somebody. */
	| { careful: string };

/** What one has to guess before the rest of the lesson opens. One per lesson. */
export interface Guess {
	question: string;
	options: string[];
	/** Which one is true, from 0. */
	right: number;
	/** One per option, in their order. A wrong one says so, kindly, and why in one sentence. */
	replies: string[];
}
export interface Aside {
	name: string;
	list: string[];
	draw?: () => Promise<{ default: Component<{ lang: Lang }> }>;
}
/** To keep it: at most three a lesson, and only about what isn't a guess. */
export interface Card {
	ask: string;
	answer: string;
}

export interface Slider {
	id: string;
	name: string;
	min: number;
	max: number;
	step: number;
	start: number;
	unit: string;
	/** Of the thing it moves in the picture. */
	color?: string;
}
export type Values = Record<string, number>;
/** What a figure's picture gets. */
export interface Drawn {
	values: Values;
	/** Whether time runs in it. */
	run: boolean;
	/** The same as beside it in words, for who can't see the picture. */
	says: string;
	lang: Lang;
}
/** Sliders, a picture that follows them, and one number with one sentence. */
export interface Figure {
	sliders: Slider[];
	cases?: { name: string; values: Values }[];
	/** A component of the lesson's own that takes `Drawn`: SVG where that's enough. */
	draw: () => Promise<{ default: Component<Drawn> }>;
	/** Pure, so that a test can hold it against the car's own rules. */
	read: (values: Values) => { value?: number; unit?: string; says: string };
	/** The picture moves by itself, so it can be paused. */
	moves?: true;
	/** Its slider goes from one end to the other by itself, once, when one gets there. So who only scrolls sees it too. */
	shows?: true;
	note?: string;
}

/**
 * A guided way through the whole car, one stop after the other while one scrolls: outside, under the hood, and on to a single part. The picture
 * stays, and the words go by. What's in it: `journey/groups.ts`.
 */
export interface Journey {
	/** Its name there. */
	map: string;
	/** Its first stop as a picture, `public/course/<poster>.webp` and `<poster>-tall.webp`, for the seconds until it has loaded. */
	poster?: string;
	/** What one sees, for who can't. */
	label: string;
	stops: Stop[];
	streams?: Record<string, Stream>;
	dirt?: Dirt[];
	/** The names along a way, so that each stop on it can show where it is: `at` in the stop. */
	chain?: string[];
}
export interface Stop extends Scenery {
	name: string;
	/** Two or three short sentences, or more than one paragraph. */
	text: string | string[];
	tags?: Tag[];
	/** Its place in the journey's `chain`, from 0. */
	at?: number;
}
/** A name on the part itself. */
export interface Tag {
	name: string;
	/** In the car, in meters. */
	at: At;
	/** Where the name stands, seen from that place. */
	side: 'left' | 'right' | 'up' | 'down';
	/** `from` and `to` are the neighbors of `this`. `in` and `out` have the colors of air and exhaust gas. */
	kind?: 'from' | 'to' | 'this' | 'in' | 'out';
}
/** How a group shows: as it is, light gray without shine (for what's cut open or lies in the dark), see-through, barely there, or in a color that means something. */
export type Show = 'solid' | 'plain' | 'ghost' | 'faint' | 'off' | 'in' | 'out' | 'this';
/** What the picture of a stop is made of. */
export interface Scenery {
	look: Look;
	/** For an upright picture, where the other doesn't fit. */
	tall?: Look;
	show: Record<string, Show>;
	/** All groups that `show` doesn't name. Without it, they're off. */
	rest?: Show;
	/** Groups that stand elsewhere, by meters. */
	move?: Record<string, At>;
	/** Groups with a pivot, by degrees. */
	turn?: Record<string, number>;
	streams?: string[];
	/** Whether the journey's dirt shows. */
	dirt?: true;
	/** Takes away what's farther to the car's left than `at`, of these groups. */
	cut?: { at: number; of: string[] };
}
/** Lines that something runs along, from one color to another. */
export interface Stream {
	ways: At[][];
	from: string;
	to?: string;
	wide?: number;
}
/** What sticks to the walls of a way, from one share of its length to another. */
export interface Dirt {
	way: At[];
	from: number;
	to: number;
	wide: number;
	many: number;
}

/** The car's own parts in 3D, to turn, open, and cut. */
export interface Model {
	/** What one sees, for who can't. */
	label: string;
	/** Files of `assemblies/` to load, and only those: a few MB instead of the whole car. */
	files: string[];
	/** The first one shows at the start. Each other one is a button. */
	shots: Shot[];
	/** One thing to move by hand. */
	move?: { name: string; ends: [string, string]; from: number; to: number; joints: string[] };
}
export interface Shot {
	name: string;
	look: Look;
	says?: string;
	layers?: LayerId[];
	/** What's off, with all that hangs on it: nodes whose names fit. Bolts have names of their own. */
	off?: RegExp;
	/** A part that lights up, by its id in parts/. */
	mark?: string;
	cut?: Cut;
	through?: true;
	joints?: Joints;
}

export interface Lesson {
	/** One sentence: what one can do at the end. */
	goal: string;
	steps: Step[];
}
