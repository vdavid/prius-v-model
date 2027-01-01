/**
 * What the engine, both motors, their inverter, the battery, and the gears can do, and what each loses. Numbers and formulas only: `power.ts` puts
 * them together. **Published** ones have their source, **fitted** ones say to what, and **guessed** ones say so.
 *
 * Units: Nm, kW, rad/s, and turns per minute where the name says so.
 */
import { clamp, mix } from './random';

export const RPM = 60 / (2 * Math.PI);

/** Published teeth (ORNL/TM-2010/253, and Toyota's 3.703 for this car): docs/measurements/transaxle.md. */
export const SUN = 30 / 108;
export const RING = 78 / 108;
/** The generator's turns per turn of the engine and of the ring gear: `sun = 3.6 engine − 2.6 ring`. */
export const [BY_ENGINE, BY_RING] = [1 / SUN, RING / SUN];
/** The drive motor's turns per turn of the ring gear, and the ring gear's per turn of the wheels. */
export const REDUCTION = 58 / 22;
export const FINAL = (55 / 54) * (80 / 22);
/** By `WHEEL_RPM`: 420 turns a minute at 50 km/h. */
export const TIRE = 50 / 3.6 / (420 / RPM);

/**
 * What it takes to turn them faster, in kg m². Rotors: from their weights and sizes, as rings (ORNL/TM-2010/253, p. 54 to 57: 6.7 kg, 51 to 160 mm,
 * and 3.9 kg, 90 to 151 mm). `gears` are ring, counter gears, and differential at the ring gear, by size. `engine`: usual for 1.8 l with a flywheel.
 * The planets' own is left out: less than 1% of the rest.
 */
export const INERTIA = { engine: 0.16, generator: 0.0151, motor: 0.0237, gears: 0.025 };
/** Both half shafts at the wheels: Nm per radian by their length and thickness, and how fast a swing dies down. The second is a guess. */
export const SHAFTS = { stiff: 12000, damps: 90 };

const along = (table: readonly (readonly [number, number])[], x: number) => {
	let k = 1;
	while (k < table.length - 1 && table[k][0] < x) k++;
	const [[a, u], [b, v]] = [table[k - 1], table[k]];
	return mix(u, v, clamp((x - a) / (b - a), 0, 1));
};

// ---- The engine: 2ZR-FXE

/** bar per Nm of a 1.798 l engine. */
const BAR = (4 * Math.PI) / 1.798 / 100;
/** Most torque by turns. Published: 142 Nm at 4,000 and 73 kW at 5,200. The rest has the shape of Toyota's own chart (SAE 2009-01-1061, fig. 3). */
const MOST: [number, number][] = [
	[0, 80],
	[1000, 105],
	[2000, 124],
	[3000, 135],
	[3600, 140],
	[4000, 142],
	[4500, 141],
	[5200, 134.1],
	[5600, 110]
];
export const engineMost = (rpm: number) => along(MOST, rpm);
/**
 * Turns by power, along the line that the car keeps to. Up to 28 kW as measured in this car, 2027-01: turns against the air that the engine took in,
 * warm, on 34 km of motorway and back. That's 100 to 200 turns more from 10 to 24 kW than the same chart has, and the power comes from the air by
 * `petrolFor`, so it's some 10% unsure. Above, it's read off the chart: 3,650 turns at 43 kW, and then more torque.
 */
