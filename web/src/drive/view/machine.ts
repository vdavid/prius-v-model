/**
 * What turns inside the car while it drives: engine, both motors, gears, half shafts, and the front brakes, by themselves, before a dark wall. All of
 * them are the car's own parts, and all angles come from the drivetrain's speeds (`power.ts`), slowed down by one factor for all of them. So every
 * ratio is the true one, and pistons, valves, chain, and planets follow by the parts list's own rules.
 */
import {
	Color,
	DirectionalLight,
	PerspectiveCamera,
	Scene,
	Vector3,
	type Object3D,
	type WebGLRenderer
} from 'three';
import { Car, parse } from '../../car/car';
import type { Motion } from '../../car/motion';
import { loadPack } from '../../car/pack';
import { SLOWER } from '../../car/rpm';
import { studio } from '../../car/studio';
import type { Manifest, PartFacts } from '../../facts';
import type { Driving } from '../driving';
import { REDUCTION, RPM, TIRE } from '../machines';
import { clamp, smooth } from '../random';

/** Orange burns petrol, blue pushes with electricity, and green makes some. The page's own three, for light on metal. */
const COLORS = {
	burns: new Color(1.7, 1.3, 0.42),
	pushes: new Color(0.5, 1.15, 2.1),
	makes: new Color(0.42, 1.55, 1.05)
};
const PLAIN = new Color(1, 1, 1);
const RESTS = new Color(0.8, 0.83, 0.88);
const FILES = ['engine-core', 'transaxle', 'steering-and-suspension', 'brakes-and-wheels'];
type Who = 'engine' | 'generator' | 'motor' | 'wheels' | 'brakes';
const WHO: [Who, RegExp][] = [
	['generator', /^(power-split-sun|generator-rotor|generator-shaft-ring|sun-thrust-race)$/],
	['motor', /^(motor-sun|motor-rotor|motor-shaft-ring|motor-planet-\d)$/],
	[
		'engine',
		/^(crankshaft|crank-(pulley|sprocket|sensor-plate|keys)|flywheel|piston(-pin|-rings)?-\d|connecting-rod-\d|camshaft-(intake|exhaust|exhaust-sprocket|timing-gear)|valve-(intake|exhaust)-\d[ab]|valve-spring-(intake|exhaust)-\d[ab]|rocker-(intake|exhaust)-\d[ab]|timing-chain-link-\d+|input-damper|power-split-(carrier|planet-\d))$/
	],
	[
		'wheels',
		/^(ring-gear|counter-gear|differential(-pinion-(upper|lower))?|side-gear-(left|right)|drive-shaft-(left|right)(-inner|-outer|-inner-boot|-outer-boot|-damper)?)(@right)?$/
	],
	['brakes', /^front-(brake-disc|brake-pad-(inner|outer)(-lining)?)(@right)?$/]
];
const box = new Vector3();
const mixed = new Color();

/** What each of them does right now: turns per minute, and kW, where positive pushes the car or the others. */
export interface Machinery {
	engine: { rpm: number; kw: number; burns: boolean };
	generator: { rpm: number; kw: number };
	motor: { rpm: number; kw: number };
	/** How much slower than real the picture is. */
	slower: number;
}
export function machineryOf({ hybrid }: Driving): Machinery {
	const { speeds, torques, lit } = hybrid;
	const kw = (torque: number, speed: number) => (torque * speed) / 1000;
	const motor = REDUCTION * speeds.ring;
	return {
		engine: {
			rpm: speeds.engine * RPM,
			kw: kw(torques.engine, speeds.engine),
			burns: lit
		},
		generator: { rpm: speeds.generator * RPM, kw: kw(torques.generator, speeds.generator) },
		motor: { rpm: motor * RPM, kw: kw(torques.motor, motor) },
		slower: SLOWER
	};
}

export class Machine {
	readonly #scene = new Scene();
	readonly #camera = new PerspectiveCamera(17, 2, 0.1, 20);
	readonly #car: Car;
	readonly #names: Record<Who, string[]>;
	/** Degrees that the picture is at. */
	readonly #at = { engine: 0, ring: 0, left: 0, right: 0 };
	readonly #last: { engine: number; ring: number; left: number; right: number };
	readonly #middle = new Vector3();
	readonly #size = new Vector3();
	#painted = '';

