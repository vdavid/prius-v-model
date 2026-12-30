/**
 * Solves the front suspension and steering, and the rear beam, from their pivots (points.json), in mm and degrees in the car's axes.
 *
 *   node assemblies/steering-and-suspension/linkage.mjs            # what the pivots give: caster, camber, track, and wheel angles, beside what's published
 *   node assemblies/steering-and-suspension/linkage.mjs --write    # writes the joints' couplings into parts/couplings.json
 *
 * The left front corner has two inputs: the rack's slide and the lower arm's swing. The knuckle is one rigid piece with the strut's tube.
 * It has to keep the ball joint on the arm, the strut's axis through the upper bearing, and the tie rod's length: that fixes four joints,
 * nested at the bearing: rake (around the car's width), lean (around its length), turn (around the strut), and slide (along it).
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

export const P = JSON.parse(readFileSync(join(import.meta.dirname, 'points.json'), 'utf8'));
const rad = Math.PI / 180;
export const add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k);
export const sub = (a, b) => add(a, b, -1);
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const long = (a) => Math.hypot(...a);
export const unit = (a) => a.map((v) => v / long(a));
/** `v` turned around the unit axis `u`, right-handed. */
export function turn(v, u, degrees) {
	const [c, s] = [Math.cos(degrees * rad), Math.sin(degrees * rad)];
	const [side, along] = [cross(u, v), dot(u, v) * (1 - c)];
	return v.map((value, i) => value * c + side[i] * s + u[i] * along);
}

/** The strut's axis passes inward of the two bolts that hold the knuckle. */
const between = add(P.strutBolts[0], P.strutBolts[1]).map((v) => v / 2);
export const STRUT_FOOT = [between[0] - P.strutInward, between[1], between[2]];
/** Up along the strut. */
export const STRUT = unit(sub(P.strutTop, STRUT_FOOT));
/** Along the lower arm's bushings, to the front: a positive swing lifts the wheel. */
export const ARM = unit(sub(P.armFront, P.armRear));
export const ROD = long(sub(P.rodEnd, P.rackEnd));
export const LINK = long(sub(P.linkTop, P.linkLow));

export const ballAt = (swing) => add(P.armFront, turn(sub(P.ball, P.armFront), ARM, swing));
/** Where a place on the knuckle goes, or with `way` a direction. */
export function onKnuckle([rake, lean, spin, slide], p, way = false) {
	const v = way ? turn(p, STRUT, spin) : add(turn(sub(p, P.strutTop), STRUT, spin), STRUT, slide);
	const out = turn(turn(v, [0, 0, 1], lean), [1, 0, 0], rake);
	return way ? out : add(out, P.strutTop);
}

/** Newton's way for as many unknowns as equations. */
export function solve(misses, x) {
	for (let round = 0; round < 40; round++) {
		const now = misses(x);
		if (Math.max(...now.map(Math.abs)) < 1e-10) return x;
		const rows = now.map((v) => [v]);
		x.forEach((_, j) => {
			const moved = [...x];
			moved[j] += 1e-5;
			misses(moved).forEach((v, i) => rows[i].splice(j, 0, (v - now[i]) / 1e-5));
		});
		for (let i = 0; i < x.length; i++) {
			const best = rows.slice(i).reduce((b, r, k) => (Math.abs(r[i]) > Math.abs(rows[b][i]) ? i + k : b), i);
			[rows[i], rows[best]] = [rows[best], rows[i]];
			for (let r = 0; r < rows.length; r++) if (r !== i) {
				const f = rows[r][i] / rows[i][i];
				rows[r] = rows[r].map((v, k) => v - f * rows[i][k]);
			}
		}
		x = x.map((v, i) => v - rows[i][x.length] / rows[i][i]);
	}
	throw new Error('The linkage does not close');
}

