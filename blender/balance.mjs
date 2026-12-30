/**
 * Does it balance? The car on its wheels, its springs at rest, and whether the tailgate and the hood hold themselves up.
 *
 *   node blender/balance.mjs            # 25 seconds, and docs/balance.md with what doesn't fit
 *
 * Weights come from weigh.mjs, places from the model, and forces from published numbers. How sure it is: docs/modeling.md, "Does it balance?".
 */
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { open } from './gltf.mjs';
import { parts } from './motions.mjs';
import { balance, believed, DATA } from './weigh-report.mjs';
import { car } from './weigh.mjs';

const G = 9.81, root = join(import.meta.dirname, '..');

/** A coil spring's stiffness in N/mm. `d` wire, `outer` diameter, `turns` that work, `shear` in N/mm². */
export const stiffness = ({ d, outer, turns, shear = 78500 }) => (shear * d ** 4) / (8 * (outer - d) ** 3 * turns);

/**
 * What a lid needs and what its struts give, at `angle` degrees from closed, around an axis along x through `hinge`. Places are [up, front] in mm, closed.
 * `up`: which way it turns to open, 1 for a tailgate (its rear end goes up), −1 for a hood. `length` of a strut now, `needs` and `gives` in Nm, both positive when they lower and lift.
 */
export function lid({ hinge, middle, kg, on, body, struts = 2, force = 555, long, stroke, rise = 0.3, up = 1 }, angle) {
	const a = (angle * Math.PI * up) / 180;
	// Around +x, what points to the rear goes up.
	const turned = ([y, z]) => { const [dy, dz] = [y - hinge[0], z - hinge[1]]; return [hinge[0] + dy * Math.cos(a) - dz * Math.sin(a), hinge[1] + dy * Math.sin(a) + dz * Math.cos(a)]; };
	const at = turned(middle), needs = (kg * G * Math.abs(at[1] - hinge[1]) * Math.sign((hinge[1] - at[1]) * up)) / 1000;
	if (!on) return { needs, at };
	const end = turned(on), length = Math.hypot(end[0] - body[0], end[1] - body[1]);
	// A strut pushes harder the deeper its rod is in, since the rod takes room from the gas.
	const push = force * (1 + (rise * Math.max(0, long - length)) / stroke);
	const way = [(end[0] - body[0]) / length, (end[1] - body[1]) / length], arm = [end[0] - hinge[0], end[1] - hinge[1]];
	return { needs, at, length, gives: (struts * push * -(arm[1] * way[0] - arm[0] * way[1]) * up) / 1000 };
}

const mm = (v) => Math.round(v), kilo = (v) => (v >= 10 ? v.toFixed(0) : v.toFixed(1));

/** The parts below these nodes: what goes along when they move. `[[assembly, node]]`. */
async function below(list) {
	const out = new Set();
	for (const [assembly, top] of list) (await open(join(root, 'assemblies', assembly, `${assembly}.glb`))).nodes.get(top).traverse((one) => one.getName() && out.add(one.getName().replace(/^look-/, '')));
	return out;
}
const node = async (assembly, name) => (await open(join(root, 'assemblies', assembly, `${assembly}.glb`))).nodes.get(name).getWorldTranslation().map((v) => v * 1000);

/** The tailgate as `lid` wants it: its weight with all that hangs on it, its hinge, and both ends of a strut. */
export async function tailgate(all) {
	const up = await below([['body', 'tailgate'], ['tailgate', 'tailgate-insides'], ['glass', 'glass-on-tailgate'], ['lamps', 'lamps-on-tailgate']]);
	const gate = balance(believed(all ?? (await car())).filter(({ name }) => up.has(name) && !/^tailgate-strut-(left|right|rod)/.test(name)));
	const hinge = await node('body', 'tailgate'), on = await node('tailgate', 'tailgate-strut-left'), body = await node('tailgate', 'tailgate-strut-rod-left');
	const { sizes: { length, stroke } } = parts().get('tailgate-strut');
	return { hinge: hinge.slice(1), middle: gate.at.slice(1), kg: gate.kg, on: on.slice(1), body: body.slice(1), long: length.value, stroke: stroke.value, gate, closed: Math.hypot(on[1] - body[1], on[2] - body[2]), wide: parts().get('tailgate-panel').motion[0].limits.max };
}

