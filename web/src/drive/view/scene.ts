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
	type Object3D,
	type Sprite
} from 'three';
import { reloadWhenLost } from '../../car/batches';
import { Car, parse } from '../../car/car';
import { Motion, type Joint } from '../../car/motion';
import { loadJson, loadPack } from '../../car/pack';
import { Pace, type Quality } from '../../car/pace';
import type { Manifest, PartFacts } from '../../facts';
import lab from '../../generated/lab.json';
import type { Side } from '../../washing/blades';
import type { Lever, Rear, Wash } from '../../washing/wash';
import type { WasherPack } from '../../washing/washers';
import { Clock } from '../clock';
import { Energy, type EnergyState } from '../energy';
import { speeding } from '../limit';
import { Around } from '../around';
import { Game, type End, type Lights, type Phase } from '../game';
import type { AirbagWords } from '../airbags';
import type { Hit } from '../hits';
import { height } from '../land';
import type { Word } from '../patrol';
import type { Driving, Wheel } from '../driving';
import type { SpikeKind, Tire } from '../punctures';
import { Pilot } from '../pilot';
import { clamp, mix, smooth, toward } from '../random';
import { REAL } from '../real';
import type { Room, Wreck } from '../orbit';
import { Outing, type Result, type Tip } from '../outing';
import { leaving, parking, type Parking } from '../parking';
import type { Leg } from '../route';
import { axes, plus, type V } from '../space';
import { Talk, type Line } from '../talk';
import { TUNE } from '../tune';
import { AirbagsView } from './airbags';
import { Controls, type Press } from './controls';
import { PARTS } from '../eco';
import { PAGES } from './display';
import { Guide } from './guide';
import { Kids } from './kids';
import { Look } from './look';
import { Mirrors, OFTEN } from './mirrors';
import { Reverse } from './reverse';
import { Cabin } from './cabin';
import { Odometer } from './odometer';
import { Screens } from './screens';
import { picture } from './shapes';
import { HOURS, Sky, Snowfall, type HourName } from './sky';
import { Machine, machineryOf, type Machinery } from './machine';
import { Sound } from './sound';
import { lang } from '../../texts';
import { Spare } from './spare';
import { forget, glow, pool, shade, Things } from './things';
import { Forest } from './trees';
import { Spray, Tracks } from './trail';
import { Windows } from './windows';
import { World } from './world';

/** What one sees of the car from outside, and from its driver's seat. Those in one entry only work together. */
export const FILES = [
	['body', 'glass'],
	['steering-and-suspension', 'brakes-and-wheels'],
	['lamps', 'door-mirrors', 'outside-fittings', 'license-plates'],
	['doors', 'tailgate', 'rear-wiper'],
	['body-shell', 'dashboard', 'steering-wheel', 'front-seats', 'cabin-trim']
];
/** The second row comes once one can drive already: the kids aren't in it before the preschool. */
const LATER = ['middle-row', 'spark-plug-area'];
/** Of the parts around the spark plugs, only these are ever seen: the front wipers, and the cowl that they stand in. */
const SEEN = /^(look-)?(wiper|cowl)-/;
/**
 * What a device that can't keep up gets, step by step. First the mirrors get their pictures less often, and before
 * it all gets blurry, none.
 */
const LEVELS = [
	{ sharp: 1, mirrors: OFTEN },
	{ sharp: 1, mirrors: 4 },
	{ sharp: 0.86, mirrors: 4 },
	{ sharp: 0.72, mirrors: 4 },
	{ sharp: 0.72, mirrors: 0 },
	{ sharp: 0.58, mirrors: 0 },
	{ sharp: 0.44, mirrors: 0 }
];
/** The one of them for who chose a low quality: it still has mirrors. */
const LOW = 3;
type Glow = 'stop' | 'tail' | 'left' | 'right' | 'back';
export interface State {
	phase: Phase;
	kmh: number;
	backward: boolean;
	state: EnergyState;
	/** Whether petrol burns. */
	engine: boolean;
	/** kW. Out of the battery is positive. */
	battery: number;
	charge: number;
	/** The engine's coolant, in °C. */
	water: number;
	/** What the last sign allows, in km/h, and whether that's less than one drives: just as the car's own display has it. */
	limit: number;
	fast: boolean;
	/** Meters. */
	distance: number;
	/** l/100 km since the start, and right now. */
	average?: number;
	now?: number;
	/** km on the car's clock. */
	odometer: number;
	/** Seconds since the page is open, and of this drive. */
	time: number;
	driven: number;
	end?: End;
	signal: 'left' | 'right' | undefined;
	lights: Lights;
	/** Whether stability control is on, and which of the car's helpers works right now. */
	stability: boolean;
	/** Whether it's in B, and not in D. */
	low: boolean;
	works: 'abs' | 'stability' | undefined;
	police?: Word;
	/** The tire that got punctured, with whether its spare can go on now. */
	tire?: Tire & { ready: boolean };
	/** What the airbags did, once the drive is over because of a hit. */
	airbags?: AirbagWords;
	/** Whether there's a hedgehog that's worth a look: one that a wheel just met. */
	offended: boolean;
	/** The car is beside the road and doesn't get on: `back` helps. */
	lost: boolean;
	/** What turns inside, while its picture is open. */
	machinery?: Machinery;
	/** Whether the kids' picture shows. */
	kids: boolean;
	trip?: TripState;
	wash?: WashState;
	/** Whether the player looks around the car, and whether it shows a wreck by itself. Then one isn't in the driver's seat. */
	free: boolean;
	tours: boolean;
	/** The reversing camera shows something. */
	reverses: boolean;
}
/** The wipers' lever and the washers. All numbers are 0 to 1. */
export interface WashState {
	lever: Lever;
	rear: Rear;
	/** How dirty each window is where its wiper goes. */
	dirt: Record<Side, number>;
	tank: number;
	/** The pump that runs. */
	pumps?: Side;
	word?: Wash['word'];
}
/** The trip to the preschool and back. Times are in seconds of driving. */
export interface TripState {
	leg: Leg;
	stage: Outing['stage'];
	seconds: number;
	/** Until one is there, or home, and until the preschool closes. */
	left: number;
	closes: number;
	late: boolean;
	/** 0 to 1, there and back. */
	progress: number;
	score: number;
	points: number;
	/** Seconds for which one held others up. */
	held: number;
	next?: { name: string; meters: number };
	/** Someone behind wants to go faster, and how fast one may. */
	pushed?: { limit: number; motorway: boolean };
	/** Where one goes on after a crash. */
	resumes: string;
	/** Off the route, on a road that leads somewhere else. */
	astray: boolean;
	/** What the car still misses to stand on its parking mark, once it stands close by. */
	parks?: Parking['misses'];
	/** What gets one out of the preschool's lot, until one is on the way home. */
	leaves?: ReturnType<typeof leaving>;
	crashes: number;
	line?: Line;
	there?: Result;
	back?: Result;
	all?: Result;
	tips: Tip[];
}
export interface Told {
	onload(loaded: number, all: number): void;
	onready(): void;
	/** Ten times a second, and whenever the phase changes. */
	onstate(state: State): void;
	/** `sound`, `pause`, `again`, and `large` are the page's to decide. */
	onpress(what: Press): void;
	/** The first touch of each hit: with what, from where, and how hard. */
	onhit?(hit: Hit): void;
	onfail(why: string): void;
}

/** Where the rear axle is in the car's own meters: the game's car turns around it. */
const REAR = -REAL.wheelbase / 2;
/** The driver's eyes, in the car: right before the headrest, so as if the seat were some 15 cm further back. From there one sees more of the car. */
const EYES = new Vector3(0.375, 1.27, -0.1);
/**
 * How the driver looks, in degrees: at least and at most so far from top to bottom, and `side` so far to each side, where the two mirrors end. If that
 * doesn't fit, as on a phone held upright, the eyes are up to `back` meters further back, and a part of each mirror is in the picture.
 */
const SEES = { least: 62, most: 98, side: 44.6, back: 0.16 };
const SIDES = ['left', 'right'] as const;
const both = (name: string) => SIDES.map((side) => `${name}-${side}`);
const dark = new Color(1, 1, 1);
/** Rolling once around, in meters. */
const AROUND = 1000 / 60 / REAL.wheelRpm;

/** One key goes through them, from what's on at the start. */
const LIGHTS: Lights[] = ['low', 'high', 'off', 'position'];

/**
 * Low beam as Europe has it: dark above a line that rises to the right, so that it blinds nobody. In high beam a flap in the same lamp folds
 * away, and the line with it.
 */
const beam = (high: boolean) =>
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
				if (high) {
					const far = Math.exp(-((u / 0.3) ** 2) - ((v - 0.03) / 0.16) ** 2);
					const all = 255 * Math.min(far + 0.5 * edge * wide * near + 0.04 * wide, 1);
					image.data.set([all, all, all, 255], (y * 256 + x) * 4);
					continue;
				}
				const light = 255 * Math.min(edge * wide * near + 0.03 * wide, 1);
				image.data.set([light, light, light, 255], (y * 256 + x) * 4);
			}
		context.putImageData(image, 0, 0);
	});