/** The left corner's joints, with the rack `rack` mm to the car's left and the arm at `swing` degrees. */
export function corner(rack, swing) {
	const ball = ballAt(swing);
	const inner = add(P.rackEnd, [rack, 0, 0]);
	const strut = solve((x) => [...sub(onKnuckle(x, P.ball), ball), long(sub(onKnuckle(x, P.rodEnd), inner)) - ROD], [0, 0, rack * -0.5, swing * 5]);
	const outer = onKnuckle(strut, P.rodEnd);
	// The rod turns around the car's height first, then around its length.
	const [a, b] = [sub(P.rodEnd, P.rackEnd), sub(outer, inner)];
	const flat = (v) => Math.atan2(v[1], Math.hypot(v[0], v[2]));
	const yaw = (v) => Math.atan2(-v[2], v[0]);
	const rod = solve(([y, z]) => { const d = sub(turn(turn(a, [0, 0, 1], z), [0, 1, 0], y), b); return [d[1], d[2]]; }, [(yaw(b) - yaw(a)) / rad, (flat(b) - flat(a)) / rad]);
	// The bar turns until its link reaches. The link hangs on the bar, so its angles count from there: around the width, then around the length.
	const hook = onKnuckle(strut, P.linkTop);
	const onBar = (p, a) => add(P.barAxis, turn(sub(p, P.barAxis), [1, 0, 0], a));
	const [bar] = solve(([a]) => [long(sub(hook, onBar(P.linkLow, a))) - LINK], [-swing * 2]);
	const up = turn(sub(hook, onBar(P.linkLow, bar)), [1, 0, 0], -bar);
	const link = solve(([x, z]) => { const d = sub(turn(turn(sub(P.linkTop, P.linkLow), [0, 0, 1], z), [1, 0, 0], x), up); return [d[0], d[2]]; }, [0, 0]);
	// A drive shaft keeps its length, so its inner end slides in its joint. It turns around the car's height, then around its length.
	const bell = onKnuckle(strut, P.shaftOuter);
	const shafts = Object.fromEntries(Object.entries(P.shaftInner).map(([side, rest]) => {
		const whole = sub(P.shaftOuter, rest);
		const [plunge] = solve(([d]) => [long(sub(bell, add(rest, [d, 0, 0]))) - long(whole)], [0]);
		const now = sub(bell, add(rest, [plunge, 0, 0]));
		const angles = solve(([y, z]) => { const d = sub(turn(turn(whole, [0, 0, 1], z), [0, 1, 0], y), now); return [d[1], d[2]]; }, [0, 0]);
		return [side, [plunge, ...angles]];
	}));
	const axle = onKnuckle(strut, [1, 0, 0], true);
	const wheel = onKnuckle(strut, P.wheel);
	return {
		strut, rod, bar, link, shafts, ball, outer, wheel, axle,
		// Toe-out and left turns are positive: how far the wheel's front points to the car's left.
		steer: Math.atan2(-axle[2], axle[0]) / rad, camber: Math.asin(axle[1]) / rad * -1 + 0, lift: wheel[1] - P.wheel[1]
	};
}

/** The rear damper for a beam that has turned by `swing`: how far it swings around its upper mount, along and across the car, and slides together. */
export const DAMPER = unit(sub(P.damperHigh, P.damperLow));
export function damper(swing) {
	const eye = add(P.beamBush, turn(sub(P.damperLow, P.beamBush), [1, 0, 0], swing));
	const [rest, now] = [sub(P.damperLow, P.damperHigh), sub(eye, P.damperHigh)];
	const [turned, lean, slide] = solve(([a, b, d]) => sub(turn(turn(add(rest, DAMPER, d), [0, 0, 1], b), [1, 0, 0], a), now), [0, 0, 0]);
	return { turned, lean, slide };
}

/** The rack's travel to each side, from the published turns and ratio: the mean wheel angle at the lock. */
export const LOCK = (P.turns * 360) / 2 / P.ratio;
export const lockRack = solve(([s]) => [(corner(-s, 0).steer - corner(s, 0).steer) / 2 - LOCK], [70])[0];
export const swingFor = (lift) => solve(([a]) => [corner(0, a).lift - lift], [lift / 6])[0];

/** The beam's turn that lifts the rear wheel by so much. */
export const beamFor = (lift) => solve(([a]) => [turn(sub(P.hubRear, P.beamBush), [1, 0, 0], a)[1] - sub(P.hubRear, P.beamBush)[1] - lift], [lift / 7])[0];
/** How far each input goes. */
export const REACH = { rack: lockRack, swing: [swingFor(P.travel.frontDown), swingFor(P.travel.frontUp)], beam: [beamFor(P.travel.rearDown), beamFor(P.travel.rearUp)] };

