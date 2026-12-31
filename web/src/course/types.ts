/** What a lesson is made of. How to add one: web/CLAUDE.md, "Add a lesson". */
import type { Component } from 'svelte';
import type { LayerId } from '../car/layers';
import type { Joints } from '../car/motion';
import type { Cut, Look } from '../lab/stage';

export type Lang = 'en' | 'hu';

/** The steps in their order. A lesson may leave some out, but never the guess before the reveal. */
export const STEPS = [
	'remember',
	'predict',
	'turn',
	'rule',
	'break',
	'check',
	'sure',
	'keep'
] as const;
export type StepId = (typeof STEPS)[number];

export interface Step {
	id: StepId;
	/** Another heading than the usual one, such as “Move it” where nothing turns. */
	name?: string;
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
	/** One of `films.ts`, by its id. */
	| { film: string; caption?: string }
	| { cards: Card[] };

/** What one has to guess before the rest of the lesson opens. One per lesson. */
export interface Guess {
	question: string;
	options: string[];
	/** Which one is true, from 0. The reply never says it before one has seen it. */
	right: number;
	replies: { right: string; wrong: string };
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
	note?: string;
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
