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
	/** Turns of the wheels per minute at 1 km/h. */
	wheelRpm: WHEEL_RPM,

	// Guesses from here on. They were set so that steady driving takes what it takes in the brochure, about 4 to 5 l per 100 km.
	/** Air: drag times front area, in m². */
	air: 0.72,
	rolling: 0.0105,
	/** What's left of the power on its way to the wheels, and of petrol in the engine at its best. */
	gears: 0.88,
	burn: 0.37,
	/** The most push at the wheels from standing, in N. */
	launch: 4700,
	/** Lights, fans, and computers, in kW. */
	aside: 0.4,
	/** Above that speed the car runs straighter than its wheels point, in m/s. */
	understeer: 30,
	/** How hard it is to turn, in kg m²: nose up or down, around, and onto its side. Usual for a car of this weight and size. */
	turning: [2500, 2750, 620],
	/** What the front stabilizer adds between left and right, in N per m of difference. By a usual lean of 6° at 1 g. */
	stabilizer: 7000,
	/** Dampers, in N per m/s at a wheel: about 0.35 of what would stop all swinging. */
	dampers: [2200, 2300],
	/** How far a wheel goes down and up from where it rests, in m. */
	droop: 0.09,
	bump: 0.08
};