/** The couplings, as parts/couplings.json has them. */
export function couplings() {
	const round = (v, digits = 3) => +v.toFixed(digits) + 0;
	const steps = (from, to, n) => Array.from({ length: n }, (_, k) => round(from + ((to - from) * k) / (n - 1), 4));
	// 0 is among them, so that everything stands still at rest.
	const a = steps(-round(REACH.rack, 1), round(REACH.rack, 1), 13);
	const b = [...steps(round(REACH.swing[0], 2), 0, 4), ...steps(0, round(REACH.swing[1], 2), 5).slice(1)];
	const all = a.map((rack) => b.map((swing) => corner(rack, swing)));
	const fact = (value) => ({ value, source: 'linkage', basis: 'fitted' });
	const grid = (output, get, why) => ({ id: `${output}-by-linkage`, type: 'grid', why, inputs: ['steering-rack-slide', 'front-lower-arm-swing'], mirror: { 'steering-rack-slide': -1 }, output, points: fact({ a, b, out: all.map((row) => row.map((one) => round(get(one)))) }) });
	const shaft = (side) => [
		grid(`drive-shaft-${side}-plunge`, (o) => o.shafts[side][0], `The ${side} drive shaft keeps its length, so its inner end slides in its joint`),
		grid(`drive-shaft-${side}-swing`, (o) => o.shafts[side][1], `The ${side} drive shaft points at its outer joint`),
		grid(`drive-shaft-${side}-tilt`, (o) => o.shafts[side][2], `The ${side} drive shaft points at its outer joint`)
	];
	const beam = steps(round(REACH.beam[0], 2), 0, 4).concat(steps(0, round(REACH.beam[1], 2), 5).slice(1));
	const table = (output, get, why) => ({ id: `${output}-by-beam`, type: 'table', why, input: 'rear-axle-arm-swing', mirror: {}, output, points: fact(beam.map((swing) => [swing, round(get(damper(swing)))])) });
	const one = (id, input, output, why, value = 1, source = 'reasoning', basis = 'standard', mirror) => ({ id, type: 'linear', why, input, output, ...(mirror && { mirror }), ratio: { value, source, basis } });
	return [
		one('steering-wheel-to-rack', 'steering-wheel-turn', 'steering-rack-slide', 'The pinion moves the rack. A turn to the left, which is positive, moves it to the car’s right, because it lies behind the axle', round(-REACH.rack / (P.turns * 180), 5), 'linkage', 'fitted'),
		one('steering-wheel-to-shaft', 'steering-wheel-turn', 'intermediate-shaft-turn', 'Through the column’s lower joint. Its two joints speed it up and slow it down by a few degrees within a turn, which is left out'),
		one('steering-shaft-to-pinion', 'steering-wheel-turn', 'steering-pinion-turn', 'The lower shaft is clamped onto the pinion'),
		one('steering-rack-to-ends', 'steering-rack-slide', 'steering-rack-end-slide', 'The rack’s two ends. On the right side the same way is inward', 1, 'reasoning', 'standard', { 'steering-rack-slide': -1 }),
		grid('front-strut-rake', (o) => o.strut[0], 'The strut leans along the car, so that the ball joint stays on the arm'),
		grid('front-strut-lean', (o) => o.strut[1], 'The strut leans across the car, so that the ball joint stays on the arm'),
		grid('front-strut-turn', (o) => o.strut[2], 'The tie rod turns the knuckle, and with it the strut’s tube, the spring, and the wheel'),
		grid('front-strut-slide', (o) => o.strut[3], 'The arm pushes the knuckle up, and the tube slides along the rod'),
		grid('front-tie-rod-swing', (o) => o.rod[0], 'The tie rod points at its outer ball joint'),
		grid('front-tie-rod-tilt', (o) => o.rod[1], 'The tie rod points at its outer ball joint'),
		grid('front-stabilizer-bar-turn', (o) => o.bar, 'The strut pulls the bar along by the link. The bar twists by the difference between left and right'),
		grid('front-stabilizer-link-swing', (o) => o.link[0], 'The link points at its upper ball joint'),
		grid('front-stabilizer-link-tilt', (o) => o.link[1], 'The link points at its upper ball joint'),
		...shaft('left'), ...shaft('right'),
		...['left', 'right'].flatMap((side) => ['inner', 'spin', 'outer'].map((part) => one(`side-gear-to-drive-shaft-${side}-${part}`, `side-gear-${side}-turn`, `drive-shaft-${side}-${part}-turn`.replace('-spin-turn', '-spin'), 'Joints of constant velocity: all of the shaft turns alike', 1, 'reasoning', 'standard', { [`side-gear-${side}-turn`]: 1 }))),
		{ id: 'rear-axle-twist', type: 'mean', why: 'The beam’s middle turns by the mean of its two arms, and twists between them', inputs: ['rear-axle-arm-swing', 'rear-axle-arm-swing@right'], output: 'rear-axle-middle-turn' },
		table('rear-damper-swing', (o) => o.turned, 'The damper points at its lower bolt'),
		table('rear-damper-lean', (o) => o.lean, 'The damper points at its lower bolt'),
		table('rear-damper-slide', (o) => o.slide, 'The beam pushes the damper together')
	];
}

