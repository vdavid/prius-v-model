/**
 * What a maintenance guide does to the detailed car: it lights up parts, takes some off, makes some see-through, puts the car on stands, and
 * moves a part the way it really goes: a plug unscrews by its own thread, and a wiper's arm folds up. As `../guide.ts` for the plain car.
 */
import {
	Box3,
	ConeGeometry,
	CylinderGeometry,
	Group,
	Mesh,
	MeshBasicMaterial,
	TorusGeometry,
	Vector3,
	type Object3D,
	type PerspectiveCamera
} from 'three';
import type { Joints } from '../site/web/src/car/motion';
import type { PartName } from '../../src/guides/parts';
import type { Way } from '../../src/guides/types';
import type { Picture, Turn } from '../../src/logic/guide';
import { sideView, type View } from '../../src/car/camera';
import { about, alike } from '../../src/car/guideParts';
import { glass } from '../../src/car/hybrid';
import type { Anchor } from '../../src/car/labels';
import { inFrameOf, type Body } from './body';
import { isProp, whereIs } from './guideParts';

/** As `--warn` in `app.css`. What's lit has `--point`, from the site's own `light`. */
const wrongColor = '#ff8a70';
const pointColor = '#c3adff';
const order = { ghost: 25, glow: 40, arrow: 60 };
/** How high a raised end stands, as the props' jacks and stands need it. */
export const lifted = 0.25;
const strokeMs = 1700;
const strokes = 2;
/** The joint that moves a part along a straight line. */
const slideId = 'guide-slide';

const fixedWays: Partial<Record<Way, readonly [number, number, number]>> = {
	up: [0, 1, 0],
	down: [0, -1, 0],
	forward: [0, 0, 1],
	back: [0, 0, -1],
	left: [1, 0, 0],
	right: [-1, 0, 0]
};
const [up, toViewer] = [new Vector3(0, 1, 0), new Vector3(0, 0, 1)];

interface Part {
	name: PartName;
	nodes: string[];
	box: Box3;
	center: Vector3;
	radius: number;
	half: Vector3;
	/** The way it comes off, and how far, in the car's own directions. */
	out?: Vector3;
	joint?: [id: string, far: number];
	prop?: Object3D;
	approximate: boolean;
}

/** The nuts, the hub, and the valve are on the wheel that fills the picture, also outside of a round. */
function turnAt({ view, turn }: Picture): Turn {
	const corner = view.near?.match(/^wheel-([fr])([lr])$/);
	return corner ? { ...turn, x: corner[2] === 'r', z: corner[1] === 'r' } : turn;
}
/** All that a picture names. */
const namesIn = ({ view }: Picture): PartName[] => [
	...(view.highlight ?? []),
	...(view.show ?? []),
	...(view.ghost ?? []),
	...(view.off ?? []),
	...(view.near ? [view.near] : []),
	...(view.move ? [view.move.part] : [])
];
/** The files that a picture's parts are in. */
export function filesFor(body: Body, picture: Picture): string[] {
	const turn = turnAt(picture);
	const wanted = namesIn(picture);
	if (wanted.some((name) => alike.includes(name))) wanted.push(...alike);
	const nodes = wanted.flatMap((name) => whereIs(name, turn, body.season).nodes);
	// Under the glove box hangs the heater's box, with the filter in it.
	const files = body.filesOf(nodes.filter((name) => !isProp(name)));
	return picture.view.open?.includes('glove-box')
		? [...files, 'dashboard', 'climate-cabin']
		: files;
}

export type DetailedGuide = ReturnType<typeof createDetailedGuide>;