const LINE: [number, number][] = [
	[0, 1000],
	[7, 1040],
	[9.5, 1160],
	[11, 1330],
	[13, 1430],
	[15, 1600],
	[17, 1770],
	[20, 2030],
	[22, 2150],
	[24, 2270],
	[28, 2500],
	[32, 2850],
	[43, 3650],
	[58, 4000],
	[73, 5200]
];
export const turnsFor = (kw: number) => along(LINE, kw);
/** What rubbing and pumping take, in bar on the pistons. With `BEST`, the chart's 220 to 230 g/kWh come out where it has them. */
const rubs = (rpm: number) => 0.85 + 0.25 * Math.max(rpm / 1000 - 1, 0);
/** The share of the petrol's heat that pushes the pistons. */
const BEST = 0.4287;
/** kW of petrol for that torque at that speed, once it's warm. High up it gets richer, and its spark later. */
export function petrolFor(torque: number, speed: number) {
	const rich = 1 + 0.004 * Math.max(torque - 120, 0);
	const pushes = Math.max(torque * BAR + rubs(speed * RPM), 0) / BAR;
	return (pushes * speed * rich) / BEST / 1000;
}
/**
 * Nm that it takes to turn the engine without fuel. The extra for a nearly shut throttle is a guess that fits what drivers' logs show the battery
 * gets: little at 1,000 turns, and some 6 kW in B at 2,400.
 */
export const dragOf = (rpm: number) =>
	(rubs(rpm) + 0.15 + 0.45 * clamp((rpm - 1000) / 1400, 0, 1.5)) / BAR;

// ---- Both motors, each with its inverter

export interface Motor {
	/** Nm, kW, and turns per minute at most. */
	torque: number;
	power: number;
	rpm: number;
	/** W by turns, by their square, by torque squared, and by both. */
	losses: readonly [number, number, number, number, number];
}
/**
 * The drive motor. Limits are published (Toyota, EVS24). Losses are fitted to ORNL's measured map of motor and inverter together (TM-2010/253, fig. 3.15
 * and 3.17), with the lower voltage at low speeds, as the car itself has it: within some 2 points from 1,000 to 10,000 turns.
 */
export const MOTOR: Motor = {
	torque: 207,
	power: 60,
	rpm: 13900,
	losses: [60, 0.1, 1e-5, 0.175, 2.85e-5]
};
/** The generator. 42 kW is published (ORNL). Nobody published its losses or its torque: guessed from the motor's, by size and by what the engine needs. */
export const GENERATOR: Motor = {
	torque: 55,
	power: 42,
	rpm: 13500,
	losses: [40, 0.07, 0.7e-5, 0.45, 4e-5]
};
/** kW lost. One that neither pushes nor is asked to still drags a bit. */
export function lostIn({ losses: [a, b, c, d, e] }: Motor, torque: number, speed: number) {
	const rpm = Math.abs(speed) * RPM;
	return (
		(a * Math.min(rpm / 300, 1) + (b + c * rpm) * rpm + (d + e * rpm) * torque * torque) / 1000
	);
}
export const mostOf = ({ torque, power }: Motor, speed: number) =>
	Math.min(torque, (power * 1000) / Math.max(Math.abs(speed), 1));

// ---- Battery and converter

/**
 * 56 lithium cells, 201.6 V × 5 Ah. `volts` at rest and `ohms` are rounded from a fit to a real one's winter drives. `boost`: what the converter
 * between battery and motors loses, a usual value.
 */
export const BATTERY = { volts: 207, ohms: 0.14, boost: 0.02 };

// ---- Gears

/** Nm at the ring gear: by what goes through them, at any speed, and per rad/s. Guesses, for 97 to 98% at a usual load. */
export const MESH = { share: 0.018, rubs: 0.6, churns: 0.005 };
/**
 * N at the road that gears and motor hold the car back with even in N, going forward. The US authority's coasting numbers have it in them, so
 * `REAL.rolling` is without. That 0.6 of the motor's losses are its iron's, and the rest its inverter's, is a guess.
 */
export function dragAt(speed: number) {
	const ring = (speed / TIRE) * FINAL;
	const gears = ((MESH.rubs * clamp(ring / 5, 0, 1) + MESH.churns * ring) * FINAL) / TIRE;
	return gears + (600 * lostIn(MOTOR, 0, ring * REDUCTION)) / Math.max(speed, 1);
}