async function main() {
	const all = await car(), real = believed(all), say = [];
	const byName = (test) => real.filter(({ name }) => test(name));
	const middle = (test) => balance(byName(test));
	const list = parts(), size = (id, key) => list.get(id).sizes[key].value;
	say.push('# Does it balance?', '', 'Made by `node blender/balance.mjs`, never by hand. How sure it is: [modeling.md](modeling.md), "Does it balance?". Weights are the best guess of [weights.md](weights.md).', '');

	// ---- The car on its wheels.
	const [front, rear] = [(await node('brakes-and-wheels', 'front-hub'))[2], (await node('brakes-and-wheels', 'rear-hub'))[2]];
	const { curb: [low, high], front: [least, most] } = DATA.car, curb = (low + high) / 2, share = (least + most) / 2;
	const now = balance(real), has = (now.at[2] - rear) / (front - rear), goal = rear + share * (front - rear);
	const rest = curb - now.kg, place = (curb * goal - now.kg * now.at[2]) / rest;
	say.push('## The car on its wheels', '', `- What's modeled, ${mm(now.kg)} kg of about ${mm(curb).toLocaleString('en')}, puts **${mm(has * 100)}%** on the front wheels. The real car: ${mm(least * 100)} to ${mm(most * 100)}% (${DATA.car.source})`, `- So the missing ${mm(rest)} kg would have their middle at z = ${mm(place)} mm, ${mm((place - rear) / 10)} cm in front of the rear wheels. The bare body's middle should be there, near the middle between the wheels (z = 0). ${Math.abs(place) < 350 ? '**That fits.**' : "**That doesn't fit**: something heavy is too light, too heavy, or in the wrong place."}`, `- Middle of the weight: ${mm(now.at[1])} mm above the ground, and ${mm(Math.abs(now.at[0]))} mm to the ${now.at[0] > 0 ? 'left' : 'right'} of the car's middle.`, '');

	// ---- Springs.
	say.push('## Springs at rest', '');
	const wheel = (z) => (name) => /^(tire-|rim-|wheel-|.*brake-disc|.*caliper|.*brake-pad|.*knuckle|.*-hub|.*dust-shield|parking-brake-(shoe|plate))/.test(name) && !/steer|airbag|spoke|key|hole/.test(name) && (z > 0) === /front/.test(name);
	const pivot = await node('steering-and-suspension', 'rear-axle-arm'), seat = await node('steering-and-suspension', 'rear-spring');
	const drawn = (name) => { const { bodies } = all.find((one) => one.name === name); return [0, 1, 2].map((k) => Math.max(...bodies.map(({ high: h }) => h[k])) - Math.min(...bodies.map(({ low: l }) => l[k]))); };
	const [, y] = drawn('rear-spring');
	const lean = (await open(join(root, 'assemblies/steering-and-suspension/steering-and-suspension.glb'))).nodes.get('front-strut').getWorldRotation(), [qx, qy, qz, qw] = lean;
	const cos = Math.abs(2 * (qx * qy + qz * qw));
	const across = size('front-spring', 'outer_diameter') * Math.sqrt(1 - cos ** 2);
	for (const one of [
		{ id: 'front-spring', load: share, turns: [3.4, 4.4], why: '4.4 turns counted on photos, of which up to one lies in its seats', lever: 1 / cos, drawn: (drawn('front-spring')[1] - across) / cos, z: 1 },
		{ id: 'rear-spring', load: 1 - share, turns: [5.3, 6.3], why: '6.8 turns by Monroe, of which 0.5 to 1.5 lie in its seats', lever: (pivot[2] - rear) / (pivot[2] - seat[2]), drawn: y, z: -1 }
	]) {
		const unsprung = byName(wheel(one.z)).reduce((sum, { kg }) => sum + kg, 0) * 1.15, weight = ((curb * one.load - unsprung) / 2) * G, force = weight * one.lever;
		const rates = one.turns.map((turns) => stiffness({ d: size(one.id, 'wire_diameter'), outer: size(one.id, 'outer_diameter'), turns }));
		const free = size(one.id, 'free_length'), lengths = rates.map((k) => free - force / k).sort((a, b) => a - b), solid = one.turns[1] * size(one.id, 'wire_diameter');
		const off = one.drawn < lengths[0] ? one.drawn - lengths[0] : one.drawn > lengths[1] ? one.drawn - lengths[1] : 0;
		say.push(`- \`${one.id}\`: carries ${mm(force)} N (${mm(curb * one.load)} kg on the axle, less ${mm(unsprung)} kg that hang on the wheels, by a lever of ${one.lever.toFixed(2)}). Stiffness ${rates.map((k) => k.toFixed(1)).sort().join(' to ')} N/mm (${one.why}). So it stands **${lengths.map(mm).join(' to ')} mm** long, of ${free} free. Drawn: ${mm(one.drawn)} mm. ${off ? `**${mm(Math.abs(off))} mm too ${off > 0 ? 'long: the car would stand higher' : 'short: that length carries more than the car weighs'}**` : 'Fits'}. Its turns touch at about ${mm(solid)} mm.`);
	}
	say.push('');

	// ---- The tailgate.
	const given = await tailgate(all), { gate, closed, long, stroke, wide } = given;
	say.push('## The tailgate', '', `It weighs ${kilo(gate.kg)} kg here with glass, lining, lock, and spoiler (± 25%, since most of it are open sheets), with its middle at (${gate.at.map(mm).join(', ')}). Two struts of 555 N each, published. They push up to 30% harder when closed, as such struts do. A strut is ${mm(closed)} mm long when closed, and ${mm(long - stroke)} by its makers.`, '', 'Opened by, needs, struts give, holds up to:', '');
	const steps = [];
	for (let angle = 0; angle < wide + 5; angle += 10) { const a = Math.min(angle, wide), one = lid(given, a); steps.push({ a, ...one }); }
	const line = (one) => `- ${mm(one.a)}°: ${mm(one.needs)} Nm, ${mm(one.gives)} Nm, ${mm((gate.kg * one.gives) / one.needs)} kg${one.gives < one.needs ? '. **It falls**' : '. It rises'}`;
	say.push(...steps.map(line), '');
	const lift = steps.find((one) => one.gives >= one.needs), top = steps.at(-1), cold = (263 / 293) * top.gives;
	say.push(`- ${!lift ? '**It never holds itself up**' : lift.a ? `It lifts itself from about ${mm(lift.a)}° on. Below that one has to lift it, and it falls shut` : 'It lifts itself from the start, as soon as the lock lets go'}. The real one stays up by itself, too.`, `- Wide open it could weigh ${mm((gate.kg * top.gives) / top.needs)} kg, and at −10 °C ${mm((gate.kg * cold) / top.needs)} kg, since cold gas pushes less.`, `- At its lower edge, closed, ${steps[0].needs > steps[0].gives ? `a hand has to lift with ${mm(((steps[0].needs - steps[0].gives) * 1000) / (given.hinge[0] - 700))} N` : `the struts push it open with ${mm(((steps[0].gives - steps[0].needs) * 1000) / (given.hinge[0] - 700))} N, which the lock holds`}.`, '');

	// ---- The hood.
	const flap = await below([['body', 'hood']]), hood = middle((name) => flap.has(name)), axis = await node('body', 'hood');
	const edge = Math.max(...all.filter(({ name }) => name === 'hood').flatMap(({ bodies }) => bodies.map(({ high: h }) => h[2]))) - axis[2];
	const at = lid({ hinge: axis.slice(1), middle: hood.at.slice(1), kg: hood.kg, up: -1 }, 42);
	say.push('## The hood', '', `${kilo(hood.kg)} kg here. A hand at its front edge lifts ${mm((hood.kg * G * (hood.at[2] - axis[2])) / edge)} N when it's closed. At 42° it still turns down with ${mm(at.needs)} Nm, so it needs its rod, which isn't drawn. A rod that stands under it 60 cm in front of the hinge carries ${mm(at.needs / 0.6 / G)} kg.`, '');
	say.push('## Pedals', '', "No test yet: nobody publishes a pedal's force, spring, or weight for this car, and its lever (4.4) is a guess.", '');
	const text = `${say.join('\n').trimEnd()}\n`;
	writeFileSync(join(root, 'docs/balance.md'), text);
	console.log(text);
}

if (import.meta.filename === process.argv[1]) await main();