if (process.argv[1] === import.meta.filename && process.argv[2] === '--write') {
	const file = join(import.meta.dirname, '../../parts/couplings.json');
	const ours = new Map(couplings().map((one) => [one.id, one]));
	const list = JSON.parse(readFileSync(file, 'utf8'));
	const next = list.map((one) => { const mine = ours.get(one.id); ours.delete(one.id); return mine ?? one; }).concat([...ours.values()]);
	writeFileSync(file, JSON.stringify(next, null, 2) + '\n');
	console.log(`${couplings().length} couplings written. Lay the file out: go run ./cmd/parts fmt parts/couplings.json`);
} else if (process.argv[1] === import.meta.filename) {
	const say = (what, value, beside = '') => console.log(`${what.padEnd(34)} ${value.padStart(16)}   ${beside}`);
	const kingpin = sub(P.strutTop, P.ball);
	say('Caster', `${(Math.atan2(-kingpin[2], kingpin[1]) / rad).toFixed(1)} deg`, '6.5 published');
	say('Steering axis, inward', `${(Math.atan2(-kingpin[0], kingpin[1]) / rad).toFixed(1)} deg`, '11 to 14 is usual');
	const foot = add(P.ball, kingpin, -P.ball[1] / kingpin[1]);
	say('Scrub radius, trail', `${(P.wheel[0] - foot[0]).toFixed(0)}, ${(foot[2] - P.wheel[2]).toFixed(0)} mm`, 'wheel’s middle outside the axis on the ground, and the axis ahead of the axle');
	say('Strut, inward', `${(Math.atan2(-STRUT[0], STRUT[1]) / rad).toFixed(1)} deg`);
	say('Tie rod', `${ROD.toFixed(0)} mm`);
	const [left, right] = [corner(-lockRack, 0).steer, corner(lockRack, 0).steer];
	say('Rack to each side at the lock', `${lockRack.toFixed(1)} mm`, 'so that the mean angle is what turns and ratio say');
	say('Rack per turn of the wheel', `${((lockRack * 2) / P.turns).toFixed(1)} mm`, '40 to 50 is usual');
	say('Wheels at the lock', `${left.toFixed(1)}, ${(-right).toFixed(1)} deg`, '41 inside, 30 outside, +-3, from the turning circle');
	const middle = (corner(-1, 0).steer - corner(1, 0).steer) / 2;
	say('Ratio near the middle', `${((360 * P.turns) / (2 * lockRack) / middle).toFixed(1)}`, '16.5 published');
	const L = 2780, T = 1540;
	const ideal = Math.atan(L / (L / Math.tan(-right * rad) - T)) / rad;
	say('Inside angle for no slip', `${ideal.toFixed(1)} deg`, 'at that outside angle');
	const radius = L / Math.sin(-right * rad);
	say('Turning radius, outside wheel', `${(radius / 1000).toFixed(2)} m`, '5.5 published');
	for (const lift of [P.travel.frontDown, P.travel.frontDown / 2, 0, P.travel.frontUp / 2, P.travel.frontUp]) {
		const at = corner(0, swingFor(lift));
		const more = `bar ${at.bar.toFixed(0)} deg, shafts slide ${at.shafts.left[0].toFixed(1)} and ${at.shafts.right[0].toFixed(1)} mm`;
		console.log(`wheel ${String(lift).padStart(5)} mm: arm ${swingFor(lift).toFixed(1)} deg, strut ${at.strut[3].toFixed(1)} mm, camber ${(-Math.asin(at.axle[1]) / rad).toFixed(2)}, toe-out ${at.steer.toFixed(2)}, track ${(at.wheel[0] - P.wheel[0]).toFixed(1)} mm a side, ${more}`);
	}
}