export class DriveScene {
	readonly #renderer: WebGLRenderer;
	readonly #scene = new Scene();
	readonly #camera = new PerspectiveCamera(TUNE.camera.view, 1, 0.08, 1400);
	readonly #haze = new FogExp2(HOURS.evening.haze, 0.0052);
	readonly #day = new HemisphereLight();
	readonly #sunlight = new DirectionalLight('#ffb48a');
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
	/** The car, wherever its body is. */
	readonly #root = new Group();
	/** What it throws on the road below it: its shade, and its lamps' red. */
	readonly #under = new Group();
	readonly #tracks = new Tracks();
	readonly #spray = new Spray();
	readonly #beams = { low: beam(false), high: beam(true) };
	readonly #lamp = new SpotLight('#eef3ff', 0, 130, 0.62, 0.1, 1.15);
	/** What the driver chose. It stays for the next run. */
	#lights: Lights = 'low';
	#stability = true;
	#low = false;
	#car?: Car;
	#sound?: Sound;
	#screens?: Screens;
	#spare?: Spare;
	#mirrors?: Mirrors;
	#reverse?: Reverse;
	/** Where on the page its picture goes. */
	#reverseOf?: HTMLElement;
	#windows?: Windows;
	#airbags?: AirbagsView;
	/** 0 to 1: how fast time passes, since airbags open too fast to see. */
	#speed = 1;
	#rate = 1;
	/** Seconds since the start when the doors unlock, after airbags. */
	#unlocks = Infinity;
	#mirror?: HTMLCanvasElement;
	readonly #odometer = new Odometer();
	readonly #cabin = new Cabin();
	#energy = new Energy();
	#counted = { meters: 0, liters: 0 };
	/** The eco score, as in most of David's photos. */
	#page = PAGES.indexOf('score');
	#line: 'odo' | 'trip' = 'odo';
	#game!: Game;
	#world?: World;
	/** The picture of the road beyond a gate, made while one drives up to it, and the route's, while one is there. */
	#next?: World;
	#route?: World;
	/** Arrows and the parking mark, on a trip. */
	#guide?: Guide;
	/** The last picture of where one was. It fades away over where one is now. */
	readonly #veil = document.createElement('canvas');
	#things!: Things;
	#frame = 0;
	#last = 0;
	#time = 0;
	#size = { width: 1, height: 1 };
	#quality: Quality = 'auto';
	readonly #pace = new Pace(LEVELS.length - 1);
	readonly #clock = new Clock();
	#paused = false;
	#loud = false;
	#inside = false;
	/** Whether the picture is the driver's right now: not from a car that has tipped over, nor while it shows a wreck. */
	#sits = false;
	readonly #look: Look;
	/** What's around the car, and until when that's still true. */
	#around?: { what: Around; game: Game; until: number };
	/** Whether the wreck was shown, or somebody wanted to see something else. */
	#toured = false;
	/** Real seconds since the last picture. */
	#passed = 0;
	#swing = 0;
	/** How far the driver's head leans because of the springs, and with the ground, in radians. */
	#leans = 0;
	#slope = 0;
	#high = 0;
	/** 0 to 1: how far the camera has gone to a flat tire, to look at it. */
	#visit = 0;
	/** The hedgehog that met a wheel, close up, or the kids, and where on the page. */
	readonly #close = new PerspectiveCamera(30, 1.5, 0.05, 1400);
	#frameOf?: HTMLElement;
	readonly #kids = new Kids();
	/** The picture of what turns inside: where on the page, what loads it, and it. */
	#machineOf?: HTMLElement;
	#open?: () => Promise<Machine>;
	#machine?: Machine;
	/** The one who's talking. */
	#talk = new Talk();
	#outing?: Outing;
	/** The kids' picture shows on request, until then, in seconds. */
	#glances = 0;
	/** 0 to 1: how far the camera has stepped back at a run's end. */
	#away = 0;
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
		this.#look = new Look(this.#still, () => {
			this.#reflect();
			if (this.#car) this.#tell();
		});
		this.#manifest = manifest;
		const renderer = new WebGLRenderer({
			canvas,
			antialias: true,
			powerPreference: 'high-performance'
		});
		this.#renderer = renderer;
		reloadWhenLost(canvas, this.#stop.signal);
		renderer.toneMapping = NeutralToneMapping;
		this.#sky = new Sky(renderer);
		this.#forest = new Forest(renderer);
		const scene = this.#scene;
		scene.fog = this.#haze;
		scene.add(
			this.#sky.mesh,
			this.#forest.group,
			this.#snow.mesh,
			this.#day,
			this.#sunlight,
			this.#root,
			this.#under,
			this.#tracks.mesh,
			this.#spray.mesh
		);
		const lamp = this.#lamp;
		lamp.map = this.#beams.low;
		lamp.position.set(0, 0.76, 1.95);
		lamp.target.position.set(0, 0.76 - 0.42, 1.95 + 20);
		this.#root.add(lamp, lamp.target);
		this.#under.add(shade(2.75, 5.8, 0.88));

		Object.assign(this.#veil.style, {
			position: 'absolute',
			inset: '0',
			width: '100%',
			height: '100%',
			opacity: '0',
			pointerEvents: 'none'
		});
		this.#veil.ariaHidden = 'true';
		canvas.after(this.#veil);
		this.#controls = new Controls(
			canvas,
			(what) => this.#press(what),
			this.#look,
			() => this.#paused || this.#game.phase !== 'driving' || this.#game.car.pace < 0.15
		);
		this.begin(true);
		this.#load().catch((error: unknown) => {
			if (!this.#stop.signal.aborted) told.onfail(String(error));
		});
	}

	// ---------------------------------------------------------------- Loading

	async #load() {
		const { signal } = this.#stop;
		const files = this.#manifest.files.filter(
			({ name }) => name === 'hardware' || [...FILES.flat(), ...LATER].includes(name)
		);
		const { airbags } = this.#manifest;
		const all = files
			.filter(({ name }) => !LATER.includes(name))
			.reduce((sum, { bytes }) => sum + bytes, airbags.bytes);
		let loaded = 0;
		const count = (bytes: number) => {
			loaded += bytes;
			this.#told.onload(loaded, all);
		};
		const bags = loadPack(airbags.url, count, signal).then((one) => one.arrayBuffer());
		// It's awaited at the end, and may fail before.
		bags.catch(() => {});
		const get = async (name: string) => {
			const { url } = files.find((one) => one.name === name)!;
			const response = await loadPack(url, count, signal);
			return { name, data: await response.arrayBuffer() };
		};
		const steps = FILES.map((names) => {
			const step = Promise.all(names.map(get));
			// It's awaited in its turn, and may fail before.
			step.catch(() => {});
			return step;
		});
		const [parts, motion, library] = await Promise.all([
			loadJson<PartFacts[]>(this.#manifest.facts[lang], signal),
			loadJson<{ joints: Joint[]; couplings: never[] }>(this.#manifest.motion, signal),
			get('hardware')
		]);
		const moves = new Motion(motion);
		const car = new Car(this.#manifest, parts, moves, 'winter');
		const shapes = await parse(library.data);
		car.setLibrary(shapes);
		this.#open = () =>
			Machine.load(this.#manifest, parts, moves, shapes, this.#renderer, this.#game.car, signal);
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
		this.#cabin.shade(car.group);
		this.#wire(car);
		// The displays' letters are drawn with it.
		await Promise.all(
			[`600 20px 'Hanken Grotesk'`, `20px 'Open Sans'`].map((font) => document.fonts.load(font))
		);
		signal.throwIfAborted();
		this.#screens = new Screens(car);
		this.#spare = new Spare(car);
		this.#mirrors = new Mirrors(car, moves, EYES);
		this.#reverse = new Reverse(car);
		this.#share();
		this.#airbags = new AirbagsView(car, await bags);
		signal.throwIfAborted();
		this.#screens.mirror(this.#mirror);
		// One of each thing goes to the graphics chip now, and not in the middle of a bend.
		const warm = this.#things.warm();
		this.#scene.add(warm);
		this.#show();
		this.#renderer.compile(this.#scene, this.#camera);
		this.#draw();
		warm.removeFromParent();
		this.#frame = requestAnimationFrame(this.#tick);
		this.#told.onready();
		car.group.add(this.#kids.group);
		const late = files.filter(({ name }) => LATER.includes(name));
		for (const { name, url } of late) {
			const data = await (await loadPack(url, () => {}, signal)).arrayBuffer();
			const scene = await parse(data);
			if (name === 'spark-plug-area')
				for (const one of scene.children.flatMap(({ children }) => children)) {
					let seen = false;
					one.traverse((node) => (seen ||= SEEN.test(node.name)));
					if (!seen) one.removeFromParent();
				}
			signal.throwIfAborted();
			await car.add([{ name, scene }], hold);
			this.#cabin.shade(car.group);
		}
		await car.release(hold);
		await this.#wipers(car, hold);
	}
	/** The windows only get dirty once one drives, so all of that comes last. */
	async #wipers(car: Car, hold: () => Promise<void>) {
		const { signal } = this.#stop;
		if (!('washers' in lab) || !lab.washers) return;
		const pack = await loadJson<WasherPack>(lab.washers, signal);
		const windows = new Windows(pack);
		await windows.mount(car, pack, hold);
		signal.throwIfAborted();
		this.#windows = windows;
		this.#light();
	}
	#light() {
		const { above, light } = HOURS[this.#hour];
		if (this.#windows) this.#windows.light = new Color(above).multiplyScalar(light * 0.2);
	}
	#wire(car: Car) {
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
		// What the reversing lamp lights up.
		const white = pool('#8f94a0', 5.2, 6.4, -5, 0.4);
		this.#glows.back.push(white);
		this.#under.add(red, white);
	}

	// ---------------------------------------------------------------- What the page asks for

	setSize(width: number, height: number) {
		this.#size = { width, height };
		this.#camera.aspect = width / height;
		this.#resize();
		if (this.#car) this.#draw();
	}
	#resize() {
		this.#renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * this.#level.sharp);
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
	/** Behind the car, or in the driver's seat. Whoever looks around first gets the usual view back. */
	look() {
		if (this.#look.mode === 'free') this.usual();
		else {
			const tours = this.#look.mode === 'tour';
			this.#inside = tours || !this.#inside;
			this.#look.reset();
			// From the seat, it stays there. Back outside, it goes around again.
			this.#toured = this.#inside;
			this.#reflect();
		}
		return this.#inside;
	}
	/** After a look around: behind the car or straight ahead again, or on around a wreck. */
	usual() {
		if (this.#look.mode !== 'free') return;
		if (this.#wrecked && !this.#sits) this.#tour();
		else this.#look.rest();
	}
	/** So many pixels at the picture's lower end lie under a card. */
	setCovered(pixels: number) {
		this.#look.covers = pixels;
	}
	/** Mirrors only work for who sits in the car. And like whoever looks around it, they show what's behind. */
	#reflect() {
		if (!this.#mirrors) return;
		this.#mirrors.on = this.#inside && this.#look.mode !== 'tour';
		const wide = this.#backs || this.#look.busy;
		this.#forest.mirrored = wide ? 0.3 : this.#mirrors.on ? 0.88 : 0;
		if (this.#world) this.#world.mirrored = wide || this.#mirrors.on;
	}
	/** The car's color display once more, on a canvas of the page, or none. */
	mirror(canvas?: HTMLCanvasElement) {
		this.#mirror = canvas;
		this.#screens?.mirror(canvas);
	}
	/** The next page of the car's color display, or a certain one, as the keys on the steering wheel do. */
	page(to = this.#page + 1) {
		this.#page = to % PAGES.length;
	}
	/** Between all km and this drive's, as the TRIP key does. */
	trip() {
		this.#line = this.#line === 'odo' ? 'trip' : 'odo';
	}
	/** The trip from its start, or the endless road. */
	begin(trip: boolean, seed?: number) {
		this.board(false);
		this.again(seed, trip ? 'there' : undefined);
		// A new day: clean windows, and a full tank.
		this.#windows?.wash.refill();
		const { route, car } = this.#game;
		if (route) this.#game.outing = this.#outing = new Outing(route, car);
		this.#talk = Object.assign(new Talk(), { on: this.#talk.on });
		this.#tell();
	}
	/** At the preschool: the kids get in. */
	pickUp() {
		if (this.#outing?.stage !== 'waits' || this.#kids.group.visible) return;
		this.board(true);
		this.#talk.say('in');
		this.#tell();
	}
	/** And home. */
	goHome() {
		const outing = this.#outing;
		if (outing?.stage !== 'waits') return;
		this.board(true);
		const there = this.#game;
		this.#swap('back', (car, before) => {
			this.#game.takes(there);
			this.#swing = car.heading;
			this.#high = car.y;
			this.#world!.step(true);
			outing.leg = 'back';
			outing.board(car, before);
			outing.start('back', this.#game.route!, car);
		});
	}
	/** After a crash on the trip: from where that stretch began, with the petrol counted. */
	goOn() {
		const outing = this.#outing;
		if (!outing || this.#game.phase !== 'over') return;
		const { leg, resumes } = outing;
		this.#swap(leg, (car, before) => {
			this.#game.skip(resumes);
			this.#swing = car.heading;
			this.#high = car.y;
			this.#world!.step(true);
			outing.board(car, before);
		});
	}
	/** Others on the same road, with the same trip on it. */
	#swap(leg: Leg, set: (car: Driving, before: Driving['hybrid']) => void) {
		const { trip, eco, car, route } = this.#game;
		const [counted, outing] = [this.#counted, this.#outing];
		this.again(undefined, leg, route?.seed);
		this.#outing = outing;
		const game = this.#game;
		Object.assign(game, { trip, eco, outing });
		this.#counted = counted;
		set(game.car, car.hybrid);
		this.#tell();
	}
	/** Looks back at the kids for a while. */
	glance() {
		if (!this.#kids.group.visible) return;
		this.#glances = this.#glances > this.#time ? 0 : this.#time + 6;
		this.#tell();
	}
	get talks() {
		return this.#talk.on;
	}
	setTalks(on: boolean) {
		this.#talk.on = on;
		if (!on) this.#talk.line = undefined;
		this.#tell();
	}
	/** A new road from its start: the endless one, or a leg of the route. `ground` keeps the snow of an earlier one. */
	again(seed = Math.floor(Math.random() * 1e9), leg?: Leg, ground?: number) {
		this.#outing = undefined;
		this.#windows?.wash.release();
		if (!leg) this.board(false);
		for (const one of [this.#world, this.#next, this.#route]) this.#forget(one);
		this.#next = this.#route = undefined;
		this.#things?.group.removeFromParent();
		this.#game = new Game(seed, leg, ground);
		this.#turn(this.#game.route?.leg ?? 'evening');
		this.#hour = this.#game.route?.leg ?? 'evening';
		this.#light();
		this.#world = new World(this.#game.here, this.#game.punctures, this.#forest, this.#hour);
		this.#game.onmove = () => this.#fade();
		this.#guide?.dispose();
		this.#guide = this.#game.route && new Guide(this.#game.route);
		if (this.#guide) this.#scene.add(this.#guide.group);
		this.#things = new Things(this.#game);
		this.#reflect();
		this.#scene.add(this.#world.group, this.#things.group);
		this.#game.lights = this.#lights;
		this.#game.car.stability = this.#stability;
		this.#game.car.low = this.#low;
		this.#game.onhit = (hit) => {
			if (this.#loud) this.#sound?.thud(hit.hard);
			if (this.#game.phase === 'driving') this.#outing?.crash(hit.speed);
			if (this.#kids.group.visible) this.#talk.say('crash');
			// The game has asked its airbags right before.
			const opens = [...this.#game.airbags.open.values()].includes(hit.time);
			if (opens) {
				if (this.#loud) this.#sound?.bang();
				this.#speed = this.#still ? 1 : 0;
				this.#unlocks = hit.time + 0.9;
			}
			this.#told.onhit?.(hit);
		};
		this.#tracks.clear();
		this.#speed = this.#rate = 1;
		this.#unlocks = Infinity;
		this.#away = this.#visit = 0;
		this.#toured = false;
		this.#look.reset();
		this.#signal = undefined;
		this.#energy = new Energy();
		this.#counted = { meters: 0, liters: 0 };
		this.#swing = this.#game.car.heading;
		this.#high = this.#game.road.at(this.#game.s).y;
		this.#tell();
	}
	#hour: HourName = 'evening';
	#forget(world?: World) {
		world?.group.removeFromParent();
		world?.dispose();
	}
	/** Keeps the picture as it is, and lets it fade: what's below may change meanwhile. */
	#fade() {
		const { width, height: tall } = this.#size;
		if (!this.#car || !width) return;
		this.#draw();
		const veil = this.#veil;
		[veil.width, veil.height] = [width, tall];
		veil.getContext('2d')!.drawImage(this.#renderer.domElement, 0, 0, width, tall);
		for (const one of veil.getAnimations()) one.cancel();
		veil.animate({ opacity: [1, 1, 0] }, { duration: 1100, easing: 'ease-in-out' });
	}
	/** Back on the road, from beside it or from another one. The petrol stays counted. */
	back() {
		if (this.#paused || !this.#game.back()) return false;
		this.#follow(true);
		this.#controls.release();
		this.#show();
		this.#tell();
		return true;
	}
	/** Shows the road where the car is now, and gets the one that it may come to next ready. */
	#follow(jumps = false) {
		const { here, beyond, punctures, car } = this.#game;
		if (beyond && this.#next?.region !== beyond && here !== beyond) {
			this.#forget(this.#next);
			this.#next = new World(beyond, punctures, this.#forest, this.#hour, true);
			this.#scene.add(this.#next.group);
		}
		if (this.#world!.region !== here) {
			const was = this.#world!;
			const to = here === beyond ? this.#next : this.#route;
			if (here === beyond) this.#route = was;
			else this.#next = was;
			was.show(false);
			this.#world = to ?? new World(here, punctures, this.#forest, this.#hour, true);
			this.#scene.add(this.#world.group);
			this.#reflect();
			this.#world.show(true);
			jumps = true;
		} else if (here !== beyond) this.#next?.step();
		if (!jumps) return;
		this.#world!.step(true);
		this.#swing = car.heading;
		this.#high = car.y;
		this.#tracks.clear();
	}
	/** A low sun on the way to the preschool, and dusk on the way home. */
	#turn(name: HourName) {
		const hour = HOURS[name];
		const { dusk } = TUNE.light;
		this.#sky.hour = name;
		this.#scene.environment = this.#sky.light;
		this.#haze.color.set(hour.haze);
		this.#renderer.setClearColor(hour.haze);
		this.#day.color.set(hour.above);
		this.#day.groundColor.set(hour.below);
		this.#day.intensity = hour.light * dusk;
		this.#sunlight.intensity = hour.last * dusk;
		this.#sunlight.position.copy(hour.sun).setY(0.16);
		this.#cabin.light(hour.cabin);
	}
	#press(what: Press) {
		if (what === 'left' || what === 'right')
			this.#signal = this.#signal?.side === what ? undefined : { side: what, since: this.#time };
		else if (what === 'lights') this.turnLights();
		else if (what === 'stability') this.setStability(!this.#stability);
		else if (what === 'low') this.shift();
		else if (what === 'spare') this.changeWheel();
		else if (what === 'page') this.page();
		else if (what === 'trip') this.trip();
		else if (what === 'wipers') this.turnWipers();
		else if (what === 'rear-wiper') this.turnRear();
		else if (what === 'wash-front') this.spray('front');
		else if (what === 'wash-rear') this.spray('rear');
		else if (what === 'wash-ends') this.spray();
		else this.#told.onpress(what);
	}
	/** The lever's next position, or a certain one: AUTO, slow, fast, and off. */
	turnWipers(to?: Lever) {
		this.#windows?.wash.setLever(to);
		this.#tell();
	}
	/** The end of the lever: the rear wiper off, now and then, or on. */
	turnRear(to?: Rear) {
		this.#windows?.wash.setRear(to);
		this.#tell();
	}
	/** Sprays one of the windows until it's called without one, and at least a bit. The wiper follows by itself. */
	spray(side?: Side) {
		const wash = this.#windows?.wash;
		if (side) wash?.press(side);
		else wash?.release();
		this.#tell();
	}
	/** To the next: low, high, off, and position lights. */
	turnLights(to = LIGHTS[(LIGHTS.indexOf(this.#lights) + 1) % LIGHTS.length]) {
		this.#game.lights = this.#lights = to;
		this.#tell();
	}
	setStability(on = !this.#stability) {
		this.#game.car.stability = this.#stability = on;
		this.#tell();
	}
	/** From D to B, or back. */
	shift(low = !this.#low) {
		this.#game.car.low = this.#low = low;
		this.#tell();
	}
	/** The kids are in their seats, or not. */
	board(aboard: boolean) {
		this.#kids.group.visible = aboard;
	}
	/** Where on the page to show what the reversing camera sees, or nowhere. The car's own screen always does. */
	setReverse(element?: HTMLElement) {
		this.#reverseOf = element;
	}
	/** Whether the reversing camera is on. */
	get #backs() {
		const { car, phase } = this.#game;
		return car.backward && phase === 'driving' && !!this.#reverse?.every;
	}
	/** Where on the page to show the hedgehog that a wheel met, or nowhere. */
	setFrame(element?: HTMLElement) {
		this.#frameOf = element;
	}
	/** Where on the page to show what turns inside, or nowhere. It loads the first time. */
	setMachine(element?: HTMLElement) {
		this.#machineOf = element;
		const open = this.#open;
		if (!element || !open) return;
		this.#open = undefined;
		open().then(
			(machine) => (this.#machine = machine),
			(error: unknown) => {
				// The next try may work.
				this.#open = open;
				if (!this.#stop.signal.aborted) console.warn(error);
			}
		);
	}
	/** Puts the spare on, if the car stands and needs it. */
	changeWheel() {
		if (this.#paused || !this.#game.punctures.change()) return;
		this.#tell();
	}
	get #fast() {
		return speeding(this.#game.car.kmh, this.#game.posted);
	}
	/** What the page was told of the last sign. It changes there and on the car's display at once. */
	#sign = '';
	#tell() {
		const { phase, car, distance, trip, end, punctures, airbags } = this.#game;
		const { state, engine, battery } = this.#energy;
		// The preschool closes at a whole minute of the player's own clock.
		if (phase === 'driving' && this.#phase === 'ready' && this.#outing?.seconds === 0)
			this.#outing.open((Date.now() / 1000) % 60);
		this.#phase = phase;
		this.#toldAt = this.#time;
		this.#sign = `${this.#game.posted}${this.#fast}`;
		const { meters, liters } = trip;
		this.#odometer.add(meters - this.#counted.meters, liters - this.#counted.liters);
		this.#counted = { meters, liters };
		if (phase === 'over') this.#odometer.keep();
		this.#told.onstate({
			phase,
			kmh: car.kmh,
			backward: car.backward,
			state,
			engine,
			battery,
			charge: car.hybrid.charge,
			water: car.hybrid.water,
			limit: this.#game.posted,
			fast: this.#fast,
			distance,
			average: trip.average,
			now: trip.now,
			odometer: this.#odometer.km,
			time: this.#time,
			driven: this.#game.time,
			end,
			signal: this.#signal?.side,
			lights: this.#lights,
			stability: this.#stability,
			low: this.#low,
			works: phase === 'driving' ? car.works : undefined,
			police: this.#game.patrol.word,
			tire: punctures.tire && { ...punctures.tire, ready: punctures.ready },
			airbags: phase === 'over' ? airbags.words : undefined,
			offended: !!punctures.offended,
			lost: this.#game.lost,
			machinery: this.#machineOf && machineryOf(car),
			kids: this.#kids.group.visible && (this.#glances > this.#time || !!this.#talk.line),
			trip: this.#trip(),
			wash: this.#washing,
			free: this.#look.mode === 'free',
			tours: this.#look.mode === 'tour',
			reverses: this.#backs || (this.#reverse?.shown ?? 0) > 0
		});
	}

	get #washing(): WashState | undefined {
		const wash = this.#windows?.wash;
		if (!wash) return;
		const { lever, rear, panes, share, pumping, word } = wash;
		const dirt = { front: panes.front.dirt, rear: panes.rear.dirt };
		return { lever, rear, dirt, tank: share, pumps: pumping, word };
	}
	#trip(): TripState | undefined {
		const outing = this.#outing;
		if (!outing) return;
		const { leg, stage, seconds, closes, late, progress, crashes, done } = outing;
		const { s, route } = this.#game;
		const ends = stage === 'home';
		return {
			leg,
			stage,
			seconds,
			left: outing.left,
			closes,
			late,
			progress,
			crashes,
			score: outing.score,
			points: outing.points,
			held: outing.held,
			next: outing.next,
			pushed: outing.pushed
				? { limit: this.#game.limit(s), motorway: route?.section(s).kind === 'motorway' }
				: undefined,
			resumes: outing.resumesAt,
			astray: outing.astray,
			parks: route && stage === 'driving' ? parking(this.#game, route).misses : undefined,
			leaves: stage === 'driving' ? leaving(this.#game) : undefined,
			line: this.#talk.line,
			there: done.there,
			back: done.back,
			all: ends ? outing.all : undefined,
			tips: ends ? outing.tips : []
		};
	}

	// ---------------------------------------------------------------- Frames

	#tick = (now: number) => {
		this.#frame = requestAnimationFrame(this.#tick);
		const ms = now - this.#last;
		this.#last = now;
		if (!this.#size.width) return;
		this.#passed = Math.min(ms, 100) / 1000;
		this.#look.watch(this.#game.car.pace * 3.6, this.#paused);
		const hand = this.#look.may ? 'grab' : '';
		const { style } = this.#renderer.domElement;
		if (style.cursor !== hand) style.cursor = hand;
		if (this.#paused) {
			// The drive stands still, but one may look at it.
			if (!this.#look.busy) return;
			this.#show();
			this.#draw();
			return;
		}
		this.#keepUp(ms);
		const real = this.#clock.take(ms) / 1000;
		const seconds = real * this.#slows(real);
		const since = performance.now();
		this.#play(seconds);
		this.#clock.worked(performance.now() - since, seconds);
		this.#show();
		this.#draw();
	};
	/** How fast time passes now: while airbags fill, almost not at all. */
	#slows(seconds: number) {
		const { lasts, speed, back } = TUNE.airbags;
		const { airbags, time } = this.#game;
		const last = Math.max(-Infinity, ...airbags.open.values());
		if (this.#speed < 1 && time - last > lasts)
			this.#speed = Math.min(this.#speed + seconds / back, 1);
		return (this.#rate = mix(speed, 1, this.#speed ** 2));
	}
	#play(seconds: number) {
		this.#moves(seconds);
		this.#follow();
	}
	#moves(seconds: number) {
		// Once parked, the car stays there.
		const parked = this.#outing && this.#outing.stage !== 'driving';
		const input = parked ? { gas: 0, brake: 0, steer: 0 } : this.#controls.read();
		const steps = Math.max(1, Math.ceil(seconds * 120));
		for (let k = 0; k < steps; k++) this.#move(seconds / steps, input);
		this.#windows?.step(seconds, this.#game);
	}
	#move(dt: number, input: ReturnType<Controls['read']>) {
		const game = this.#game;
		this.#time += dt;
		game.step(dt, input);
		const { car } = game;
		this.#energy.step(dt, car.kmh, car.hybrid.flow);
		if (this.#kids.group.visible) this.#talk.step(dt, game);
		this.#tracks.step(car);
		// Behind the car, but never as fast as it turns. In a slide it also looks where the car goes.
		const slides = car.speed > 3 ? Math.atan2(car.drift, car.speed) * TUNE.camera.slide : 0;
		let behind = car.heading + slides;
		let { lag } = TUNE.camera;
		const { phase, s, d, road } = game;
		// Off the road at a run's end, it looks from the road, since trees stand everywhere else.
		if ((phase === 'ending' || phase === 'over') && Math.abs(d) > 5) {
			const { x, z } = road.place(s - 2, 0);
			behind = Math.atan2(car.x - x, car.z - z);
			lag = 0.45;
		} else if (game.airbags.open.size && !this.#still) {
			// To where one sees in through the front windows: away from what hit its side, or else from the road.
			const { open } = game.airbags;
			const right = open.has('driver') ? d > 0 : open.has('side');
			behind = car.heading + TUNE.airbags.around * (right ? 1 : -1);
			lag = 0.55;
		}
		const off = behind - this.#swing;
		this.#swing +=
			Math.atan2(Math.sin(off), Math.cos(off)) * (1 - Math.exp(-dt / this.#rate / lag));
		const { leans, takes, slope } = TUNE.seat;
		const after = (seconds: number) => 1 - Math.exp(-dt / this.#rate / seconds);
		this.#leans += (car.lean * leans - this.#leans) * after(takes);
		this.#slope += (this.#tilt - car.lean - this.#slope) * after(slope);
		// Three blinks, as for changing lanes.
		if (this.#signal && this.#time - this.#signal.since > 3.4) this.#signal = undefined;
		if (game.time > this.#unlocks) {
			this.#unlocks = Infinity;
			if (this.#loud) this.#sound?.unlock();
		}
		if (
			this.#phase !== game.phase ||
			this.#time - this.#toldAt > 0.1 ||
			this.#sign !== `${game.posted}${this.#fast}`
		)
			this.#tell();
	}

	/** How far the car's body leans to its right, in radians, with the road below it. */
	get #tilt() {
		const [x, y, z, w] = this.#game.car.pose.turn;
		return Math.asin(clamp(2 * (x * y + z * w), -1, 1));
	}
	/** Puts the picture where the game is. */
	#show() {
		const game = this.#game;
		const { car } = game;
		const [sin, cos] = [Math.sin(car.heading), Math.cos(car.heading)];
		const ground = (ahead: number, left: number) =>
			game.height(car.x + sin * ahead + cos * left, car.z + cos * ahead - sin * left);
		const half = REAL.track / 2;
		const [fl, fr, rl, rr] = [
			ground(REAL.wheelbase, half),
			ground(REAL.wheelbase, -half),
			ground(0, half),
			ground(0, -half)
		];
		const { pose } = car;
		const middle = (fl + fr + rl + rr) / 4;
		this.#root.position.set(pose.x, pose.y, pose.z);
		this.#root.quaternion.set(...pose.turn);
		const under = this.#under;
		under.position.set(car.x - sin * REAR, middle, car.z - cos * REAR);
		under.rotation.set(
			Math.atan2(rl + rr - fl - fr, 2 * REAL.wheelbase),
			car.heading,
			Math.atan2(fl + rl - fr - rr, 4 * half),
			'YXZ'
		);
		// On its side it throws another shade, and we have none for that.
		under.visible = car.upright > 0.7;
		this.#tracks.send();
		this.#pose();
		this.#shine();
		this.#screens?.show(this.#looks, this.#time, this.#sits, this.#still);
		this.#world!.step();
		this.#things.step(this.#time, this.#lights === 'low' || this.#lights === 'high');
		this.#guide?.step(game, this.#time, this.#still);
		this.#kids.step(this.#time, car, this.#talk.line?.who, this.#still);
		this.#aim(middle);
		this.#forest.step(this.#root.position, this.#camera.getWorldDirection(to));
	}
	/** What the car's own displays have to say. */
	readonly #looks = () => {
		const { car, trip, eco, distance } = this.#game;
		const { flow, charge } = car.hybrid;
		const { liters } = this.#odometer;
		const left = REAL.tank - (liters % (REAL.tank - 5));
		return {
			page: this.#page,
			state: this.#energy.state,
			engine: this.#energy.engine,
			power: /^(braking|coasting-charging)$/.test(this.#energy.state)
				? this.#energy.battery
				: flow.wheels / REAL.gears,
			charge,
			average: trip.average,
			now: trip.now,
			line: this.#line,
			odometer: this.#odometer.km,
			trip: distance / 1000,
			minutes: trip.minutes,
			eco: PARTS.map((part) => eco.bars(part)),
			score: eco.total,
			limit: this.#game.posted,
			lights: this.#lights !== 'off',
			speed: trip.seconds ? (trip.meters / trip.seconds) * 3.6 : 0,
			// From a usual number, until the drive has one of its own.
			range: (left / clamp(trip.average ?? 6, 3, 15)) * 100,
			kmh: car.kmh,
			backward: car.backward,
			low: car.low,
			burnt: liters,
			flat: this.#game.punctures.lamp,
			airbags: this.#game.airbags.open.size > 0
		};
	};
	#pose() {
		const shown = this.#car;
		if (!shown) return;
		const { car } = this.#game;
		// Each wheel hangs on its own arm, which swings by as much as the wheel goes up. In mm per degree, from the parts list's own tables.
		const deg = 180 / Math.PI;
		const [fl, fr, rl, rr] = car.corners;
		const swing = ({ up }: Wheel, most: number) => clamp((up * 1000) / most, -14, 12);
		// The pads' way is only 0.4 mm, as in the real car.
		const [pl, pr, ql, qr] = car.discs.map(({ closed }) => 0.4 * closed);
		const turned = ({ rolled }: Wheel) => ((rolled / AROUND) * 360) % 360000;
		shown.setJoints({
			...this.#mirrors?.joints,
			'steering-wheel-turn': clamp(
				(car.wheels * deg * REAL.steeringMost) / 36.4,
				-REAL.steeringMost,
				REAL.steeringMost
			),
			'front-hub-turn': turned(fl),
			'rear-hub-turn': turned(rl),
			'rear-hub-turn@right': turned(rr),
			'front-piston-press-slide': pl,
			'front-piston-press-slide@right': pr,
			'rear-piston-press-slide': ql,
			'rear-piston-press-slide@right': qr,
			'front-lower-arm-swing': swing(fl, 6.45),
			'front-lower-arm-swing@right': swing(fr, 6.45),
			'rear-axle-arm-swing': swing(rl, 7.9),
			'rear-axle-arm-swing@right': swing(rr, 7.9),
			...this.#windows?.joints
		});
		this.#spare?.step(car);
		this.#airbags?.step(this.#game.airbags.open, this.#game.time, this.#sits);
	}
	/** Which lamps are on. It only touches them when that changes. */
	#shine() {
		const { car, phase } = this.#game;
		const stops =
			car.brakes || phase === 'ready' || phase === 'over' || (car.speed === 0 && !car.backward);
		const blinks =
			phase === 'ending' || phase === 'over'
				? this.#time % 0.75 < 0.4
				: (this.#time - (this.#signal?.since ?? 0)) % 0.75 < 0.4;
		const side = phase === 'ending' || phase === 'over' ? 'both' : this.#signal?.side;
		const lights = this.#lights;
		const now = `${lights}|${stops}|${car.backward}|${side}|${side && blinks}`;
		if (now === this.#lit || !this.#car) return;
		if (side && this.#loud) this.#sound?.tick(blinks);
		this.#lit = now;
		const shown = this.#car;
		const beams = lights === 'low' || lights === 'high';
		const { beam: low, high } = TUNE.light;
		this.#lamp.intensity = beams ? (lights === 'high' ? high : low) : lights === 'off' ? 0 : 25;
		this.#lamp.distance = lights === 'high' ? 260 : 130;
		this.#lamp.map = this.#beams[lights === 'high' ? 'high' : 'low'];
		const bright = lights === 'high' ? 4.6 : 3.2;
		shown.shine(
			both('headlamp-projector'),
			beams ? new Color(bright, bright, bright * 1.08) : dark
		);
		shown.shine(
			both('headlamp-light-guide'),
			lights === 'off' ? dark : beams ? new Color(3.2, 3.3, 3.5) : new Color(2, 2.05, 2.15)
		);
		// They shine by day, without other lights. With them, they stay on, but weaker.
		shown.shine(
			both('daytime-lamp'),
			lights === 'off' ? new Color(2.8, 2.85, 3) : new Color(1.6, 1.65, 1.75)
		);
		shown.shine(
			both('tail-lamp-red-cover'),
			stops ? new Color(3.4, 1.15, 1.1) : lights === 'off' ? dark : new Color(1.5, 1.03, 1.02)
		);
		shown.shine(['high-stop-lamp'], stops ? new Color(3, 1.1, 1.08) : dark);
		shown.shine(['reversing-lamp'], car.backward ? new Color(3, 3, 3) : dark);
		const set = (which: Glow, on: boolean) =>
			this.#glows[which].forEach((one) => (one.visible = on));
		set('stop', stops);
		set('tail', !stops && lights !== 'off');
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
		if (this.#wrecked && !this.#toured) this.#tour();
		this.#sits = this.#inside && car.upright > 0.6 && this.#look.mode !== 'tour';
		const { far, high, at, view, wider } = TUNE.camera;
		const camera = this.#camera;
		const fast = car.kmh / REAL.topKmh;
		const narrow = this.#size.width < this.#size.height;
		this.#high += (ground - this.#high) * 0.2;
		const flat = Math.max(...car.corners.map(({ air }) => 1 - air)) ** 2;
		const shakes = this.#still
			? 0
			: TUNE.shake * Math.max(under.snow, flat * 0.4) * Math.min(car.kmh / 25, 1);
		const [shakeX, shakeY] = [
			Math.sin(this.#time * 47) * shakes,
			Math.sin(this.#time * 61 + 1) * shakes
		];
		// Once the car tips, one watches from outside.
		this.#look.sits = this.#sits;
		this.#look.tall = this.#size.height;
		if (this.#sits && this.#car) {
			this.#car.group.updateWorldMatrix(true, false);
			const deg = Math.PI / 180;
			const { aspect } = camera;
			const wide = Math.tan(SEES.side * deg);
			const fits = (Math.tan((SEES.most / 2) * deg) * aspect) / wide;
			const eyes = EYES.z - SEES.back * clamp((1 - fits) / 0.4, 0, 1);
			camera.position.copy(EYES).setZ(eyes).applyMatrix4(this.#car.group.matrixWorld);
			camera.position.y += shakeY * 0.6;
			camera.up.set(0, 1, 0).transformDirection(this.#car.group.matrixWorld);
			camera.fov = clamp((2 * Math.atan(wide / aspect)) / deg, SEES.least, SEES.most);
			// Straight ahead, always the same way in the car: upright, that has the left mirror in the picture, and half of the inner one. Eyes that went with the wheels made the whole view swing with each touch of the steering.
			const look = to.set(EYES.x, EYES.y - 0.6, eyes + 12);
			camera.lookAt(look.applyMatrix4(this.#car.group.matrixWorld));
			camera.rotateZ(this.#tilt - this.#slope - this.#leans);
			camera.near = 0.08;
			this.#look.seat(camera, this.#passed);
		} else {
			// After a hit it goes up and back a bit, to see where the car lies.
			const ends = this.#game.phase === 'ending' || this.#game.phase === 'over';
			this.#away += (Number(ends) - this.#away) * 0.05;
			// With airbags open it stays close, to look in.
			const closer = this.#game.airbags.open.size && !this.#still ? this.#away : 0;
			const back =
				far * (narrow ? 1.25 : 1) + fast * 0.8 + this.#away * 1.8 - closer * TUNE.airbags.closer;
			const [sin, cos] = [Math.sin(this.#swing), Math.cos(this.#swing)];
			// Around the car's middle, not its rear axle.
			const [x, z] = [this.#root.position.x, this.#root.position.z];
			camera.up.set(0, 1, 0);
			camera.position.set(
				x - sin * back + shakeX,
				this.#high + high + this.#away * 1.3 - closer * 2.1 + shakeY,
				z - cos * back
			);
			const { x: cx, z: cz } = camera.position;
			camera.position.y = Math.max(camera.position.y, this.#game.height(cx, cz) + 0.9);
			const ahead = at.ahead * (1 - this.#away);
			camera.lookAt(x + sin * ahead, this.#high + at.high + this.#away * 0.5, z + cos * ahead);
			camera.fov = mix(view, view + wider, fast) + (narrow ? 14 : 0);
			camera.near = 0.4;
			this.#visitTire(camera);
			this.#look.step(camera, this.#passed, this.#room);
		}
		// Eyes get used to the dark in there.
		this.#renderer.toneMappingExposure = mix(1.15, 1.7, this.#sits ? 1 : this.#look.near);
		if (this.#car) {
			this.#car.group.updateWorldMatrix(true, false);
			this.#cabin.follow(this.#car.group);
		}
		camera.updateProjectionMatrix();
	}
	/** The run is over because the car hit something or tipped over, and all rests. */
	get #wrecked() {
		return this.#game.phase === 'over' && this.#game.hits.length > 0 && !!this.#car;
	}
	/** What the camera has to keep off. */
	get #room(): Room {
		const { pose } = this.#game.car;
		/** Only for who asks: in the usual view, nobody does. */
		const what = () => {
			const now = performance.now();
			// Others drive on.
			if (this.#around?.game !== this.#game || now > this.#around.until)
				this.#around = { what: new Around(this.#game), game: this.#game, until: now + 400 };
			return this.#around.what;
		};
		const origin: V = [pose.x, pose.y, pose.z];
		const up = axes(pose.turn)[1];
		return {
			middle: plus(origin, up, 0.75),
			turn: pose.turn,
			origin,
			ground: (u, v) => what().ground(u, v),
			at: (place) => what().at(place),
			between: (from, to, skip) => what().between(from, to, skip)
		};
	}
	get #wreck(): Wreck {
		const { car, hits, airbags } = this.#game;
		const { open } = airbags;
		const { width, height: tall } = this.#size;
		return {
			room: this.#room,
			heading: car.heading,
			hit: hits.reduce((a, b) => (b.change > a.change ? b : a)),
			bags: open.has('driver')
				? 'front'
				: open.has('side')
					? 'left'
					: open.has('side-right')
						? 'right'
						: undefined,
			aspect: width / tall,
			// The menu and the buttons are above it.
			free: clamp(1 - (this.#look.covers + 90) / tall, 0.3, 1)
		};
	}
	/** Goes around the wreck, from wherever the camera is. */
	#tour() {
		this.#toured = true;
		// From the driver's seat, the way out would lead through the roof.
		if (this.#inside) this.#fade();
		this.#look.show(this.#wreck, this.#inside);
	}
	/** Beside a car that stands with a flat tire, and with its new one, it goes to look at that. */
	#visitTire(camera: PerspectiveCamera) {
		const { car, phase, punctures, road } = this.#game;
		const { tire } = punctures;
		const looks =
			tire &&
			phase === 'driving' &&
			car.pace < 0.3 &&
			(tire.doing === 'spare' || punctures.changing || car.corners[tire.wheel].air < 0.4);
		this.#visit = toward(this.#visit, looks ? 1 : 0, looks ? 0.012 : 0.03);
		if (!tire || !this.#visit) return;
		const { out, high, along } = TUNE.camera.visit;
		const { x, y, z } = car.corners[tire.wheel];
		const side = tire.wheel % 2 ? -1 : 1;
		// From the car's end, so that one sees its corner too.
		const way = tire.wheel < 2 ? along : -along;
		const [sin, cos] = [Math.sin(car.heading), Math.cos(car.heading)];
		const [px, pz] = [x + cos * side * out + sin * way, z - sin * side * out + cos * way];
		const near = smooth(0, 1, this.#visit);
		to.set(px, Math.max(y + high, height(road, px, pz) + 0.45), pz);
		const was = camera.quaternion.clone();
		camera.position.lerp(to, near);
		const { position } = camera;
		position.y = Math.max(position.y, height(road, position.x, position.z) + 0.45);
		camera.lookAt(x, y + 0.42, z);
		camera.quaternion.copy(was.slerp(camera.quaternion, near));
		camera.fov = mix(camera.fov, 46, near);
	}
	/** The offended hedgehog from close by, or the kids, over a corner of the picture. */
	#closeUp() {
		const box = this.#frameOf?.getBoundingClientRect();
		if (!box?.width) return;
		const one = this.#game.punctures.offended;
		const { car, road } = this.#game;
		const camera = this.#close;
		camera.aspect = box.width / box.height;
		// All that's behind it is snow and sky. Leaving the woods out makes it cheap.
		const others: Object3D[] = [this.#forest.group, this.#snow.mesh];
		if (one) {
			camera.fov = 30;
			// On the car's side of it, since that's where it looks.
			const [dx, dz] = [car.x - one.x, car.z - one.z];
			const far = Math.hypot(dx, dz) || 1;
			const [x, z] = [one.x + (dx / far) * 0.9, one.z + (dz / far) * 0.9];
			const high = height(road, one.x, one.z, one);
			camera.up.set(0, 1, 0);
			camera.position.set(x, Math.max(high + 0.3, height(road, x, z) + 0.16), z);
			camera.lookAt(one.x, high + 0.1, one.z);
			others.push(this.#root);
		} else if (this.#kids.group.visible && this.#car) {
			// From between the front seats' headrests.
			const { matrixWorld } = this.#car.group;
			camera.fov = 62;
			camera.up.set(0, 1, 0).transformDirection(matrixWorld);
			camera.position.set(0, 1.27, -0.02).applyMatrix4(matrixWorld);
			camera.lookAt(to.set(0, 0.98, -0.95).applyMatrix4(matrixWorld));
		} else return;
		camera.updateProjectionMatrix();
		camera.updateMatrixWorld();
		const renderer = this.#renderer;
		const canvas = renderer.domElement.getBoundingClientRect();
		const exposure = renderer.toneMappingExposure;
		renderer.toneMappingExposure = one ? 1.9 : 2.6;
		if (!one) this.#choose(camera, box.height * renderer.getPixelRatio());
		const shown = others.map(({ visible }) => visible);
		for (const each of others) each.visible = false;
		this.#sky.mesh.position.copy(camera.position);
		this.#inset(box, canvas, () => renderer.render(this.#scene, camera));
		others.forEach((each, k) => (each.visible = shown[k]));
		renderer.toneMappingExposure = exposure;
	}
	/** Draws only into that part of the page. */
	#inset(box: DOMRect, canvas: DOMRect, draw: () => void) {
		const renderer = this.#renderer;
		const place = [
			box.left - canvas.left,
			canvas.bottom - box.bottom,
			box.width,
			box.height
		] as const;
		renderer.setViewport(...place);
		renderer.setScissor(...place);
		renderer.setScissorTest(true);
		draw();
		renderer.setScissorTest(false);
		renderer.setViewport(0, 0, this.#size.width, this.#size.height);
	}
	/** What the reversing camera sees, over the view from behind the car. */
	#backing() {
		const box = this.#reverseOf?.getBoundingClientRect();
		const reverse = this.#reverse;
		if (!box?.width || !reverse?.shown || this.#sits) return;
		const renderer = this.#renderer;
		const { width, height: tall } = box;
		this.#inset(box, renderer.domElement.getBoundingClientRect(), () =>
			reverse.over(renderer, width, tall, 14)
		);
	}
	/** What turns inside. */
	#insides() {
		const box = this.#machineOf?.getBoundingClientRect();
		const machine = this.#machine;
		if (!box?.width || !machine) return;
		const renderer = this.#renderer;
		const exposure = renderer.toneMappingExposure;
		renderer.toneMappingExposure = 1;
		machine.step(this.#game.car);
		this.#inset(box, renderer.domElement.getBoundingClientRect(), () =>
			machine.draw(renderer, box.width, box.height)
		);
		renderer.toneMappingExposure = exposure;
	}
	/** Which of the car's shapes to draw, and how fine, for that camera. */
	#choose(camera: PerspectiveCamera, tall: number) {
		if (!this.#car) return;
		const { group } = this.#car;
		group.updateWorldMatrix(true, false);
		const seen = this.#seen;
		seen.fov = camera.fov;
		seen.projectionMatrix.copy(camera.projectionMatrix);
		seen.matrixWorldInverse.multiplyMatrices(camera.matrixWorldInverse, group.matrixWorld);
		seen.position.copy(camera.position).applyMatrix4(back.copy(group.matrixWorld).invert());
		this.#car.choose(seen, tall);
	}
	#draw() {
		const camera = this.#camera;
		camera.updateMatrixWorld();
		this.#mirrors?.step(this.#renderer, camera, this.#behind);
		const backs = this.#backs;
		if (backs !== this.#backed) {
			this.#backed = backs;
			this.#reflect();
		}
		const quick = this.#still ? 1 : this.#passed;
		this.#reverse?.step(this.#renderer, backs, this.#sits, quick, this.#backward);
		this.#sky.mesh.position.copy(camera.position);
		const tall = this.#size.height * this.#renderer.getPixelRatio();
		this.#choose(camera, tall);
		const pixels = tall / (2 * Math.tan((camera.fov * Math.PI) / 360));
		const passed = clamp(this.#time - this.#drawn, 0, 0.1);
		this.#drawn = this.#time;
		this.#snow.step(passed, camera.position, this.#sits ? 0 : this.#game.snowing, pixels);
		this.#spray.step(passed, this.#game.car, pixels);
		const { car, ground } = this.#game;
		if (this.#sound && !this.#paused) {
			this.#sound.step(car, this.#loud, this.#sits);
			this.#sound.tires(car);
			this.#sound.plow(ground.snow * Math.min(car.kmh / 40, 1));
			this.#sound.siren(this.#game.patrol.siren, this.#time);
			if (this.#windows) this.#sound.wash(...this.#windows.heard);
		}
		this.#windows?.show(this.#sits, this.#level.sharp < 0.8);
		this.#renderer.render(this.#scene, camera);
		this.#closeUp();
		this.#insides();
		this.#backing();
	}
	#backed = false;
	#drawn = 0;
	/** What a mirror shows, without what flies around the car: it's too small there. */
	#behind = (camera: PerspectiveCamera, tall: number, more: Object3D[] = []) => {
		const others = [this.#snow.mesh, this.#spray.mesh, ...more];
		const shown = others.map(({ visible }) => visible);
		for (const one of others) one.visible = false;
		this.#choose(camera, tall);
		this.#renderer.render(this.#scene, camera);
		others.forEach((one, k) => (one.visible = shown[k]));
	};
	/** What the reversing camera shows: without the car's own lamps, whose glow would shine right into it. */
	#backward = (camera: PerspectiveCamera, tall: number) =>
		this.#behind(
			camera,
			tall,
			Object.values(this.#glows)
				.flat()
				.filter((one) => one.type === 'Sprite')
		);
	/** A device that can't keep up gets fewer pixels, until it can again. */
	#keepUp(ms: number) {
		if (this.times.push(ms) > 240) this.times.shift();
		if (this.#quality === 'auto' && this.#pace.step(ms)) this.#adjust();
	}
	get #level() {
		if (this.#quality === 'high') return LEVELS[0];
		return this.#quality === 'low' ? LEVELS[LOW] : LEVELS[this.#pace.level];
	}
	/** How often the mirrors and the reversing camera get a new picture. */
	#share() {
		const { mirrors } = this.#level;
		if (this.#mirrors) this.#mirrors.every = mirrors;
		if (this.#reverse) this.#reverse.every = mirrors && Math.max(mirrors, 2);
	}
	#adjust() {
		this.#share();
		this.#reflect();
		this.#resize();
	}
	get quality() {
		return this.#quality;
	}
	/** Somebody's choice, or `auto`, which starts at the best again. */
	setQuality(quality: Quality) {
		this.#quality = quality;
		this.#pace.reset();
		this.#adjust();
	}

	// ---------------------------------------------------------------- For scripts

	/** Whether what turns inside is loaded. */
	get inside() {
		return !!this.#machine;
	}
	/** Where the trip is: `driving`, `waits` at the preschool, or `home`. */
	stage() {
		return this.#outing?.stage;
	}
	/** Who's parked at the preschool: each one's place on the map in cm, and its look. */
	lot() {
		return this.#game.things
			.filter(({ parked }) => parked)
			.map(({ box: { x, z }, look }) => `${Math.round(x * 100)}|${Math.round(z * 100)}|${look}`)
			.sort();
	}
	/** Lets the script driver drive, or gives the wheel back. `ease` is how softly it slows down. */
	auto(on: boolean, most?: number, ease?: number) {
		const pilot = new Pilot(most, ease);
		this.#controls.auto = on ? () => pilot.drive(this.#game) : undefined;
	}
	/** Drives on by that many seconds at once, and draws a few of the pictures in between. */
	run(seconds: number, input?: ReturnType<Controls['read']>) {
		for (let t = 0; t < seconds; t += 1 / 60) {
			this.#move(1 / 120, input ?? this.#controls.read());
			this.#move(1 / 120, input ?? this.#controls.read());
			this.#windows?.step(1 / 60, this.#game);
			this.#follow();
			if (Math.round(t * 60) % 12 === 0) {
				this.#passed = 0.2;
				this.#look.watch(this.#game.car.pace * 3.6, false);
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
	/** Puts one of these on the road, that far ahead of the front axle and to the left of the car's middle. Without a place, a wheel meets it soon. */
	drop(kind: SpikeKind = 'hedgehog', ahead = 25, left = -REAL.track / 2) {
		const { s, d, punctures } = this.#game;
		punctures.add(kind, s + REAL.wheelbase + ahead, d + left);
	}
	/** Dirt on both windows at once, 0 to 1, and drops. */
	soil(film = 1, wet = 0) {
		for (const pane of Object.values(this.#windows?.wash.panes ?? {})) {
			pane.clear();
			pane.grow(film, wet, 1);
		}
		this.#tell();
	}
	/** Draws the dirt on the windows, or not, to see what it costs. */
	windowed(on: boolean) {
		if (this.#windows) this.#windows.visible = on;
	}
	/** Whether the windows and their wipers are there, and how they are. */
	get washing() {
		return this.#washing;
	}
	/** Lets one follow, that far behind and just as fast, to look at it in the mirrors. The police have their blue lights on. */
	follow(kind: 'car' | 'lorry' | 'police' = 'car', back = 18) {
		const { s, car, road } = this.#game;
		const { speed } = car;
		const own = { speed, wish: Math.max(speed, 1), trails: true, blue: kind === 'police' };
		this.#game.add(kind, s - back, -road.lane(s), own);
	}
	/** Punctures one: front left, front right, rear left, rear right. */
	puncture(wheel: number, by: SpikeKind = 'nails') {
		this.#game.punctures.puncture(wheel, by);
	}
	/** Puts the car on that spot of the road, turned by that much to its left, and moving, in m/s. For tests of slides and hits. */
	put(s: number, d: number, forward = 0, sideways = 0, turned = 0) {
		const game = this.#game;
		const { x, z, heading } = game.road.place(s, d);
		game.phase = 'driving';
		game.s = s;
		game.d = d;
		game.car.place(x, game.under(x, z).y, z, heading + turned, forward, sideways);
		game.step(1 / 120, { gas: 0, brake: 0, steer: 0 });
		game.remember();
		this.#swing = game.car.heading;
		this.#high = game.car.y;
		this.#world!.step(true);
		this.#tracks.clear();
	}
	/** Starts anew, and hits a parked truck with that side first, or tips over in the ditch. To see the airbags open, or stay in. */
	crash(side: 'front' | 'left' | 'right' | 'rear' | 'roll' = 'front', kmh = 50) {
		if (side === 'roll') {
			this.again(3);
			this.put(140, -2.5, 3, -18);
			return;
		}
		this.again(5);
		const turned = { front: 0, left: -Math.PI / 2, right: Math.PI / 2, rear: Math.PI }[side];
		const [s, d, speed] = [80, -1.9, kmh / 3.6];
		this.#game.add('truck', s + 14, d);
		this.put(
			s,
			d - Math.sin(turned) * 1.2,
			speed * Math.cos(turned),
			-speed * Math.sin(turned),
			turned
		);
	}
	/** How far from the middle one drives there. */
	laneAt(s: number) {
		return this.#game.road.lane(s);
	}
	where() {
		/** How high the wheels' middles are above the road, in mm: they stay there while the body leans. */
		const hubs = ['front-hub', 'front-hub@right', 'rear-hub', 'rear-hub@right'].map((name) => {
			const at = this.#car?.placeOf(name);
			if (!at) return;
			this.#car!.group.updateWorldMatrix(true, false);
			at.applyMatrix4(this.#car!.group.matrixWorld);
			return Math.round((at.y - this.#game.under(at.x, at.z).y) * 1000);
		});
		const { s, d, phase, end, distance, trip, car, things } = this.#game;
		return {
			s,
			d,
			phase,
			end,
			distance,
			uses: trip.average,
			liters: trip.liters,
			kmh: car.kmh,
			charge: car.hybrid.charge,
			lean: car.lean,
			upright: car.upright,
			drift: car.drift,
			works: car.works,
			tire: this.#game.punctures.tire,
			lamp: this.#game.punctures.lamp,
			spikes: this.#game.punctures.all.map(({ kind, doing, s: at, d: off }) => ({
				kind,
				doing,
				ahead: at - s,
				d: off
			})),
			hits: this.#game.hits,
			airbags: [...this.#game.airbags.open.keys()],
			look: this.#look.mode,
			shot: this.#look.shot,
			astray: this.#game.astray,
			guide: this.#guide?.shows(),
			dip: car.dip,
			hubs,
			snow: this.#game.snowing,
			police: this.#game.patrol.word,
			things: things.map(({ kind, s: at }) => [kind, Math.round(at - s)])
		};
	}
	/** Where the driver looks, in degrees: to the left of where the car points, and how far the horizon leans. And how far the steering has the wheels turned. */
	gaze() {
		const { car } = this.#game;
		const { x, z } = this.#camera.getWorldDirection(new Vector3());
		const off = Math.atan2(x, z) - car.heading;
		const right = new Vector3().setFromMatrixColumn(this.#camera.matrixWorld, 0);
		return {
			left: (Math.atan2(Math.sin(off), Math.cos(off)) * 180) / Math.PI,
			leans: (Math.asin(right.y) * 180) / Math.PI,
			body: (this.#tilt * 180) / Math.PI,
			wheels: (car.wheels * 180) / Math.PI
		};
	}
	/** Where the car's displays and the steering wheel are in the picture, for `pnpm smoke`: nothing of the page may lie on them. */
	spots() {
		const car = this.#car!;
		const { width, height } = this.#size;
		car.group.updateWorldMatrix(true, true);
		const rect = (corners: Vector3[]) => {
			const seen = corners.map((one) => one.project(this.#camera));
			const xs = seen.map(({ x }) => ((x + 1) / 2) * width);
			const ys = seen.map(({ y }) => ((1 - y) / 2) * height);
			return {
				left: Math.min(...xs),
				right: Math.max(...xs),
				top: Math.min(...ys),
				bottom: Math.max(...ys)
			};
		};
		// Half as wide and as high as they are, in meters. The wheel's rim is 0.19 around its middle, and leans.
		const all = {
			'dash-meter': [0.222, 0.036],
			'dash-climate-panel': [0.1, 0.03],
			'steering-wheel': [0.13, 0.12]
		};
		const mirrors = (this.#mirrors?.corners ?? []).map(({ name, corners }) => ({
			name: name as string,
			...rect(corners.map((one) => one.clone().applyMatrix4(car.group.matrixWorld)))
		}));
		const others = Object.entries(all).map(([name, [wide, high]]) => {
			const at = car.placeOf(name)?.applyMatrix4(car.group.matrixWorld);
			if (!at) return { name };
			const side = new Vector3(wide, 0, 0)
				.transformDirection(car.group.matrixWorld)
				.multiplyScalar(wide);
			const corners = [-1, 1].flatMap((u) =>
				[-1, 1].map((v) => {
					const one = at.clone().addScaledVector(side, u);
					one.y += v * high;
					return one;
				})
			);
			return { name, ...rect(corners) };
		});
		return [...others, ...mirrors];
	}
	/** What's there right now, for `scripts/soak.mjs`: none of it may grow with the time one drives. */
	counts() {
		const { memory, render, programs } = this.#renderer.info;
		let [lights, objects] = [0, 0];
		this.#scene.traverse((one) => {
			objects++;
			if ('isLight' in one) lights++;
		});
		return {
			things: this.#game.things.length,
			signs: this.#game.signs.length,
			objects,
			lights,
			programs: programs?.length ?? 0,
			textures: memory.textures,
			geometries: memory.geometries,
			calls: render.calls,
			triangles: render.triangles,
			level: this.#pace.level
		};
	}
	/** How often a mirror gets a new picture: every so many frames, or never with 0. */
	mirrored(every: number) {
		if (this.#mirrors) this.#mirrors.every = every;
		this.#reflect();
	}
	/** The same for the reversing camera. */
	reversed(every: number) {
		if (this.#reverse) this.#reverse.every = every;
		this.#reflect();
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
		this.#machine?.dispose();
		for (const one of [this.#world, this.#next, this.#route]) one?.dispose();
		this.#veil.remove();
		this.#guide?.dispose();
		this.#odometer.keep();
		this.#screens?.dispose();
		this.#spare?.dispose();
		this.#mirrors?.dispose();
		this.#reverse?.dispose();
		this.#windows?.dispose();
		this.#airbags?.dispose();
		this.#kids.dispose();
		this.#car?.dispose();
		this.#sky.dispose();
		this.#forest.dispose();
		this.#tracks.dispose();
		this.#spray.dispose();
		this.#beams.low.dispose();
		this.#beams.high.dispose();
		this.#snow.dispose();
		forget();
		this.#renderer.dispose();
		this.#renderer.forceContextLoss();
	}
}
const to = new Vector3();
const back = new Matrix4();
