/**
 * What turns in the detailed car: engine, both motors, gears, and half shafts. They're the car's own parts, and all of them are slowed down by the
 * same factor, so every ratio is the true one. Pistons, valves, and planets follow by the parts list's rules.
 */
import { Color, Vector3, type PerspectiveCamera } from 'three';
import { slower } from '../../src/logic/machinery';
import type { Drivetrain, Machine } from '../../src/logic/drivetrain';
import type { Anchor } from '../../src/car/labels';
import type { Body } from './body';

/** Orange burns petrol, blue pushes with electricity, and green makes some: the page's own three, as light on metal. */
const colors = {
	fuel: new Color(1.7, 1.3, 0.42),
	out: new Color(0.5, 1.15, 2.1),
	in: new Color(0.42, 1.55, 1.05)
};
const plain = new Color(1, 1, 1);
const rests = new Color(0.8, 0.83, 0.88);

const parts: Record<Machine | 'wheels', RegExp> = {
	generator: /^(power-split-sun|generator-rotor|generator-shaft-ring|sun-thrust-race)$/,
	motor: /^(motor-sun|motor-rotor|motor-shaft-ring|motor-planet-\d)$/,
	engine:
		/^(crankshaft|crank-(pulley|sprocket|sensor-plate|keys)|flywheel|piston(-pin|-rings)?-\d|connecting-rod-\d|camshaft-(intake|exhaust|exhaust-sprocket|timing-gear)|valve-(intake|exhaust)-\d[ab]|valve-spring-(intake|exhaust)-\d[ab]|rocker-(intake|exhaust)-\d[ab]|timing-chain-link-\d+|input-damper|power-split-(carrier|planet-\d))$/,
	wheels:
		/^(ring-gear|counter-gear|differential(-pinion-(upper|lower))?|side-gear-(left|right)|drive-shaft-(left|right)(-inner|-outer|-inner-boot|-outer-boot|-damper)?|front-brake-disc)(@right)?$/
};
/** At this many kW, its color is at its strongest. */
const strongest: Record<Machine, number> = { engine: 40, generator: 20, motor: 30 };
/** Below this, it neither pushes nor makes any. */
export const idleKw = 0.25;

/** The speeds in the picture follow the car's own over about this many ms, as the real ones would. */
const followMs = 350;

export function createShafts(body: Body) {
	const names = body.car.names();
	const found = Object.fromEntries(
		Object.entries(parts).map(([who, which]) => [who, names.filter((name) => which.test(name))])
	) as Record<Machine | 'wheels', string[]>;
	const all = new Set(
		Object.values(found)
			.flat()
			.flatMap((name) => [name, `look-${name}`])
	);

	const spot = new Vector3();
	const named = [
		{ text: 'Engine', of: ['camshaft-timing-gear', 'camshaft-exhaust'] },
		{ text: 'Generator', of: ['generator-rotor'] },
		{ text: 'Motor', of: ['motor-rotor'] }
	].map(({ text, of }) => {
		const box = body.car.boxOf(new Set(of.flatMap((name) => [name, `look-${name}`])));
		const at = box?.getCenter(new Vector3()) ?? new Vector3();
		return { text, at: box ? at.setY(box.max.y - 0.01) : at };
	});

	let now: Drivetrain | undefined;
	/** In turns a minute, as they're drawn. */
	const shown = { engine: 0, ring: 0 };
	/** Degrees, slowed down. */
	const at = { engine: 0, ring: 0 };
	let painted = '';

	/** Too old or contradicting readings leave it standing: nobody knows how it turns. */
	const goal = () =>
		now?.state === 'live' ? { engine: now.engine!.rpm, ring: now.ring! } : { engine: 0, ring: 0 };

	return {
		/** All that turns, by the names of its pieces. */
		all,
		set(next: Drivetrain | undefined) {
			now = next;
		},
		/** Whether anything turns, or is on its way to. */
		turning() {
			const { engine, ring } = goal();
			return [engine, ring, shown.engine, shown.ring].some((rpm) => Math.abs(rpm) > 1);
		},
		/** One frame further. `still`: it stands, and only its colors change. */
		step(ms: number, still: boolean) {
			const { engine, ring } = goal();
			const near = 1 - Math.exp(-ms / followMs);
			const follow = (from: number, to: number) =>
				Math.abs(to - from) < 1 ? to : from + (to - from) * near;
			shown.engine = follow(shown.engine, engine);
			shown.ring = follow(shown.ring, ring);
			if (still) return;
			const degrees = (6 * ms) / 1000 / slower;
			// The chain goes around once in many turns, so this stays small enough for exact numbers.
			at.engine = (at.engine + shown.engine * degrees) % 3.6e6;
			at.ring = (at.ring + shown.ring * degrees) % 3.6e6;
		},
		/** Where the three machines are, for their names. */
		anchors(camera: PerspectiveCamera, width: number, height: number): Anchor[] {
			return named.map(({ text, at }) => {
				spot.copy(at).project(camera);
				return {
					text,
					lit: true,
					side: spot.x < 0 ? -1 : 1,
					x: ((spot.x + 1) / 2) * width,
					y: ((1 - spot.y) / 2) * height
				};
			});
		},
		joints: () => ({ 'crankshaft-turn': at.engine, 'ring-gear-turn': at.ring }),
		/** Who gives and who takes. `plainly`: no colors, for the painted car. */
		paint(plainly = false) {
			const live = now?.state === 'live' && !plainly;
			const look = (who: Machine) => {
				const kw = now?.kw[who];
				if (!live || kw === undefined || Math.abs(kw) < idleKw) return 'rests';
				const tone = who !== 'engine' ? (kw > 0 ? 'out' : 'in') : now?.burns ? 'fuel' : undefined;
				if (!tone) return 'rests';
				const much = Math.round(5 * Math.min(1, Math.abs(kw) / strongest[who]) ** 0.6);
				return `${tone} ${Math.max(1, much)}`;
			};
			const machines = ['engine', 'generator', 'motor'] as const;
			const looks = plainly ? [] : machines.map(look);
			const key = looks.join() || 'plain';
			if (key === painted) return;
			painted = key;
			machines.forEach((who, k) => {
				const [tone, much] = (looks[k] ?? '').split(' ');
				const color = colors[tone as keyof typeof colors];
				const mixed = color
					? plain.clone().lerp(color, 0.35 + (0.65 * Number(much)) / 5)
					: plainly
						? plain
						: rests;
				body.car.shine(found[who], mixed);
			});
		}
	};
}
export type Shafts = ReturnType<typeof createShafts>;
