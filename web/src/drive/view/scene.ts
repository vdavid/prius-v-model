/**
 * The drive's picture: the real car on its road at dusk. It runs the game, moves the car's joints by the repo's rules, and tells the page what to
 * show. What's inside: `world.ts` (road and land), `things.ts` (others and signs), `sky.ts`, `controls.ts`, and `sound.ts`.
 */
import {
	Color,
	DirectionalLight,
	FogExp2,
	Group,
	HemisphereLight,
	Matrix4,
	NeutralToneMapping,
	PerspectiveCamera,
	Scene,
	SpotLight,
	Vector3,
	WebGLRenderer,
	type Sprite
} from 'three';
import { Car, parse } from '../../car/car';
import { Motion, type Joint } from '../../car/motion';
import { loadJson, loadPack } from '../../car/pack';
import type { Manifest, PartFacts } from '../../facts';
import { Game, type End, type Phase } from '../game';
import { height } from '../land';
import type { Word } from '../patrol';
import { Pilot } from '../pilot';
import type { Mode } from '../power';
import { clamp, mix } from '../random';
import { REAL } from '../real';
import { TUNE } from '../tune';
import { Controls, type Press } from './controls';
import { picture } from './shapes';
import { HAZE, Sky, Snowfall } from './sky';
import { Sound } from './sound';
import { SpeedScreen } from './speed';
import { forget, glow, pool, shade, Things } from './things';
import { Forest } from './trees';
import { World } from './world';

/** What one sees of the car from outside, and from its driver's seat. Those in one entry only work together. */
export const FILES = [
	['body', 'glass'],
	['steering-and-suspension', 'brakes-and-wheels'],
	['lamps', 'outside-fittings', 'license-plates'],
	['doors', 'tailgate', 'rear-wiper'],
	['body-shell', 'dashboard', 'steering-wheel', 'front-seats', 'cabin-trim']
];
type Glow = 'stop' | 'tail' | 'left' | 'right' | 'back';
export interface State {
	phase: Phase;
	kmh: number;
	backward: boolean;
	mode: Mode;
	/** kW. Out of the battery is positive. */
	engine: number;
	battery: number;
	charge: number;
	/** Meters. */
	distance: number;
	uses?: number;
	end?: End;
	signal: 'left' | 'right' | undefined;
	police?: Word;
}
export interface Told {
	onload(loaded: number, all: number): void;
	onready(): void;
	/** Ten times a second, and whenever the phase changes. */
	onstate(state: State): void;
	/** `sound`, `pause`, and `again` are the page's to decide. */
	onpress(what: Press): void;
	onfail(why: string): void;
}

/** Where the rear axle is in the car's own meters: the game's car turns around it. */
const REAR = -REAL.wheelbase / 2;
/** The driver's eyes, in the car. A guess from where the headrest is. */
const EYES = new Vector3(0.375, 1.27, -0.1);
const SIDES = ['left', 'right'] as const;
const both = (name: string) => SIDES.map((side) => `${name}-${side}`);
const dark = new Color(1, 1, 1);
/** Rolling once around, in meters. */
const AROUND = 1000 / 60 / REAL.wheelRpm;

/** Low beam as Europe has it: dark above a line that rises to the right, so that it blinds nobody. */
const beam = () =>
	picture(256, 256, (context) => {
		const image = context.createImageData(256, 256);
		for (let y = 0; y < 256; y++)
			for (let x = 0; x < 256; x++) {
				const [u, v] = [(x - 128) / 128, (128 - y) / 128];
				const line = 0.055 + clamp(u * 0.26, 0, 0.08);
				const edge = 1 / (1 + Math.exp((v - line) * 85));
				const wide = Math.exp(-((u / 0.62) ** 4));
				// Brightest just below the line, since that's what's far away.
				const near =
					0.1 + 0.9 * Math.exp(-(((v - line + 0.06) / 0.15) ** 2)) * Math.exp(-((u / 0.34) ** 2));
				const light = 255 * Math.min(edge * wide * near + 0.03 * wide, 1);
				image.data.set([light, light, light, 255], (y * 256 + x) * 4);
			}
		context.putImageData(image, 0, 0);
	});

