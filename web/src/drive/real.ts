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
	/** docs/oddities.md: the engine has to turn from some 65 to 75 km/h on. This car's own number is unknown. */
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
	 * −0.34633 per mph, 0.027725 per mph²), to 3% from 50 to 100 km/h with a `rolling` of 0.0095. The rest of that is winter tires.
	 */
	air: 0.72,
	/** The same from the side: some 3.9 m² that catch the wind like a box. */
	sideAir: 3.9,
	rolling: 0.0115,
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
	/** What's left of the power on its way to the wheels. */
	gears: 0.88,
	/** Petrol for turning the engine at all, in kW, and what's left of each further kW. Together 0.38 at best, as published. */
	idle: 4,
	burn: 0.405,
	/** How much more a stone-cold engine takes. */
	colder: 0.8,
	/**
	 * The engine's coolant, in °C and kW. It keeps running until `rests`, and starts again below `runs`: Argonne's tests of a 2010 Prius at −7 °C with
	 * the heater on found that it never lets the coolant get below 53 (Kim and Rousseau, energy.gov, vss127, 2014, p. 10 and 11). `rests`,
	 * `share` (of the petrol's heat that gets into the water), `stores` (kJ per degree, with the metal around it), and `loses` (kW per degree to the
	 * air, at rest and per km/h) are rounded from a fit to winter drives of a real one. The blower starts at `blows`.
	 * The thermostat `opens` at 82, as usual for this engine family, and lets it settle at `hot`, near the 84 to 90 of Argonne's warm tests. How much the `radiator` takes is a guess.
	 */
	water: {
		rests: 57,
		runs: 53,
		hot: 86,
		share: 0.34,
		stores: 38,
		loses: [0.03, 0.00035],
		blows: [35, 65],
		opens: 82,
		radiator: 0.5
	},
	/**
	 * A short trip on a winter evening (`outing.ts`), beyond what the free drive has. `cabin`: heat from the engine's water, in kW, from the same fit as
	 * `water`. Electric cars take 2 to keep a cabin warm at that temperature. `aside`: lights and computers with the blower, the rear
	 * window, and a seat heater, in kW. `stiff`: how much harder cold winter tires roll, as rubber takes some 1% more per degree.
	 */
	winter: { cabin: 2, aside: 0.9, stiff: 1.25 },
	/** Two small kids and their seats, in kg. */
	kids: 55,
	/** It starts half warm, at some 41 °C: this car has an engine block heater. */
	starts: 0.5,
	/** Degrees outside. A winter evening. */
	outside: -3,
	/** Liters. docs/measurements/car.md */
	tank: 45,
	/** The most push at the wheels from standing, in N. */
	launch: 4700,
	/** Lights, fans, and computers, in kW. */
	aside: 0.6,
	/** What's left of electricity on its way into the battery, or out of it. */
	battery: 0.93,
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