/** `props` has the jacks, the stands, and the jack points. */
export function createDetailedGuide(body: Body, root: Object3D, props: Object3D) {
	const { car } = body;
	const wrong = glass(wrongColor, 0.4, 0.5, 1.6);
	const glow = glass(pointColor, 0.4, 0.6, 1.6);
	const ghost = glass('#a9b8c4', 0.05, 0.5, 2);
	const arrowPaint = new MeshBasicMaterial({
		color: '#ffffff',
		depthTest: false,
		transparent: true,
		toneMapped: false
	});
	const shaft = new CylinderGeometry(0.06, 0.06, 0.66, 14).translate(0, 0.33, 0);
	const tip = new ConeGeometry(0.17, 0.36, 22).translate(0, 0.82, 0);
	const sweep = Math.PI * 1.35;
	const bow = new TorusGeometry(1, 0.06, 10, 48, sweep);
	const bowTip = new ConeGeometry(0.19, 0.42, 22);
	const owned: { dispose(): void }[] = [wrong, glow, ghost, arrowPaint, shaft, tip, bow, bowTip];

	const tools = props.children.filter(({ name }) => /^(jack-stand|floor-jack)-/.test(name));
	const axles = { front: car.placeOf('front-hub')!.z, rear: car.placeOf('rear-hub')!.z };

	let undo: (() => void)[] = [];
	const raise = { front: 0, rear: 0 };
	let named: { text: string; at: Vector3; moves: boolean; kind?: Anchor['kind'] }[] = [];
	let approximate = false;
	let off: string[] = [];
	const arrow = new Group();
	root.add(arrow);
	/** From 0, where it's fitted or nearly so, to 1, where it rests: how the joint stands, and how far the part went. */
	let push: ((share: number) => { joints: Joints; moved: Vector3 }) | undefined;
	let still: Joints = {};
	let state: { joints: Joints; moved: Vector3 } = { joints: {}, moved: new Vector3() };
	let played = 0;
	const share = () => 0.5 + 0.5 * Math.cos((played / strokeMs) * 2 * Math.PI);

	const add = (thing: Object3D, to: Object3D, drawn: number) => {
		thing.renderOrder = drawn;
		to.add(thing);
		undo.push(() => thing.removeFromParent());
	};

	function drawArrow(part: Part, way: Way, span: number) {
		const out = part.out?.clone().normalize() ?? up;
		const pointer = new Group();
		arrow.position.copy(part.center);
		const twist = way === 'loosen' || way === 'tighten';
		const [id, far] = part.joint ?? [];
		if (twist) {
			// Counterclockwise loosens, seen from the head.
			const spin = way === 'loosen' ? 1 : -1;
			const end = spin > 0 ? sweep : 0;
			const head = new Mesh(bowTip, arrowPaint);
			head.position.set(Math.cos(end), Math.sin(end), 0);
			head.rotation.z = end + (spin > 0 ? 0 : Math.PI);
			pointer.add(new Mesh(bow, arrowPaint), head);
			pointer.scale.setScalar(Math.min(span * 0.2, Math.max(part.radius * 1.3, span * 0.12)));
			arrow.quaternion.setFromUnitVectors(toViewer, axisOf(part, true));
			push = (share) => {
				pointer.rotation.z = spin * (share - 0.5) * 0.9;
				return { joints: id ? turned(part, id, far! * share) : {}, moved: new Vector3() };
			};
		} else {
			const fixed = fixedWays[way];
			const toward = fixed ? new Vector3(...fixed) : way === 'in' ? out.clone().negate() : out;
			const length = span * 0.17;
			const { x, y, z } = part.half;
			const deep = Math.abs(toward.x) * x + Math.abs(toward.y) * y + Math.abs(toward.z) * z;
			const gap = Math.min(deep, span * 0.25) + length * 0.3;
			// Going on, it comes from outside and ends at the part. Coming off, it starts there.
			const start = toward.dot(out) < 0 ? -gap - length : gap;
			pointer.add(new Mesh(shaft, arrowPaint), new Mesh(tip, arrowPaint));
			pointer.scale.setScalar(length);
			pointer.position.y = start;
			arrow.quaternion.setFromUnitVectors(up, toward);
			const middle = arrow.position.clone();
			const lifts = id && /-lift$/.test(id);
			const away = lifts || !part.out ? new Vector3() : part.out;
			// A part's own frame may be turned, and the right side's is mirrored.
			const { x: dx, y: dy, z: dz } = away;
			const frame = body.node(part.nodes[0])?.parent;
			if (away.lengthSq() && !part.prop)
				body.slide(slideId, part.nodes, inFrameOf(frame, new Vector3(dx, dy, dz).normalize()));
			const from = part.prop?.position.clone();
			// It rests off its place: there's room to see both, and which way it goes.
			push = (share) => {
				const now = 0.45 + 0.55 * share;
				const moved = away.clone().multiplyScalar(now);
				arrow.position.copy(middle).add(moved);
				if (!away.lengthSq()) pointer.position.y = start + length * 0.4 * (share - 1);
				if (part.prop && from) part.prop.position.copy(from).add(moved);
				const joints: Joints = lifts
					? { [id]: far! * now }
					: away.lengthSq() && !part.prop
						? { [slideId]: moved.length() * 1000 }
						: {};
				return { joints, moved };
			};
			if (from) undo.push(() => part.prop!.position.copy(from));
		}
		for (const piece of pointer.children) piece.renderOrder = order.arrow;
		add(pointer, arrow, order.arrow);
	}

	function clear() {
		for (const back of undo.reverse()) back();
		undo = [];
		named = [];
		off = [];
		push = undefined;
		still = {};
		state = { joints: {}, moved: new Vector3() };
		approximate = false;
		raise.front = raise.rear = 0;
		car.light(undefined);
		car.setOff([]);
		for (const tool of props.children) tool.visible = false;
	}

	function build(picture: Picture, wide: boolean): View {
		const { view } = picture;
		const turn = turnAt(picture);
		const parts = new Map<PartName, Part | undefined>();
		const find = (name: PartName): Part | undefined => {
			const where = whereIs(name, turn, body.season);
			if (isProp(name)) {
				const prop = props.getObjectByName(name);
				if (!prop) return;
				const box = new Box3().setFromObject(prop);
				return measured(name, box, {
					nodes: [],
					prop,
					approximate: !!prop.userData.approximate
				});
			}
			const nodes = where.nodes.filter((node) => body.node(node));
			const box = nodes.length ? car.boxOf(body.under(nodes)) : undefined;
			if (!box) return;
			const node = body.node(nodes[0]);
			const out = body.outOf(nodes[0]);
			const way = out && node?.parent ? toCar(node.parent, out) : undefined;
			// The model's ways are for taking the whole car apart. Here a part stays near its place.
			const size = box.getSize(new Vector3());
			way?.clampLength(0, Math.max(0.09, Math.max(...size.toArray()) * 0.6));
			return measured(name, box, {
				nodes,
				joint: where.joint,
				out: way,
				approximate: !!where.approximate
			});
		};
		const part = (name: PartName) => {
			if (!parts.has(name)) parts.set(name, find(name));
			return parts.get(name);
		};
		const partsOf = (names: PartName[] = []) => names.flatMap((name) => part(name) ?? []);

		const lit = partsOf(
			view.highlight?.filter((name) => !view.off?.includes(name) || view.move?.part === name)
		);
		const near = view.near && part(view.near);
		const moving = view.move && part(view.move.part);
		const gone = partsOf(view.off).filter((it) => !lit.includes(it));
		// Open, the hood hangs over the rear half of the bay.
		const over = view.camera === 'bay' && view.open?.includes('hood') ? (['hood'] as const) : [];
		const ghosts = partsOf([...(view.ghost ?? []), ...over]).filter((it) => !lit.includes(it));
		const plugs = lit.some(({ name }) => alike.includes(name)) ? partsOf(alike) : [];

		// The jack is under the car once it's up, so that's what lifting looks like.
		const jacks = (['front', 'rear'] as const).filter(
			(end) => view.near === `jack-point-${end}` || view.move?.part === `jack-point-${end}`
		);
		const ends = view.raised === 'all' ? ['front', 'rear'] : [view.raised];
		for (const end of ['front', 'rear'] as const)
			raise[end] = ends.includes(end) || jacks.includes(end) ? lifted : 0;
		for (const tool of tools) {
			const end = /-(front|fl|fr)$/.test(tool.name) ? 'front' : 'rear';
			tool.visible = tool.name.startsWith('floor-jack') ? jacks.includes(end) : ends.includes(end);
		}

		// Off its place, there's more to fit in.
		const straight = moving && view.move && !/en$/.test(view.move.way) ? moving : undefined;
		const pulled = !view.move && near && about[near.name].pulled ? near : undefined;
		const away = [straight, pulled].find((it) => it && it === near)?.out;
		const plugBox = new Box3();
		for (const plug of plugs) plugBox.expandByPoint(plug.center);
		const focus = plugs.length
			? { center: plugBox.getCenter(new Vector3()), radius: 0.2 }
			: near && {
					center: away ? near.center.clone().addScaledVector(away, 0.6) : near.center,
					radius: Math.max(near.radius, about[near.name].room ?? 0) + (away?.length() ?? 0) * 0.4
				};
		const from = sideView(
			view.camera,
			wide,
			focus && {
				at: focus.center.toArray(),
				radius: focus.radius,
				from: (view.near && about[view.near].from) || (plugs[0] && about[plugs[0].name].from)
			}
		);
		if (moving && view.move && !plugs.length)
			Object.assign(from, angleFor(from, moving, view.move.way));
		if (straight && !focus) from.span = [from.span[0] * 1.2, from.span[1] * 1.2];
		const span = Math.min(...from.span);

		off = gone.flatMap(({ name, nodes }) => [
			...nodes,
			// The nuts go with their wheel, unless the step is about them.
			...(/^wheel-/.test(name) && !lit.some((it) => it.name === 'wheel-nuts')
				? whereIs('wheel-nuts', cornerOf(name), body.season).nodes
				: [])
		]);
		const inTheWay = [
			...(view.near ? (about[view.near].behind ?? []).map((name) => doorNodes[name]) : []),
			...ghosts.flatMap(({ nodes }) => nodes)
		].filter(Boolean);
		for (const copy of body.copies(inTheWay, ghost)) add(copy, root, order.ghost);
		if (view.open?.includes('load-floor'))
			off.push('deck-board', 'deck-tray', 'deck-side-board-left', 'deck-side-board-right');
		if (view.camera === 'cabin') off.push(...body.tops());
		car.setOff([...off, ...inTheWay]);

		const eye = new Vector3(Math.sin(from.azimuth) * 9, 4, Math.cos(from.azimuth) * 9);
		for (const it of lit) {
			if (it.prop) {
				it.prop.visible = true;
				const shapes: Mesh[] = [];
				it.prop.traverse((one) => one instanceof Mesh && shapes.push(one));
				for (const shape of shapes) add(new Mesh(shape.geometry, glow), shape, order.glow);
			}
			// A pair has nothing in its middle, and a line should end on something.
			const box = it.prop ? it.box : (car.boxOfNearest(new Set(it.nodes), eye) ?? it.box);
			const at = box.getCenter(new Vector3());
			if (about[it.name].name) named.push({ text: about[it.name].name, at, moves: it === moving });
			if (it.approximate) approximate = true;
		}
		const names = body.under(lit.flatMap(({ nodes }) => nodes));
		car.light(names.size ? names : undefined);
		for (const it of plugs)
			if (!lit.includes(it))
				named.push({ text: about[it.name].name, at: it.center, moves: false, kind: 'other' });
		if (lit.some(({ name }) => name === 'jack-point-rear')) {
			const arms = ['look-rear-axle-arm', 'look-rear-axle-arm@right'];
			for (const copy of body.copies(arms, wrong)) add(copy, root, order.glow);
			undo.push(
				body.tint('rear-axle-beam', '#8a3a28'),
				body.tint('rear-axle-beam@right', '#8a3a28')
			);
			const box = car.boxOf(new Set(['rear-axle-beam']));
			if (box)
				named.push({
					text: 'Not here',
					at: box.getCenter(new Vector3()),
					moves: false,
					kind: 'wrong'
				});
		}
		if (pulled?.joint) still = { [pulled.joint[0]]: pulled.joint[1] };
		if (moving && view.move) drawArrow(moving, view.move.way, span);
		played = 0;
		if (push) state = push(1);

		// The camera goes up with what it looks at.
		const [x, y, z] = from.at;
		const rise =
			raise.rear + ((raise.front - raise.rear) * (z - axles.rear)) / (axles.front - axles.rear);
		return { ...from, at: [x, y + rise, z] };
	}

	clear();
	return {
		raise,
		get approximate() {
			return approximate;
		},
		/** The joints that the step itself moves. */
		joints: (): Joints => ({ ...still, ...state.joints }),
		/** Everything has to be measured on a flat car whose doors stand as in the step already. */
		set(picture: Picture | null, wide: boolean) {
			clear();
			return picture ? build(picture, wide) : undefined;
		},
		/** Puts the car on its stands. */
		stand(front: number, rear: number) {
			const angle = Math.asin((front - rear) / (axles.front - axles.rear));
			root.rotation.x = -angle;
			root.position.y = rear - Math.sin(angle) * axles.rear;
		},
		/** Moves the part and its arrow, for a few strokes and then no more. True while it does. */
		step(elapsedMs: number, resting: boolean): boolean {
			if (!push || resting || played >= strokes * strokeMs) return false;
			played = Math.min(strokes * strokeMs, played + elapsedMs);
			state = push(share());
			return true;
		},
		anchors(camera: PerspectiveCamera, width: number, height: number): Anchor[] {
			const spot = new Vector3();
			return named.map(({ text, at, moves, kind }) => {
				spot.copy(at);
				if (moves) spot.add(state.moved);
				root.localToWorld(spot).project(camera);
				return {
					text,
					kind,
					x: ((spot.x + 1) / 2) * width,
					y: ((1 - spot.y) / 2) * height,
					side: spot.x < 0 ? -1 : 1
				};
			});
		},
		dispose() {
			clear();
			for (const item of owned) item.dispose();
		}
	};
}

