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
	/** docs/balance.md: how high the weight's middle is, and the share on the front wheels. */
	massHigh: 0.581,
	front: 0.6,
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
	understeer: 30
};
