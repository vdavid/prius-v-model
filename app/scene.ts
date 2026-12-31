/**
 * The detailed car behind `CarView.svelte`: the same interface as the plain one (`../scene.ts`), with the car's real parts. It draws a frame only
 * when something changed. What repeats, like energy that flows, shafts that turn, and a turn signal, gets 30 frames a second or less.
 */
import {
	DirectionalLight,
	Group,
	Mesh,
	NeutralToneMapping,
	PerspectiveCamera,
	PointLight,
	Scene,
	WebGLRenderer
} from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { LayerId } from '../site/web/src/car/layers';
import type { Joints } from '../site/web/src/car/motion';
import { Pace } from '../site/web/src/car/pace';
import propsUrl from '../../model/props.glb?url';
import type { Picture } from '../../src/logic/guide';
import type { OpeningNode } from '../../src/logic/doors';
import type { Drivetrain } from '../../src/logic/drivetrain';
import { corners, type LivingCar } from '../../src/logic/living';
import { blink, frameMs, nag, wipe } from '../../src/logic/rhythm';
import {
	distance,
	ease,
	flight,
	middle,
	nearestTurn,
	turned,
	verticalFovDegrees,
	type Stand
} from '../../src/car/camera';
import type { EnergyPicture } from '../../src/car/hybrid';
import type { Anchor } from '../../src/car/labels';
import { createPeople } from '../../src/car/people';
import { createRoad } from '../../src/car/road';
import { noLife, type CarScene, type Look, type Options, type Pose } from '../../src/car/scene';
import { createGround, createStudio } from '../../src/car/studio';
import { Body } from './body';
import { createEnergy, type Energy } from './energy';
import { needed, type Need } from './files';
import { createDetailedGuide, filesFor, type DetailedGuide } from './guide';
import { createDetailedLamps } from './lamps';
import { createDetailedPlaces, seatPlaces } from './places';
import { createShafts, type Shafts } from './shafts';

/** From one step's picture to the next. */
const guideMs = 1000;
/** Real pixels per pixel of the page, at most, and the share of them that a phone gets that can't keep up. */
const sharpest = 2;
const shares = [1, 0.84, 0.7, 0.58];
/** The steering wheel turns this many times as far as the road wheels. */
const steeringRatio = 16.4;

/** The joint of each door, for its side only, and the same for its window. */
const hinges: Record<OpeningNode, string> = {
	'door-fl': 'front-door-turn/front-door-left',
	'door-fr': 'front-door-turn/front-door-right',
	'door-rl': 'rear-door-turn/rear-door-left',
	'door-rr': 'rear-door-turn/rear-door-right',
	tailgate: 'tailgate-turn',
	hood: 'hood-turn'
};
const panes = {
	fl: 'front-door-window-turn/front-door-window-left',
	fr: 'front-door-window-turn/front-door-window-right',
	rl: 'rear-door-window-turn/rear-door-window-left',
	rr: 'rear-door-window-turn/rear-door-window-right'
};
/** With the prop rod where it holds the hood. */
const rodDegrees = 70.5;

/** What comes off for a look at the seats. */
const roof =
	/^(roof|roof-molding-.*|quarter-window.*|front-pane.*|windshield|windshield-molding|windshield-stop-.*|headlining|antenna.*|visor.*|mount-visor.*|grip-.*|mount-grip.*|coat-hook.*|inner-mirror.*|look-(inner-mirror|visor|grip|coat-hook).*|map-lamp.*|look-map-lamp.*|room-lamp.*|look-room-lamp.*|(look-)?(front|middle|third)-belt-.*|front-camera.*|vanity-lamp.*|wiper-.*|cowl-louver|spoiler.*|high-stop-lamp.*|curtain.*|pillar-center-upper.*|pillar-front-(left|right|leg.*)|quarter-rail.*|windshield-camera|roof-.*)$/;