const doorNodes: Record<string, string> = {
	'door-fl': 'front-door-left',
	'door-fr': 'front-door-right',
	'door-rl': 'rear-door-left',
	'door-rr': 'rear-door-right'
};

const cornerOf = (name: PartName): Turn => {
	const [, end, side] = name.match(/^wheel-([fr])([lr])$/) ?? [];
	return { x: side === 'r', z: end === 'r' };
};
function measured(
	name: PartName,
	box: Box3,
	more: Pick<Part, 'nodes' | 'out' | 'joint' | 'prop' | 'approximate'>
): Part {
	const size = box.getSize(new Vector3());
	return {
		name,
		box,
		center: box.getCenter(new Vector3()),
		radius: Math.max(...size.toArray()) / 2,
		half: size.multiplyScalar(0.5),
		...more
	};
}
/** One joint for each of a set's nodes: five nuts turn by one. */
function turned({ nodes }: Part, id: string, by: number): Joints {
	const right = nodes[0]?.endsWith('@right') ? '@right' : '';
	if (id.includes('/') || nodes.length === 1) return { [id + right]: by };
	return Object.fromEntries(
		nodes.map((node) => [`${id}${right}/${node.replace(/@right$/, '')}`, by])
	);
}
/** A direction in a node's own frame, as the car sees it. */
function toCar(frame: Object3D, direction: Vector3): Vector3 {
	return direction.clone().applyMatrix4(frame.matrixWorld.clone().setPosition(0, 0, 0));
}

