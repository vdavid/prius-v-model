/**
 * How the drive feels: the numbers to turn when David says "too twitchy" or "too far away". What the real car settles is in `real.ts`.
 * Times are in seconds, lengths in meters, speeds in km/h where the name says so.
 */
export const TUNE = {
	/** 1 would be a dry summer road. Winter tires on a cold, damp one have about 0.75. */
	grip: 0.75,
	/** In the snow beside the road. */
	gripInSnow: 0.42,
	steering: {
		/** How fast a key turns the wheels, in full turns of what's useful at that speed, per second. More is twitchier. */
		speed: 2.1,
		/** How fast they come back once the key is up. */
		back: 3.4,
		/** How much of what the tires can hold a held key asks for. */
		most: 0.8,
		/** How much of each bend the wheel takes by itself: 0 is none, 1 is all of it. */
		help: 0.55
	},
	camera: {
		/** From behind: how far, how high, and what it looks at. */
		far: 6.3,
		high: 2.15,
		at: { ahead: 5, high: 0.95 },
		/** How long it takes to swing around behind the car. Less is stiffer. */
		lag: 0.22,
		view: 50,
		/** How much wider it sees at top speed. */
		wider: 12
	},
	/** Degrees at 1 g. */
	body: { lean: 6.5, dip: 3.2 },
	/** How hard the snow shakes the picture, in meters. */
	shake: 0.035,
	light: {
		/** The headlights. */
		beam: 210,
		/** What's left of the day. */
		dusk: 1
	},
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
