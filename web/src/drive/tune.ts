/**
 * How the drive feels: the numbers to turn when David says "too twitchy" or "too far away". What the real car settles is in `real.ts`.
 * Times are in seconds, lengths in meters, speeds in km/h where the name says so.
 */
export const TUNE = {
	/**
	 * How the picture shows airbags that open. For as long as that takes, in seconds of the drive, time passes only that fast: else a bag would be full
	 * from one picture to the next. Then it's back to normal within `back` real seconds. `around`: how far the view from outside goes around the car, to
	 * its front windows, in radians, and `closer` how much nearer it gets, in meters.
	 */
	airbags: { lasts: 0.075, speed: 0.07, back: 0.6, around: 2.2, closer: 2.8 },
	/**
	 * How much the tires hold, as a share of the weight on them. Less is more sliding.
	 */
	grip: {
		/** Winter tires on a cold, damp road. 1 would be a dry one in summer. */
		tarmac: 0.75,
		/** Packed snow. Measured by many at 0.3 to 0.4. */
		snow: 0.38,
		/** Measured at 0.1 to 0.2. Less than 0.15 is no fun with a keyboard. */
		ice: 0.17,
		/** The loose snow beside the road. */
		loose: 0.36
	},
	/** Where it's white. */
	road: {
		/** The share of the road that packed snow covers. */
		snowy: 0.4,
		/** The chance of a patch of ice in each 110 m, from the start to the hardest. */
		icy: [0.3, 0.6],
		/** Half a patch's length and width, in meters, smallest and biggest. */
		patch: { long: [5, 13], wide: [0.8, 1.7] },
		/** Until there, the road is bare, so that one gets to know the car. */
		bare: 260
	},
	tires: {
		/** At which angle to their way they hold most, in degrees, front and rear. A bigger one in front keeps the car calm. */
		peak: [8, 6.4],
		/** On snow and ice that angle is so many times bigger: slides come slower and are easier to catch. */
		softer: 1.6,
		/** What's left once they slide far beyond it. Less makes slides harder to catch. */
		sliding: 0.86,
		/** How much less the rear ones hold sideways than the front ones. 1 makes a car that only runs wide, and less one whose tail comes around. */
		tail: 0.87
	},
	/** A tire without air. */
	flat: {
		/** Seconds until it's all out. */
		takes: 5,
		/** What's left of its grip. */
		grip: 0.6,
		/** How much further it has to turn from its way to hold that. */
		soft: 1.8,
		/** How hard it is to roll, as a share of the weight on it. A full one has 0.0115. */
		rolling: 0.11,
		/** How far a front one turns the steering to its side, in radians per N that it's harder to roll than the other. */
		pulls: 0.00002
	},
	/** The narrow spare one: the same three. */
	spare: { grip: 0.85, soft: 1.2, rolling: 0.015 },
	/** What can puncture a tire. */
	spikes: {
		/** Meters between two hedgehogs, at least and at most. */
		hedgehogs: [420, 1100],
		/** The chance of nails or a broken plank at roadworks. */
		works: 0.35
	},
	/** Loose snow beside the road. */
	loose: {
		/** How much it holds a wheel back, as a share of the weight on it. */
		drag: 0.15,
		/** And per m/s. */
		faster: 0.004,
		/** The same for a wheel that goes sideways. */
		side: 0.35,
		/** How much more a wheel digs in where the snow rises before it. This trips the car: more tips it more often. */
		digs: 3.4
	},
	brakes: {
		/** The hardest that the pedal asks for, in g. The tires allow less on most roads, and then the ABS works. */
		most: 0.95,
		/** How much less the rear ones brake than their weight allows, so that the tail stays behind. */
		rear: 0.8,
		/** A key brakes that much at once, and the rest comes within `rises` seconds. */
		first: 0.5,
		rises: 0.7
	},
	stability: {
		/** How far the car may turn otherwise than steered before it steps in, in radians per second. Less is stricter. */
		allows: 0.09,
		/** How hard it brakes one wheel, in N per radian per second beyond that. */
		brakes: 30000,
		/** How much of the gas it takes away for each radian per second. */
		gas: 3.5,
		/** How far the tail may come around before it steps in, in degrees. */
		slip: 6
	},
	steering: {
		/** How fast a key turns the wheels, in full turns of what's useful at that speed, per second. More is twitchier. */
		speed: 2.1,
		/** How fast they come back once the key is up. */
		back: 3.4,
		/** How much of what the tires hold on tarmac a held key asks for. On snow, the same key asks for too much, and the car slides. */
		most: 0.86,
		/** How much of each bend the wheel takes by itself: 0 is none, 1 is all of it. */
		help: 0.55,
		/** How much the wheel turns into a slide by itself, as a real one does in loose hands: 0 is none, 1 is all of it. */
		catches: 0.4
	},
	camera: {
		/** From behind: how far, how high, and what it looks at. */
		far: 6.3,
		high: 2.3,
		at: { ahead: 5, high: 0.1 },
		/** How long it takes to swing around behind the car. Less is stiffer. */
		lag: 0.22,
		view: 50,
		/** How much wider it sees at top speed. */
		wider: 12,
		/** Beside a flat tire once the car stands: how far out, how high, and how far along the car. */
		visit: { out: 2.5, high: 0.75, along: 1.5 },
		/** How much it looks where the car goes in a slide, and not where its nose points. */
		slide: 0.45
	},
	/**
	 * In the driver's seat, eyes look straight ahead, whatever the steering wheel does. Of the body's lean on its springs, the head takes that share, and
	 * only within so many seconds, so that a quick turn of the wheel doesn't tilt the world. With the ground's own `slope`, all of it, and sooner.
	 */
	seat: { leans: 0.35, takes: 0.9, slope: 0.3 },
	/** How hard the snow shakes the picture, in meters. */
	shake: 0.035,
	light: {
		/** The headlights, low and high. */
		beam: 3000,
		high: 7600,
		/** What's left of the day. */
		dusk: 1
	},
	/** What flies up behind the wheels, in flakes per second and wheel at most. */
	spray: 95,
	/** Someone who comes toward high beams flashes after that many seconds. */
	dazzled: 1.1,
	/** A hit stops the car over some 1/`soft` of a second. More is harder. */
	soft: 38,
	/** After that many meters, it's as hard as it gets. */
	hardest: 9000,
	/** From the start to the hardest. */
	others: {
		/** Seconds between oncoming ones. */
		oncoming: [13, 4],
		/** Meters between things that are in the way. */
		gap: [620, 270],
		/** Tightest bends, as a radius. */
		bend: [420, 120]
	}
};