	private constructor(car: Car, renderer: WebGLRenderer, from: Driving) {
		this.#car = car;
		this.#last = anglesOf(from);
		const names = car.names();
		this.#names = Object.fromEntries(
			WHO.map(([who, which]) => [who, names.filter((name) => which.test(name))])
		) as Record<Who, string[]>;
		const all = new Set(
			Object.values(this.#names)
				.flat()
				.flatMap((name) => [name, `look-${name}`])
		);
		car.setOnly(all);
		const reach = car.boxOf(all)!;
		reach.getCenter(this.#middle);
		reach.getSize(this.#size);
		this.#scene.background = new Color('#0d1013');
		this.#scene.environment = studio(renderer).texture;
		this.#scene.environmentIntensity = 0.55;
		const key = new DirectionalLight('#ffffff', 2.4);
		key.position.set(1.5, 3, 4);
		this.#scene.add(key, car.group);
	}
	/** Loads the inside, which the drive itself never needs. */
	static async load(
		manifest: Manifest,
		parts: PartFacts[],
		motion: Motion,
		library: Object3D,
		renderer: WebGLRenderer,
		from: Driving,
		signal: AbortSignal
	) {
		const car = new Car(manifest, parts, motion, 'winter');
		car.setLibrary(library);
		const hold = () => new Promise<void>((go) => setTimeout(go));
		const ready = [];
		for (const name of FILES) {
			const { url } = manifest.files.find((one) => one.name === name)!;
			const response = await loadPack(url, undefined, signal);
			ready.push({ name, scene: await parse(await response.arrayBuffer()) });
			signal.throwIfAborted();
			await hold();
		}
		await car.add(ready, hold);
		await car.release(hold);
		signal.throwIfAborted();
		const made = new Machine(car, renderer, from);
		made.#look(2);
		await renderer.compileAsync(made.#scene, made.#camera);
		return made;
	}

	/** Turns everything on by what it turned in the drive since the last picture. */
	step(car: Driving) {
		const now = anglesOf(car);
		const deg = 180 / Math.PI / SLOWER;
		for (const one of ['engine', 'ring', 'left', 'right'] as const) {
			const turned = now[one] - this.#last[one];
			// A new drive begins at 0 again.
			if (Math.abs(turned) < 400) this.#at[one] += turned * deg;
			this.#last[one] = now[one];
		}
		const [left, right] = car.discs.map(({ closed }) => 0.4 * closed);
		this.#car.setJoints({
			'crankshaft-turn': this.#at.engine,
			'ring-gear-turn': this.#at.ring,
			'front-hub-turn': this.#at.left,
			'front-hub-turn@right': this.#at.right,
			'front-piston-press-slide': left,
			'front-piston-press-slide@right': right
		});
		this.#paint(car);
	}
	#paint(car: Driving) {
		const { engine, generator, motor } = machineryOf(car);
		const shade = (kw: number, most: number) =>
			Math.round(5 * clamp(Math.abs(kw) / most, 0, 1) ** 0.6);
		const mean = (kw: number, most: number) =>
			Math.abs(kw) < 0.25
				? 'rests'
				: `${kw > 0 ? 'pushes' : 'makes'} ${Math.max(shade(kw, most), 1)}`;
		const burns = engine.burns ? `burns ${Math.max(shade(engine.kw, 40), 1)}` : 'rests';
		const { disc, pressure } = car.discs[0];
		const hot = Math.round(8 * smooth(40, 500, disc) + 4 * clamp(pressure / 4, 0, 1));
		const looks = [burns, mean(generator.kw, 20), mean(motor.kw, 30), String(hot)];
		const now = looks.join();
		if (now === this.#painted) return;
		this.#painted = now;
		const { engine: a, generator: b, motor: c, wheels, brakes } = this.#names;
		[a, b, c].forEach((names, k) => {
			const [what, much] = looks[k].split(' ');
			const color =
				what === 'rests'
					? RESTS
					: mixed.copy(PLAIN).lerp(COLORS[what as keyof typeof COLORS], 0.35 + (0.65 * +much) / 5);
			this.#car.shine(names, color.clone());
		});
		this.#car.shine(wheels, PLAIN);
		this.#car.shine(brakes, new Color(1 + hot * 0.45, 1 + hot * 0.06, 1));
	}
	/** From in front, a little from above and from the car's left. All of it fits, whatever the picture's shape. */
	#look(aspect: number) {
		const camera = this.#camera;
		camera.aspect = aspect;
		const tall = Math.tan((camera.fov * Math.PI) / 360);
		const { x: wide, y: high, z: deep } = this.#size;
		const far = Math.max((wide * 0.5) / (tall * aspect), (high * 0.5 + deep * 0.16) / tall) * 1.02;
		camera.position.copy(this.#middle).add(
			box
				.set(0.22, 0.3, 1)
				.normalize()
				.multiplyScalar(far + deep / 2)
		);
		camera.lookAt(this.#middle);
		camera.updateProjectionMatrix();
		camera.updateMatrixWorld();
	}
	/** Draws into what the renderer is set to: `wide` × `high` in the page's pixels. */
	draw(renderer: WebGLRenderer, wide: number, high: number) {
		this.#look(wide / high);
		this.#car.choose(this.#camera, high * renderer.getPixelRatio());
		renderer.render(this.#scene, this.#camera);
	}
	dispose() {
		this.#scene.environment?.dispose();
		this.#car.dispose();
	}
}
/** Radians since the drive began. */
const anglesOf = ({ hybrid, corners }: Driving) => ({
	engine: hybrid.angles.engine,
	ring: hybrid.angles.ring,
	left: corners[0].rolled / TIRE,
	right: corners[1].rolled / TIRE
});