export class DriveScene {
	readonly #renderer: WebGLRenderer;
	readonly #scene = new Scene();
	readonly #camera = new PerspectiveCamera(TUNE.camera.view, 1, 0.08, 1400);
	/** The same camera as the car sees it, for which shapes to draw. */
	readonly #seen = new PerspectiveCamera();
	readonly #sky: Sky;
	readonly #forest: Forest;
	readonly #snow = new Snowfall();
	readonly #controls: Controls;
	readonly #told: Told;
	readonly #manifest: Manifest;
	readonly #stop = new AbortController();
	readonly #still = matchMedia('(prefers-reduced-motion: reduce)').matches;
	/** Stands on the road and turns with it. The car leans in it. */
	readonly #root = new Group();
	#car?: Car;
	#sound?: Sound;
	#speed?: SpeedScreen;
	#game!: Game;
	#world?: World;
	#things!: Things;
	#frame = 0;
	#last = 0;
	#time = 0;
	#size = { width: 1, height: 1 };
	#sharp = 1;
	#slow = 0;
	#paused = false;
	#loud = false;
	#inside = false;
	#swing = 0;
	#high = 0;
	#rolled = 0;
	#wiper = 0;
	#signal: { side: 'left' | 'right'; since: number } | undefined;
	#lit = '';
	#toldAt = 0;
	#phase: Phase = 'ready';
	#glows: Record<Glow, (Sprite | ReturnType<typeof pool>)[]> = {
		stop: [],
		tail: [],
		left: [],
		right: [],
		back: []
	};
	/** Milliseconds between the last frames, for `measure`. */
	readonly times: number[] = [];

	constructor(canvas: HTMLCanvasElement, manifest: Manifest, told: Told) {
		this.#told = told;
		this.#manifest = manifest;
		const renderer = new WebGLRenderer({
			canvas,
			antialias: true,
			powerPreference: 'high-performance'
		});
		this.#renderer = renderer;
		renderer.toneMapping = NeutralToneMapping;
		renderer.setClearColor(HAZE);
		this.#sky = new Sky(renderer);
		this.#forest = new Forest(renderer);
		const scene = this.#scene;
		scene.environment = this.#sky.light;
		scene.fog = new FogExp2(HAZE, 0.0052);
		const { dusk, beam: power } = TUNE.light;
		const last = new DirectionalLight('#ffb48a', 0.3 * dusk);
		last.position.set(0.62, 0.16, 0.78);
		scene.add(
			this.#sky.mesh,
			this.#forest.group,
			this.#snow.mesh,
			new HemisphereLight('#a3b2c8', '#4a515c', 2.3 * dusk),
			last,
			this.#root
		);
		const lamp = new SpotLight('#eef3ff', power, 130, 0.62, 0.1, 1.15);
		lamp.map = beam();
		lamp.position.set(0, 0.76, 1.95);
		lamp.target.position.set(0, 0.76 - 0.42, 1.95 + 20);
		this.#root.add(lamp, lamp.target, shade(2.75, 5.8, 0.88));

		this.#controls = new Controls(canvas, (what) => this.#press(what));
		this.again();
		this.#load().catch((error: unknown) => {
			if (!this.#stop.signal.aborted) told.onfail(String(error));
		});
	}

	// ---------------------------------------------------------------- Loading

	async #load() {
		const { signal } = this.#stop;
		const files = this.#manifest.files.filter(
			({ name }) => name === 'hardware' || FILES.flat().includes(name)
		);
		const all = files.reduce((sum, { bytes }) => sum + bytes, 0);
		let loaded = 0;
		const get = async (name: string) => {
			const { url } = files.find((one) => one.name === name)!;
			const response = await loadPack(
				url,
				(bytes) => {
					loaded += bytes;
					this.#told.onload(loaded, all);
				},
				signal
			);
			return { name, data: await response.arrayBuffer() };
		};
		const steps = FILES.map((names) => {
			const step = Promise.all(names.map(get));
			// It's awaited in its turn, and may fail before.
			step.catch(() => {});
			return step;
		});
		const [parts, motion, library] = await Promise.all([
			loadJson<PartFacts[]>(this.#manifest.facts, signal),
			loadJson<{ joints: Joint[]; couplings: never[] }>(this.#manifest.motion, signal),
			get('hardware')
		]);
		const car = new Car(this.#manifest, parts, new Motion(motion), 'winter');
		car.setLibrary(await parse(library.data));
		const hold = () => new Promise<void>((go) => setTimeout(go));
		for (const step of steps) {
			const ready = [];
			for (const { name, data } of await step) ready.push({ name, scene: await parse(data) });
			signal.throwIfAborted();
			await car.add(ready, hold);
			signal.throwIfAborted();
		}
		this.#root.add(car.group);
		this.#car = car;
		this.#lights(car);
		const screen = car.labelOf('screen-speed');
		// Without it, the car just has no speed on its dashboard.
		if (screen?.map) this.#speed = new SpeedScreen(screen);
		// One of each thing goes to the graphics chip now, and not in the middle of a bend.
		const warm = this.#things.warm();
		this.#scene.add(warm);
		this.#show();
		this.#renderer.compile(this.#scene, this.#camera);
		this.#draw();
		warm.removeFromParent();
		this.#frame = requestAnimationFrame(this.#tick);
		this.#told.onready();
	}
	#lights(car: Car) {
		const at = (name: string, back = 0): [number, number, number] => {
			const { x, y, z } = car.placeOf(name) ?? new Vector3();
			return [x, y, z + back];
		};
		const add = (to: Glow, one: Sprite | ReturnType<typeof pool>) => {
			this.#glows[to].push(one);
			car.group.add(one);
		};
		for (const side of SIDES) {
			add('tail', glow('#ff2418', 0.5, at(`tail-lamp-red-cover-${side}`, -0.13), 0.55));
			add('stop', glow('#ff2418', 1.25, at(`tail-lamp-red-cover-${side}`, -0.14), 0.8));
			add(side, glow('#ff8c12', 0.9, at(`tail-lamp-clear-cover-${side}`, -0.17), 1.1));
			add(side, glow('#ff8c12', 0.9, at(`front-turn-signal-${side}`, 0.12), 1.1));
			add(side, glow('#ff8c12', 0.3, at(`mirror-turn-signal-${side}`, 0.04), 1));
		}
		add('stop', glow('#ff2418', 0.55, at('high-stop-lamp', -0.12), 0.8));
		add('back', glow('#ffffff', 0.7, at('reversing-lamp', -0.12), 0.6));
		const red = pool('#a01810', 3.4, 5, -4.2, 0.5);
		this.#glows.stop.push(red);
		this.#root.add(red);
		car.shine(
			[...both('headlamp-projector'), ...both('headlamp-light-guide')],
			new Color(3.2, 3.3, 3.5)
		);
		car.shine(both('daytime-lamp'), new Color(2, 2.05, 2.15));
	}

	// ---------------------------------------------------------------- What the page asks for

	setSize(width: number, height: number) {
		this.#size = { width, height };
		this.#camera.aspect = width / height;
		this.#resize();
		if (this.#car) this.#draw();
	}
	#resize() {
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * this.#sharp);
		this.#renderer.setSize(this.#size.width, this.#size.height, false);
	}
	setPaused(paused: boolean) {
		this.#paused = paused;
		if (paused) {
			this.#controls.release();
			this.#sound?.quiet();
		}
	}
	/** The first time, this has to come from a tap or a key: browsers want that. */
	setLoud(loud: boolean) {
		this.#loud = loud;
		if (loud) this.#sound ??= new Sound();
		else this.#sound?.quiet();
	}
	setPedal(which: 'gas' | 'brake', down: boolean) {
		this.#controls.pedals[which] = down;
	}
	/** Behind the car, or in the driver's seat. */
	look() {
		this.#inside = !this.#inside;
		return this.#inside;
	}
	/** A new road from its start. */
	again(seed = Math.floor(Math.random() * 1e9)) {
		this.#world?.group.removeFromParent();
		this.#world?.dispose();
		this.#things?.group.removeFromParent();
		this.#game = new Game(seed);
		this.#world = new World(this.#game, this.#forest);
		this.#things = new Things(this.#game);
		this.#scene.add(this.#world.group, this.#things.group);
		this.#signal = undefined;
		this.#swing = this.#game.car.heading;
		this.#high = this.#game.road.at(this.#game.s).y;
		this.#tell();
	}
	#press(what: Press) {
		if (what === 'left' || what === 'right')
			this.#signal = this.#signal?.side === what ? undefined : { side: what, since: this.#time };
		else this.#told.onpress(what);
	}
	#tell() {
		const { phase, car, distance, uses, end } = this.#game;
		const { mode, engine, battery } = car.hybrid.flow;
		this.#phase = phase;
		this.#toldAt = this.#time;
		this.#speed?.show(car.kmh, car.backward);
		this.#told.onstate({
			phase,
			kmh: car.kmh,
			backward: car.backward,
			mode,
			engine,
			battery,
			charge: car.hybrid.charge,
			distance,
			uses,
			end,
			signal: this.#signal?.side,
			police: this.#game.patrol.word
		});
	}

	// ---------------------------------------------------------------- Frames

	#tick = (now: number) => {
		this.#frame = requestAnimationFrame(this.#tick);
		const ms = Math.min(now - this.#last, 100);
		this.#last = now;
		if (this.#paused || !this.#size.width) return;
		this.#pace(ms);
		this.#play(ms / 1000);
		this.#show();
		this.#draw();
	};
	#play(seconds: number) {
		const input = this.#controls.read();
		const steps = Math.max(1, Math.ceil(seconds * 120));
		for (let k = 0; k < steps; k++) this.#move(seconds / steps, input);
	}
	#move(dt: number, input: ReturnType<Controls['read']>) {
		const game = this.#game;
		this.#time += dt;
		game.step(dt, input);
		const { car } = game;
		this.#rolled += car.speed * dt;
		// Behind the car, but never as fast as it turns.
		this.#swing += (car.heading - this.#swing) * (1 - Math.exp(-dt / TUNE.camera.lag));
		// Wipers go as long as it snows, and then on to where they park.
		if (game.snowing > 0.05 || this.#wiper % 360 > 1) this.#wiper += dt * 270;
		else this.#wiper = 0;
		// Three blinks, as for changing lanes.
		if (this.#signal && this.#time - this.#signal.since > 3.4) this.#signal = undefined;
		if (this.#phase !== game.phase || this.#time - this.#toldAt > 0.1) this.#tell();
	}

	/** Puts the picture where the game is. */
	#show() {
		const game = this.#game;
		const { car, road } = game;
		const [sin, cos] = [Math.sin(car.heading), Math.cos(car.heading)];
		const ground = (ahead: number, left: number) =>
			height(road, car.x + sin * ahead + cos * left, car.z + cos * ahead - sin * left);
		const half = REAL.track / 2;
		const [fl, fr, rl, rr] = [
			ground(REAL.wheelbase, half),
			ground(REAL.wheelbase, -half),
			ground(0, half),
			ground(0, -half)
		];
		const root = this.#root;
		const middle = (fl + fr + rl + rr) / 4;
		root.position.set(car.x - sin * REAR, middle, car.z - cos * REAR);
		root.rotation.set(
			Math.atan2(rl + rr - fl - fr, 2 * REAL.wheelbase),
			car.heading,
			Math.atan2(fl + rl - fr - rr, 4 * half),
			'YXZ'
		);
		this.#pose();
		this.#shine();
		this.#world!.step();
		this.#things.step(this.#time);
		this.#aim(middle);
		this.#forest.step(root.position, this.#camera.getWorldDirection(to));
	}
	#pose() {
		const shown = this.#car;
		if (!shown) return;
		const { car } = this.#game;
		shown.group.rotation.set(-car.dip, 0, car.lean);
		// The body leans, and the wheels stay on the road: their arms swing by as much. In mm per degree, from the parts list's own tables.
		const deg = 180 / Math.PI;
		const down = (x: number, z: number) => (x * car.lean + z * car.dip) * 1000;
		const swing = (x: number, z: number, most: number) => clamp(-down(x, z) / most, -9, 11);
		const turned = ((this.#rolled / AROUND) * 360) % 360000;
		shown.setJoints({
			'steering-wheel-turn': clamp(
				(car.wheels * deg * REAL.steeringMost) / 36.4,
				-REAL.steeringMost,
				REAL.steeringMost
			),
			'front-hub-turn': turned,
			'rear-hub-turn': turned,
			'rear-hub-turn@right': turned,
			'front-lower-arm-swing': swing(0.77, 1.39, 6.45),
			'front-lower-arm-swing@right': swing(-0.77, 1.39, 6.45),
			'rear-axle-arm-swing': swing(0.77, -1.39, 7.9),
			'rear-axle-arm-swing@right': swing(-0.77, -1.39, 7.9),
			...(this.#wiper && { 'wiper-crank-turn': this.#wiper % 360 })
		});
	}
	/** Which lamps are on. It only touches them when that changes. */
	#shine() {
		const { car, phase } = this.#game;
		const stops =
			(car.push < -0.7 && car.speed > 0.2) ||
			phase === 'ready' ||
			phase === 'over' ||
			(car.speed === 0 && !car.backward);
		const blinks =
			phase === 'ending' || phase === 'over'
				? this.#time % 0.75 < 0.4
				: (this.#time - (this.#signal?.since ?? 0)) % 0.75 < 0.4;
		const side = phase === 'ending' || phase === 'over' ? 'both' : this.#signal?.side;
		const now = `${stops}|${car.backward}|${side}|${side && blinks}`;
		if (now === this.#lit || !this.#car) return;
		if (side && this.#loud) this.#sound?.tick(blinks);
		this.#lit = now;
		const shown = this.#car;
		shown.shine(
			both('tail-lamp-red-cover'),
			stops ? new Color(3.4, 1.15, 1.1) : new Color(1.5, 1.03, 1.02)
		);
		shown.shine(['high-stop-lamp'], stops ? new Color(3, 1.1, 1.08) : dark);
		shown.shine(['reversing-lamp'], car.backward ? new Color(3, 3, 3) : dark);
		const set = (which: Glow, on: boolean) =>
			this.#glows[which].forEach((one) => (one.visible = on));
		set('stop', stops);
		set('tail', !stops);
		set('back', car.backward);
		for (const one of SIDES) {
			const on = blinks && (side === one || side === 'both');
			set(one, on);
			shown.shine(
				[`front-turn-signal-${one}`, `tail-lamp-clear-cover-${one}`, `mirror-turn-signal-${one}`],
				on ? new Color(2.8, 1.75, 1.05) : dark
			);
		}
	}
	#aim(ground: number) {
		const { car, ground: under } = this.#game;
		const { far, high, at, view, wider } = TUNE.camera;
		const camera = this.#camera;
		const fast = car.kmh / REAL.topKmh;
		const narrow = this.#size.width < this.#size.height;
		this.#high += (ground - this.#high) * 0.2;
		const shakes = this.#still ? 0 : TUNE.shake * under.snow * Math.min(car.kmh / 25, 1);
		const [shakeX, shakeY] = [
			Math.sin(this.#time * 47) * shakes,
			Math.sin(this.#time * 61 + 1) * shakes
		];
		if (this.#inside && this.#car) {
			this.#car.group.updateWorldMatrix(true, false);
			camera.position.copy(EYES).applyMatrix4(this.#car.group.matrixWorld);
			camera.position.y += shakeY * 0.6;
			camera.up.set(0, 1, 0).transformDirection(this.#car.group.matrixWorld);
			// Into the bend, as eyes go.
			const look = to.set(
				EYES.x + Math.tan(clamp(car.wheels * 1.1, -0.5, 0.5)) * 12,
				EYES.y - 0.6,
				EYES.z + 12
			);
			camera.lookAt(look.applyMatrix4(this.#car.group.matrixWorld));
			camera.fov = narrow ? 80 : 62;
			camera.near = 0.08;
		} else {
			const back = far * (narrow ? 1.25 : 1) + fast * 0.8;
			const [sin, cos] = [Math.sin(this.#swing), Math.cos(this.#swing)];
			// Around the car's middle, not its rear axle.
			const [x, z] = [this.#root.position.x, this.#root.position.z];
			camera.up.set(0, 1, 0);
			camera.position.set(x - sin * back + shakeX, this.#high + high + shakeY, z - cos * back);
			const { x: cx, z: cz } = camera.position;
			camera.position.y = Math.max(camera.position.y, height(this.#game.road, cx, cz) + 0.9);
			camera.lookAt(x + sin * at.ahead, this.#high + at.high, z + cos * at.ahead);
			camera.fov = mix(view, view + wider, fast) + (narrow ? 14 : 0);
			camera.near = 0.4;
		}
		// Eyes get used to the dark in there.
		this.#renderer.toneMappingExposure = this.#inside ? 1.7 : 1.15;
		camera.updateProjectionMatrix();
	}
	#draw() {
		const camera = this.#camera;
		camera.updateMatrixWorld();
		this.#sky.mesh.position.copy(camera.position);
		const tall = this.#size.height * this.#renderer.getPixelRatio();
		if (this.#car) {
			const { group } = this.#car;
			group.updateWorldMatrix(true, false);
			const seen = this.#seen;
			seen.fov = camera.fov;
			seen.projectionMatrix.copy(camera.projectionMatrix);
			seen.matrixWorldInverse.multiplyMatrices(camera.matrixWorldInverse, group.matrixWorld);
			seen.position.copy(camera.position).applyMatrix4(back.copy(group.matrixWorld).invert());
			this.#car.choose(seen, tall);
		}
		const pixels = tall / (2 * Math.tan((camera.fov * Math.PI) / 360));
		const passed = clamp(this.#time - this.#drawn, 0, 0.1);
		this.#drawn = this.#time;
		this.#snow.step(passed, camera.position, this.#inside ? 0 : this.#game.snowing, pixels);
		const { car, ground } = this.#game;
		if (this.#sound && !this.#paused) {
			this.#sound.step(car, this.#loud);
			this.#sound.plow(ground.snow * Math.min(car.kmh / 40, 1));
			this.#sound.siren(this.#game.patrol.siren, this.#time);
		}
		this.#renderer.render(this.#scene, camera);
	}
	#drawn = 0;
	/** A device that can't keep up gets fewer pixels. */
	#pace(ms: number) {
		if (this.times.push(ms) > 240) this.times.shift();
		// One long pause isn't a slow device.
		if (ms > 80) return;
		this.#slow = ms > 21 ? this.#slow + 1 : Math.max(0, this.#slow - 0.4);
		if (this.#slow < 14 || this.#sharp <= 0.45) return;
		this.#slow = 0;
		this.#sharp -= 0.14;
		this.#resize();
	}

	// ---------------------------------------------------------------- For scripts

	/** Lets the script driver drive, or gives the wheel back. */
	auto(on: boolean, most?: number) {
		const pilot = new Pilot(most);
		this.#controls.auto = on ? () => pilot.drive(this.#game) : undefined;
	}
	/** Drives on by that many seconds at once, and draws a few of the pictures in between. */
	run(seconds: number, input?: ReturnType<Controls['read']>) {
		for (let t = 0; t < seconds; t += 1 / 60) {
			this.#move(1 / 120, input ?? this.#controls.read());
			this.#move(1 / 120, input ?? this.#controls.read());
			if (Math.round(t * 60) % 12 === 0) {
				this.#show();
				this.#draw();
			}
		}
		this.#world!.step(true);
		this.#show();
		this.#draw();
		this.#tell();
		return this.where();
	}
	where() {
		/** How high the wheels' middles are above the road, in mm: they stay there while the body leans. */
		const hubs = ['front-hub', 'front-hub@right', 'rear-hub', 'rear-hub@right'].map((name) => {
			const at = this.#car?.placeOf(name);
			this.#car?.group.updateMatrix();
			return at && Math.round(at.applyMatrix4(this.#car!.group.matrix).y * 1000);
		});
		const { s, d, phase, end, distance, uses, car, things } = this.#game;
		return {
			s,
			d,
			phase,
			end,
			distance,
			uses,
			kmh: car.kmh,
			charge: car.hybrid.charge,
			lean: car.lean,
			dip: car.dip,
			hubs,
			snow: this.#game.snowing,
			police: this.#game.patrol.word,
			things: things.map(({ kind, s: at }) => [kind, Math.round(at - s)])
		};
	}
	/** How long a frame takes with the graphics chip's work in it, while driving. */
	measure(frames = 24) {
		const gl = this.#renderer.getContext();
		const one = new Uint8Array(4);
		const times: number[] = [];
		const parts = { move: 0, show: 0, draw: 0 };
		// Ten at a time, since waiting for the chip after each one would count the waiting.
		for (let k = 0; k < frames; k++) {
			const since = performance.now();
			for (let i = 0; i < 10; i++) {
				const a = performance.now();
				this.#play(1 / 60);
				const b = performance.now();
				this.#show();
				const c = performance.now();
				this.#draw();
				parts.move += b - a;
				parts.show += c - b;
				parts.draw += performance.now() - c;
			}
			gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, one);
			times.push((performance.now() - since) / 10);
		}
		times.sort((a, b) => a - b);
		const { calls, triangles } = this.#renderer.info.render;
		const each = (ms: number) => +(ms / frames / 10).toFixed(2);
		return {
			middle: +times[frames >> 1].toFixed(2),
			worst: +times[Math.floor(frames * 0.95)].toFixed(2),
			move: each(parts.move),
			show: each(parts.show),
			draw: each(parts.draw),
			calls,
			triangles,
			pixels: this.#renderer.getPixelRatio()
		};
	}

	dispose() {
		this.#stop.abort();
		cancelAnimationFrame(this.#frame);
		this.#controls.dispose();
		this.#sound?.dispose();
		this.#world?.dispose();
		this.#speed?.dispose();
		this.#car?.dispose();
		this.#sky.dispose();
		this.#forest.dispose();
		this.#snow.dispose();
		forget();
		this.#renderer.dispose();
		this.#renderer.forceContextLoss();
	}
}
const to = new Vector3();
const back = new Matrix4();