/** In the glass car, only the outermost skin is glass. What's behind it would add up to fog. */
const behindSkin = ['body-shell', 'doors', 'door-labels', 'tailgate', 'outside-fittings'];
const noLayers: ReadonlySet<LayerId> = new Set();
const notInGlass: ReadonlySet<LayerId> = new Set<LayerId>([
	'interior',
	'seats',
	'climate',
	'electrics',
	'cooling'
]);

interface Eased {
	now: number;
	goal: number;
}

export async function createDetailedScene(options: Options): Promise<CarScene> {
	const { canvas, signal } = options;
	const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true });
	const scene = new Scene();
	const camera = new PerspectiveCamera(verticalFovDegrees, 1, 0.1, 140);
	const owned: { dispose(): void }[] = [];
	let frame = 0;
	let timer = 0;
	let disposed = false;
	function dispose() {
		if (disposed) return;
		disposed = true;
		stop.abort();
		cancelAnimationFrame(frame);
		clearTimeout(timer);
		for (const item of owned) item.dispose();
		renderer.dispose();
		// Only a handful of live contexts are allowed, and a removed canvas keeps its own until it's collected.
		renderer.forceContextLoss();
	}
	const stop = new AbortController();
	signal.addEventListener('abort', () => stop.abort(), { once: true });

	try {
		renderer.toneMapping = NeutralToneMapping;
		renderer.localClippingEnabled = true;
		const studio = createStudio(renderer);
		owned.push(studio);
		scene.environment = studio.texture;
		const key = new DirectionalLight('#ffffff', 1.2);
		key.position.set(3, 6, 4);
		scene.add(key);
		/** The car with all that's in it. It goes up on its stands. */
		const root = new Group();
		scene.add(root);
		const ground = createGround();
		owned.push(...ground.owned);
		scene.add(...ground.meshes);
		const road = createRoad();
		owned.push(road);
		scene.add(road.group);
		// A lamp in the hand of whoever looks into the bay or under the car. Always there, since a light that comes and goes would rebuild every material.
		const torch = new DirectionalLight('#ffffff', 0);
		scene.add(torch, torch.target);

		// The light on the floor is there at once, and the car in it a moment later.
		renderer.setPixelRatio(Math.min(devicePixelRatio, sharpest));
		renderer.setSize(options.width || 1, options.height || 1, false);
		camera.aspect = (options.width || 1) / (options.height || 1);
		camera.updateProjectionMatrix();
		const first = distance(options.view, options.width || 1, options.height || 1);
		const { azimuth, elevation, at: seen = middle } = options.view;
		camera.position.set(
			seen[0] + Math.sin(azimuth) * Math.cos(elevation) * first,
			seen[1] + Math.sin(elevation) * first,
			seen[2] + Math.cos(azimuth) * Math.cos(elevation) * first
		);
		camera.lookAt(seen[0], seen[1], seen[2]);
		renderer.render(scene, camera);

		const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
		const [body, props] = await Promise.all([
			Body.open(stop.signal),
			fetch(propsUrl, { signal })
				.then((response) => response.arrayBuffer())
				.then((data) => loader.parseAsync(data, ''))
		]);
		signal.throwIfAborted();
		owned.push(body);
		const { car } = body;
		// For the console of the dev server, and for measuring.
		if (import.meta.env.DEV) Object.assign(window, { body, renderer, camera, scene, root });
		root.add(car.group);
		const figure = props.scene.getObjectByName('person');
		const people = figure instanceof Mesh ? createPeople(figure, seatPlaces) : undefined;
		if (people) {
			owned.push(people);
			root.add(people.group);
		}
		root.add(props.scene);

		// All of these are made once the shell has come, since they measure it.
		let lamps: ReturnType<typeof createDetailedLamps> | undefined;
		let placesOf: ReturnType<typeof createDetailedPlaces> | undefined;
		let guide: DetailedGuide | undefined;
		// And these two only when their screen opens.
		let shafts: Shafts | undefined;
		let energy: Energy | undefined;
		let cabinLight: PointLight | undefined;

		let pose: Pose = options.pose ?? 'car';
		let look: Look = 'painted';
		let alone = false;
		let picture: EnergyPicture = { flows: {}, lit: {}, kw: 0 };
		let drivetrain: Drivetrain | undefined;
		let guiding: Picture | null = null;
		let guideWide = false;
		let resting = false;
		let still = false;
		let floor: string | undefined;
		let life = noLife;
		let calm = false;
		const since = { turn: 0, nag: 0, wipe: 0 };
		let nagging: string[] = [];

		const eased = {
			steering: { now: 0, goal: 0 },
			cabin: { now: 0, goal: 0 },
			glove: { now: 0, goal: 0 },
			second: { now: 0, goal: 0 },
			front: { now: 0, goal: 0 },
			rear: { now: 0, goal: 0 }
		} satisfies Record<string, Eased>;
		const doors = new Map<OpeningNode, Eased>(
			(Object.keys(hinges) as OpeningNode[]).map((name) => [name, { now: 0, goal: 0 }])
		);
		const windows = new Map(corners.map((corner) => [corner, { now: 0, goal: 0 } as Eased]));
		const wipers = { front: 0, rear: 0 };
		const moving = (): Eased[] => [...Object.values(eased), ...doors.values(), ...windows.values()];

		let view = options.view;
		let goal = options.view;
		let at = [...(options.view.at ?? middle)];
		let away = distance(options.view, options.width || 1, options.height || 1);
		let flying: { from: Stand; since: number; ms: number } | undefined;
		let roadGoal = 0;
		let visible = true;
		let size = { width: options.width || 1, height: options.height || 1 };
		let last = 0;
		/** What the last frame waited for on purpose. Only what's beyond that says that the phone is slow. */
		let waited = 0;
		let moved = true;
		let ready = false;
		const pace = new Pace(shares.length - 1);

		// ------------------------------------------------------------ How it stands

		let posed = '';
		/** Every joint that isn't at rest. The couplings move all that hangs on them. */
		function joints(): Joints {
			const out: Joints = {};
			const set = (id: string, value: number) => {
				if (value) out[id] = value;
			};
			for (const [name, { now }] of doors)
				set(hinges[name], now * body.most(hinges[name].split('/')[0]));
			const hood = doors.get('hood')!.now;
			set('hood-prop-rod-turn', rodDegrees * hood);
			for (const [corner, { now }] of windows)
				set(panes[corner], now * body.most(panes[corner].split('/')[0]));
			set('steering-wheel-turn', eased.steering.now * steeringRatio);
			set('wiper-crank-turn', wipers.front);
			set('rear-wiper-turn', wipers.rear * body.most('rear-wiper-turn'));
			set('glove-door-lower-open', eased.glove.now * body.most('glove-door-lower-open'));
			// The third row lies in the floor, and only stands up to show who could sit there.
			const third = 1 - eased.cabin.now;
			for (const side of ['left', 'right']) {
				set(`third-seat-${side}-fold`, third * body.most(`third-seat-${side}-fold`));
				const second = eased.second.now;
				set(`middle-seat-${side}-fold`, second * body.most(`middle-seat-${side}-fold`));
			}
			set('middle-seat-center-fold', eased.second.now * body.most('middle-seat-center-fold'));
			if (shafts && look === 'glass') Object.assign(out, shafts.joints());
			if (guiding && guide) Object.assign(out, guide.joints());
			return out;
		}
		function stand() {
			const now = joints();
			const key = JSON.stringify(now);
			if (key !== posed) {
				posed = key;
				body.pose(now);
				lamps?.follow();
			}
			guide?.stand(eased.front.now, eased.rear.now);
			root.updateMatrixWorld();
		}

		let dressed = '';
		/** What shows, and how. Only touched when that changes, since it goes over thousands of shapes. */
		function dress(force = false) {
			const glassy = look === 'glass';
			const open = eased.cabin.goal === 1;
			const key = `${glassy}|${alone}|${open}|${body.files.size}`;
			if (key === dressed && !force) return;
			dressed = key;
			car.setThrough(glassy && !alone);
			body.hide(glassy && !alone ? notInGlass : noLayers);
			car.setOnly(alone && glassy && shafts ? shafts.all : undefined);
			const gone = new Set<string>();
			if (open) for (const name of car.names()) if (roof.test(name)) gone.add(name);
			if (glassy && !alone) {
				for (const name of body.nodesOf(...behindSkin)) gone.add(name);
			}
			car.setGone(gone);
			// A guide has its own idea of what's off.
			if (!guiding) car.setOff(open ? body.tops() : glassy && !alone ? (energy?.covers ?? []) : []);
			for (const mesh of ground.meshes) mesh.visible = !(alone && glassy);
			if (energy) energy.group.visible = glassy && !alone;
			if (people) people.group.visible = !glassy;
			if (!guiding) scene.environmentIntensity = glassy ? (alone ? 0.75 : 1.25) : 1;
			key_(glassy && alone);
		}
		const key_ = (machine: boolean) => {
			key.intensity = machine ? 2.4 : 1.2;
			key.position.set(machine ? 1.5 : 3, machine ? 3 : 6, 4);
		};

		// ------------------------------------------------------------ What gets loaded

		const need = (): Need => ({
			pose,
			alone,
			hood: doors.get('hood')!.goal > 0,
			files: guiding ? filesFor(body, guiding) : undefined,
			camera: guiding?.view.camera
		});
		function arrived() {
			if (disposed) return;
			if (!lamps && body.files.has('lamps')) {
				// Measured on a closed car.
				body.pose({});
				posed = '';
				lamps = createDetailedLamps(body);
				placesOf = createDetailedPlaces(body);
				guide = createDetailedGuide(body, root, props.scene);
				owned.push(lamps, guide);
				root.add(lamps.group);
				scene.add(lamps.floor);
				blank();
			}
			if (!shafts && pose === 'energy' && body.files.has('transaxle')) shafts = createShafts(body);
			if (
				!energy &&
				pose === 'energy' &&
				['fuel', 'hybrid-battery', 'inverter'].every((name) => body.files.has(name))
			) {
				energy = createEnergy(body);
				owned.push(energy);
				root.add(energy.group);
				energy.set(picture, true);
			}
			shafts?.set(drivetrain);
			dress(true);
			moved = true;
		}
		/** In the dev server the plates stay empty unless asked, so no screenshot has them. */
		function blank() {
			if (options.plate || !import.meta.env.DEV) return;
			for (const name of ['license-plate', 'plate-holder-cabonline']) {
				const material = car.labelOf(name);
				if (!material) continue;
				// The letters are stamped, so they show in the light too.
				material.map = material.normalMap = material.roughnessMap = material.metalnessMap = null;
				material.color.set(name === 'license-plate' ? '#c9ccd0' : '#101112');
				material.needsUpdate = true;
			}
		}
		let asked = '';
		/** Gets what the picture needs. The promise is for what has to be there before it shows. */
		function fetchFor(): Promise<void> {
			const now = need();
			const key = JSON.stringify(now);
			const { first, then } = needed(now, body.season);
			const all = [...first, ...then];
			if (key === asked && body.has(all)) return Promise.resolve();
			asked = key;
			const waits = body.need(first, step);
			const rest = body.need(then, step, () => key === asked);
			rest.catch(() => {});
			return waits;
			function step() {
				arrived();
				if (ready) invalidate();
			}
		}
		const failed = (error: unknown) => {
			if (!stop.signal.aborted) console.error(error);
		};

		// ------------------------------------------------------------ Frames

		const beat = (now: number): number => {
			const painted = look === 'painted';
			const runs = painted && !calm;
			let wait = Infinity;
			const play = <T extends { next: number }>(rhythm: (ms: number) => T, start: number): T => {
				const one = rhythm(options.hold === undefined ? now - start : options.hold * 1000);
				wait = Math.min(wait, one.next);
				return one;
			};
			const signals = life.turn !== 'off';
			lamps?.set(life, signals ? (runs ? play(blink, since.turn).level : 1) : 0, painted);
			const wiping = runs && eased.cabin.goal === 0;
			// The crank goes around, and the arms go there and back.
			if (life.wipers.front && wiping) wipers.front = play(wipe, since.wipe).angle * 180;
			if (life.wipers.rear && wiping) wipers.rear = play(wipe, since.wipe).angle;
			people?.set(life.seats, nagging.length && runs ? play(nag, since.nag).worn : 0);
			const lit = !!life.lamps.cabin && painted && eased.cabin.goal === 1;
			if (lit && !cabinLight) {
				cabinLight = new PointLight('#ffd2a0', 2.6, 3.2, 1.6);
				cabinLight.position.set(0, 1.42, -0.35);
				root.add(cabinLight);
			}
			if (cabinLight) cabinLight.intensity = lit ? 2.6 : 0;
			return options.hold === undefined ? wait : Infinity;
		};
		const step = (elapsed: number, now: number): boolean => {
			let more = false;
			const next = (from: number, to: number) => {
				const value = ease(from, to, elapsed);
				if (value !== to) more = true;
				return value;
			};
			const there = {
				azimuth: goal.azimuth,
				elevation: goal.elevation,
				away: distance(goal, size.width, size.height),
				at: goal.at ?? middle
			};
			if (flying) {
				const t = Math.min(1, (now - flying.since) / flying.ms);
				const stand = flight(flying.from, there, t);
				view = { azimuth: stand.azimuth, elevation: stand.elevation, zoom: goal.zoom };
				away = stand.away;
				at = [...stand.at];
				if (t === 1) flying = undefined;
			} else {
				view = {
					azimuth: next(view.azimuth, there.azimuth),
					elevation: next(view.elevation, there.elevation),
					zoom: goal.zoom
				};
				away = next(away, there.away);
				at = at.map((value, axis) => next(value, there.at[axis]));
			}
			for (const one of moving()) one.now = next(one.now, one.goal);
			if (!life.wipers.front || calm) wipers.front = next(wipers.front / 180, 0) * 180;
			if (!life.wipers.rear || calm) wipers.rear = next(wipers.rear, 0);
			return more;
		};
		const draw = (now: number) => {
			cancelAnimationFrame(frame);
			clearTimeout(timer);
			frame = timer = 0;
			if (!ready) return;
			const passed = last ? now - last : 0;
			if (passed && pace.step(Math.max(1, passed - waited))) resize();
			const elapsed = last ? Math.min(passed, 50) : 16;
			const easing = step(elapsed, now);
			const glassy = look === 'glass';
			const gliding =
				road.step(glassy ? 0 : roadGoal, elapsed) ||
				!!flying ||
				// The arrow starts once the camera is there.
				(!!guiding && !!guide?.step(elapsed, resting || options.hold !== undefined));
			const fading = glassy && !alone && !!energy && !still && energy.step(elapsed);
			const flowing = glassy && !alone && !!energy && !still && energy.flowing();
			const turning = glassy && !!shafts && !still && shafts.turning();
			if (shafts && glassy)
				shafts.step(Math.min(passed || 16, 100), still || options.hold !== undefined);
			last = easing || gliding || fading || flowing || turning ? now : 0;
			const beats = beat(now);
			stand();

			const flat = Math.cos(view.elevation) * away;
			camera.position.set(
				at[0] + Math.sin(view.azimuth) * flat,
				at[1] + Math.sin(view.elevation) * away,
				at[2] + Math.cos(view.azimuth) * flat
			);
			camera.lookAt(at[0], at[1], at[2]);
			camera.updateMatrixWorld();
			torch.position.copy(camera.position);
			torch.target.position.set(at[0], at[1], at[2]);
			torch.target.updateMatrixWorld();
			// On Car nothing moves for long, so the paint can mirror as exactly as it's able to. The others draw on and on.
			const fine = pose === 'car' && pace.level === 0 ? 1.5 : 1;
			body.choose(camera, root, size.height * renderer.getPixelRatio() * fine);
			renderer.render(scene, camera);
			if (easing || flying || moved) options.onmove(anchors(), !!guiding && !!guide?.approximate);
			moved = easing || !!flying;
			waited = 0;
			if (easing) invalidate();
			else {
				// Drawing on every screen refresh would drain the phone for movements nobody could tell apart.
				const steady = fading || flowing || gliding || turning;
				const wait = Math.min(beats, steady ? frameMs : Infinity);
				if (wait < Infinity) {
					waited = wait - 6;
					timer = window.setTimeout(invalidate, waited);
				}
			}
		};
		const anchors = (): Anchor[] => {
			if (look === 'glass')
				return alone
					? machineAnchors()
					: (energy?.anchors(camera, size.width, size.height, view.azimuth) ?? []);
			if (guiding) return guide?.anchors(camera, size.width, size.height) ?? [];
			return placesOf?.(camera, size.width, size.height, eased.cabin.goal === 1) ?? [];
		};
		const machineAnchors = () => shafts?.anchors(camera, size.width, size.height) ?? [];
		const invalidate = () => {
			if (!disposed && visible && ready && !frame) frame = requestAnimationFrame(draw);
		};
		const paintFloor = () => ground.paint(look === 'glass' ? '#3b454e' : floor);
		const resize = () => {
			renderer.setPixelRatio(Math.min(devicePixelRatio, sharpest) * shares[pace.level]);
			renderer.setSize(size.width, size.height, false);
		};
		const setSize = (width: number, height: number, same = false) => {
			if (disposed || width === 0 || height === 0) return;
			const scale = height / size.height;
			size = { width, height };
			resize();
			camera.aspect = width / height;
			camera.updateProjectionMatrix();
			if (same) {
				away *= scale;
				if (flying) flying.from.away *= scale;
			} else if (!flying) away = distance(goal, width, height);
			moved = true;
			// Resizing wipes the canvas, so a turned phone would blink if this waited for the next frame.
			if (visible) draw(performance.now());
		};
		const setView: CarScene['setView'] = (next, jump, ms) => {
			goal = nearestTurn(view.azimuth, next);
			// A change on the way there only moves the flight's end.
			if (jump) flying = undefined;
			else if (ms) {
				const { azimuth, elevation } = view;
				flying = { from: { azimuth, elevation, away, at }, since: performance.now(), ms };
			}
			if (jump) {
				view = goal;
				at = [...(goal.at ?? middle)];
				away = distance(goal, size.width, size.height);
				moved = true;
			}
			invalidate();
		};

		/** A guide's step, once its parts are here. The picture stays as it was until then. */
		function showGuide(first: boolean) {
			if (!guide) return;
			const { open = [], camera: side } = guiding?.view ?? {};
			const goals = (): void => {
				for (const [name, one] of doors) one.goal = open.some((it) => it === name) ? 1 : 0;
				eased.glove.goal = open.includes('glove-box') ? 1 : 0;
				eased.second.goal = open.includes('seats-row2-folded') ? 1 : 0;
				eased.cabin.goal = side === 'cabin' ? 1 : 0;
			};
			goals();
			const all = moving();
			const then = all.map(({ now }) => now);
			// It's measured as it will stand.
			for (const one of all) one.now = one.goal;
			eased.front.now = eased.rear.now = 0;
			guide.set(null, guideWide);
			stand();
			dress();
			const to = guide.set(guiding, guideWide);
			[eased.front.goal, eased.rear.goal] = [guide.raise.front, guide.raise.rear];
			// Coming and going, nobody sees the car, so it's there at once.
			if (!resting && !first && guiding) all.forEach((one, k) => (one.now = then[k]));
			else for (const one of all) one.now = one.goal;
			const under = !!side?.startsWith('under');
			torch.intensity = under ? 4 : guiding ? 2.8 : 0;
			// Black plastic in the dark shows nothing.
			scene.environmentIntensity = under ? 1.8 : guiding ? 1.5 : 1;
			if (to) setView(to, resting, guideMs);
			moved = true;
			invalidate();
		}

		setSize(size.width, size.height);
		await fetchFor();
		signal.throwIfAborted();
		ready = true;
		draw(performance.now());

		return {
			setSize,
			setVisible(next) {
				visible = next;
				if (visible) return invalidate();
				cancelAnimationFrame(frame);
				clearTimeout(timer);
				frame = timer = 0;
				last = 0;
			},
			setView,
			setPose(next) {
				if (next === pose) return;
				pose = next;
				fetchFor().then(() => {
					arrived();
					invalidate();
				}, failed);
			},
			setLook(next) {
				if (next === look) return;
				look = next;
				shafts?.paint(look !== 'glass');
				if (look !== 'glass') energy?.leave();
				else energy?.set(picture, true);
				paintFloor();
				dress(true);
				moved = true;
				invalidate();
			},
			setEnergy(next, stopped) {
				picture = next;
				still = stopped;
				energy?.set(picture, still || look !== 'glass');
				moved = true;
				if (look === 'glass') invalidate();
			},
			setDrivetrain(next, only, stopped) {
				drivetrain = next;
				still = stopped;
				shafts?.set(next);
				if (look === 'glass') shafts?.paint();
				if (only !== alone) {
					alone = only;
					fetchFor().then(() => {
						arrived();
						if (look === 'glass') shafts?.paint();
						invalidate();
					}, failed);
					dress(true);
					if (look === 'glass' && !alone) energy?.set(picture, true);
					moved = true;
				}
				if (look === 'glass') invalidate();
			},
			setFloor(color) {
				if (floor === color) return;
				floor = color;
				paintFloor();
				invalidate();
			},
			setDoors(all, jump) {
				for (const [name, one] of doors) {
					one.goal = all[name] === 'open' ? 1 : 0;
					if (jump) one.now = one.goal;
				}
				fetchFor().catch(failed);
				invalidate();
			},
			setLiving(next, jump, stopped) {
				const now = performance.now();
				const nags = Object.entries(next.seats).flatMap(([seat, { nags }]) => (nags ? seat : []));
				// Someone new without a belt starts the reminder again. One less doesn't.
				if (nags.some((seat) => !nagging.includes(seat))) since.nag = now;
				nagging = nags;
				if (life.turn === 'off') since.turn = now;
				if (!life.wipers.front && !life.wipers.rear) since.wipe = now;
				life = next satisfies LivingCar;
				calm = stopped;
				for (const [corner, one] of windows) {
					one.goal = next.windows[corner] ?? 0;
					if (jump) one.now = one.goal;
				}
				eased.steering.goal = next.steering;
				if (jump) eased.steering.now = next.steering;
				invalidate();
			},
			setCabin(open, jump) {
				eased.cabin.goal = open ? 1 : 0;
				if (jump) eased.cabin.now = eased.cabin.goal;
				dress();
				moved = true;
				invalidate();
			},
			setRoad(next, on, stopped) {
				road.set(next, stopped);
				roadGoal = on ? 1 : 0;
				if (on || road.group.visible) invalidate();
			},
			setGuide(next, wide, stopped) {
				const first = !guiding;
				if (!next && !guiding) return;
				guiding = next;
				guideWide = wide;
				resting = stopped;
				if (!next) return showGuide(true);
				fetchFor().then(() => {
					// Another step may have come meanwhile.
					if (guiding === next) showGuide(first);
				}, failed);
			},
			turn(dx, dy) {
				if (goal.fixed) return;
				flying = undefined;
				goal = turned(goal, dx, dy);
				invalidate();
			},
			dispose
		};
	} catch (error) {
		dispose();
		throw error;
	}
}