/** The line a part moves along, or its bolts turn around, from the head toward whoever turns it. */
function axisOf(part: Part, twist: boolean): Vector3 {
	if (twist && about[part.name].boltsInside)
		return new Vector3(-Math.sign(part.center.x) || 1, 0, 0);
	return part.out?.clone().normalize() ?? up.clone();
}
/** Along the line of sight, an arrow is a dot, and across it, a bolt's turn is a dash. Then the camera steps aside. */
function angleFor({ azimuth, elevation }: View, part: Part, way: Way): Partial<View> {
	const twist = way === 'loosen' || way === 'tighten';
	if (fixedWays[way]) return {};
	const line = axisOf(part, twist);
	const flat = Math.cos(elevation);
	const sight = new Vector3(
		Math.sin(azimuth) * flat,
		Math.sin(elevation),
		Math.cos(azimuth) * flat
	);
	const along = Math.abs(sight.dot(line));
	const degrees = Math.PI / 180;
	const side = Math.sign(azimuth) || 1;
	if (!twist && along > 0.8 && Math.abs(line.x) > 0.7)
		return { azimuth: side * (part.center.z > 0 ? 38 : 142) * degrees };
	if (twist && along < 0.5)
		return Math.abs(line.y) > 0.7
			? { elevation: Math.sign(elevation) * 48 * degrees }
			: { azimuth: (Math.sign(line.x) || side) * 58 * degrees };
	return {};
}
