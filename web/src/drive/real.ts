/** The real car's numbers, and where they're from. What nobody publishes says so. */
import { WHEEL_RPM } from '../car/rpm';

export const REAL = {
	/** docs/measurements/car.md */
	length: 4.645,
	width: 1.775,
	wheelbase: 2.78,
	rearOverhang: 0.92,
	track: 1.54,
	/** Curb weight 1,495 to 1,565 kg, and a driver. */
	mass: 1530 + 75,
	/**
	 * docs/balance.md: how high the weight's middle is, and the share on the front wheels. With the track that's a static stability factor of
	 * 1.36, and the US authority measured 1.33 on the Prius before it: on level ground, tires would have to hold more than that to tip it.
	 */
	massHigh: 0.565,
	front: 0.6,
	/**
	 * What a wheel's spring does at the wheel, in N per m, front and rear. docs/balance.md: 17.6 to 22.7 N/mm by a lever of 1.01, and 32.1 to
	 * 38.1 by one of 1.09.
	 */
	springs: [20000, 29500],
	/** docs/measurements/car.md */
	high: 1.575,
	/** docs/measurements/chassis.md. The mean of 39.7° inside and 32.5° outside. */
	lock: (36.1 * Math.PI) / 180,
	/** Degrees of the steering wheel to each side, and per degree of the wheels. */
	steeringMost: 595.8,
	/** docs/oddities.md: together only 100 kW, or 136 hp. */
	system: 100,
	engine: 73,
	topKmh: 165,
	/** docs/oddities.md: 201.6 V × 5 Ah, and what a liter of petrol has. */
	batteryKwh: 1,
	petrolKwh: 8.9,
	/**
	 * docs/oddities.md: the engine has to turn from some 65 to 75 km/h on. This car's never stood still above 69 in over 35 minutes faster than that
	 * (measured in this car, 2027-01).
	 */
	engineTurnsKmh: 70,
	/**
	 * The narrow spare wheel that the label in this car's door names, T145/70D17: how wide it is, half as high as it is, and how much lower than
	 * the winter wheel that makes a corner, in m, all by its size code. It's good for 80 km/h at most (toyota-us-prius-v-my18 p517). Other cars
	 * of this model carry one, and this car probably has a repair kit (docs/this-car.md).
	 */
	spare: { wide: 0.145, around: 0.3174, lower: 0.0088, kmh: 80 },
	/** Turns of the wheels per minute at 1 km/h. */
	wheelRpm: WHEEL_RPM,

	// Guesses from here on. They were set so that driving takes what owners of this model log (`trip.test.ts` has the numbers).
	/**
	 * Air: drag times front area, in m². With `rolling` it's what the US authority's test car list has for the Prius v (12-ZW2H: 34.558 lbf,
	 * −0.34633 per mph, 0.027725 per mph²), to 3% from 50 to 100 km/h with 0.0095. Of that, gears and motor take some 0.003 (`dragAt` in `machines.ts`), and winter tires add 0.002.
	 */
	air: 0.72,
	/** The same from the side: some 3.9 m² that catch the wind like a box. */
	sideAir: 3.9,
	rolling: 0.0085,
	/**
	 * With no foot on the pedals the car charges its battery a little, and that holds it back by so many N at the wheels: in D, and in B, where the
	 * engine turns without fuel and takes what's more than `eased` kW. Drivers' logs of the third generation and its siblings have 10 to 21 A in D,
	 * and 30 A and 2,400 turns in B (priuschat.com, threads 128697 and 45888). In D that makes about 1 km/h per second below 40.
	 */
	eases: { D: 190, B: 690 },
	eased: 6.5,
	/** It fades out from the second to the first, in km/h, and below the third the engine rests in B, too. The first two are guesses. */
	easesFrom: [4, 14, 22],
	/** Up to that much of the pedal takes it away bit by bit, before the car gets pushed. */
	easesOff: 0.06,
	/** How hard a wheel with its tire and disc is to turn, in kg m². Usual for this size. */
	wheelTurns: 1,
	/** What's left of the power on its way to the wheels. */
	gears: 0.88,
	/** What an engine at a usual load burns, for the trip's own sums (`ledger.ts`): petrol for turning at all, in kW, and what's left of each further kW. */
	idle: 4,
	burn: 0.405,
	/**
	 * The battery, and when it drives alone. `takes` (kW at most) is a guess. `aim`, `alone`, and `lets` are fitted to four drives of this car, measured
	 * 2027-01 at 2 to 3 °C outside, so with a cold battery, and with hills unknown.
	 * - `aim`: on long warm stretches the charge stood near 0.6, and from lower it rose toward that.
	 * - `alone`: with more kW than that the engine has to help, at a low, a usual, and a full charge. Once the wheels needed 3 to 6, it ran three
	 *   times out of four, and above 6 nearly always, and the battery alone seldom gave more than 8. Argonne found 4, 8, and 11 in a 2010 Prius (energy.gov, vss127, 2014, p. 9), so in
	 *   summer this car may do more by battery, too.
	 * - `lets`: below that many kW a running engine may rest again, at the same three charges. The last one is a guess.
	 */
	battery: {
		aim: 0.58,
		within: [0.38, 0.8],
		takes: 25,
		alone: [3, 6, 10],
		lets: [1, 2, 8]
	},
	/**
	 * Turns per minute of an engine that has little to do: first (up to some 28 °C in the water), not yet warm, and warm (from some 65 to 70). Measured in this car,
	 * 2027-01, and the last two are Argonne's, too (p. 10).
	 */
	idles: { first: 1500, cold: 1300, warm: 1000 },
	/** The least seconds that it runs for, and how long it keeps turning once it isn't needed: half of the time it took longer. Measured the same way. */
	runsLeast: 3,
	waits: 2,
	/** kW that it gives at least once it helps, since less would be dear. It fits the turns and the torque of a real one in town. */
	gentle: 8,
	/** How much more a stone-cold engine takes. */
	colder: 0.8,
	/**
	 * The engine's coolant, in °C and kW. It keeps running until `rests`: this car's engine first rested at around 40 on both cold starts, as soon as it had little to
	 * do (measured 2027-01, at 2 to 3 °C outside). It starts again below `runs`, a guess: at 40 to 50 it rested without starting for the cold. Argonne's
	 * 2010 Prius at −7 °C with the heater on never let it get below 53 (Kim and Rousseau, energy.gov, vss127, 2014, p. 10 and 11).
	 * `share` (of the petrol's heat that gets into the water), `stores` (kJ per degree, with the metal around it), and `loses` (kW per degree to the
	 * air, at rest and per km/h) are rounded from a fit to winter drives of a real one. The blower starts at `blows`.
	 * The thermostat `opens` at 82, as usual for this engine family, and lets it settle at `hot`, near the 84 to 90 of Argonne's warm tests. How much the `radiator` takes is a guess.
	 */
	water: {
		rests: 40,
		runs: 36,
		hot: 86,
		share: 0.42,
		stores: 44,
		loses: [0.03, 0.00035],
		blows: [35, 65],
		opens: 82,
		radiator: 0.9
	},
	/**
	 * A short trip on a winter evening (`outing.ts`), beyond what the free drive has. `cabin`: heat from the engine's water, in kW, from the same fit as
	 * `water`. Electric cars take some 2 to keep a cabin warm at that temperature. `aside`: lights and computers with the blower, the rear
	 * window, and a seat heater, in kW. `stiff`: how much harder cold winter tires roll, as rubber takes some 1% more per degree.
	 */
	winter: { cabin: 1.6, aside: 0.9, stiff: 1.25 },
	/** Two small kids and their seats, in kg. */
	kids: 55,
	/** It starts half warm, at some 41 °C: this car has an engine block heater. So the engine may rest from the start. */
	starts: 0.5,
	/** Degrees outside. A winter evening. */
	outside: -3,
	/** Liters. docs/measurements/car.md */
	tank: 45,
	/** The most push at the wheels from standing, in N. With it, 0 to 100 km/h comes near the published 11.3 s. */
	launch: 5300,
	/** Lights, fans, and computers, in kW. */
	aside: 0.6,
	/** What's left of electricity on its way into the battery, or out of it, for the trip's own sums. */
	keeps: 0.93,
	/** Above that speed the car runs straighter than its wheels point, in m/s. */
	understeer: 30,
	/** How hard it is to turn, in kg m²: nose up or down, around, and onto its side. Usual for a car of this weight and size. */
	turning: [2500, 2750, 620],
	/** How much lower a flat tire is, in m: some 5 cm of rubber are left between rim and road, out of 12. */
	flat: 0.07,
	/** What the front stabilizer adds between left and right, in N per m of difference. By a usual lean of 6° at 1 g. */
	stabilizer: 7000,
	/** Dampers, in N per m/s at a wheel: about 0.35 of what would stop all swinging. */
	dampers: [2200, 2300],
	/** How far a wheel goes down and up from where it rests, in m. */
	droop: 0.09,
	bump: 0.08
};
