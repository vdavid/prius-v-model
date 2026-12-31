/**
 * An exploded view of any assembly or part, with a number for each piece in the order of taking it apart:
 *
 *   node blender/explode.mjs door-mirror                      # a part and all that hangs on it, into renders/exploded/door-mirror.webp
 *   node blender/explode.mjs door-mirrors                     # an assembly of the parts list
 *   node blender/explode.mjs door-mirror --from 35,20         # looked at from there: degrees around from the car's front to its left, and up
 *   node blender/explode.mjs door-mirror --with mirror-turn-signal   # also a part from elsewhere in the list, with what hangs on it
 *   node blender/explode.mjs door-mirror --beside private/photos/a.jpg --crop 1300,1060,400,330 --flip --said 'the right one, mirrored'   # a third picture: a photo, for private/compare/exploded/
 *
 * Closed on the left, a list, and apart on the right. Of a pair, only the left one. **Numbers follow `removal.after` in the parts list**: 1 comes off first. Screws come with what
 * they hold. A piece moves along its `removal.out`, or its node's `extras.out`, as far as it takes until it hides nothing: so the picture's distances mean
 * nothing, and its directions do. A piece without either goes away from the middle.
 */
import { globSync, mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { withPage } from './browser.mjs';
import { open } from './gltf.mjs';
import { parts } from './motions.mjs';
import { scene } from './scene.mjs';
import { assembly, stills } from './stills.mjs';

const root = resolve(import.meta.dirname, '..');
const [wanted, ...rest] = process.argv.slice(2);
const flag = (name) => { const k = rest.indexOf(`--${name}`); return k < 0 ? null : (rest[k + 1] ?? ''); };
if (!wanted) throw new Error('Which part or assembly?');
const [around, up] = (flag('from') ?? '35,18').split(',').map(Number);
const all = parts();
const bare = (name) => name.replace(/^look-/, '');

// What belongs to it: the part or assembly, and all below it that has a shape.
const below = (id) => { for (let one = all.get(id); one; one = all.get(one.parent)) if (one.id === wanted || one.parent === wanted) return true; return false; };
const extra = (flag('with') ?? '').split(',').filter(Boolean);
const chosen = [...all.values()].filter((one) => one.nodes?.length && (below(one.id) || extra.includes(one.id) || extra.includes(one.parent)));
if (!chosen.length) throw new Error(`Nothing with a shape is called ${wanted}, or hangs on it`);
const leftOf = (nodes) => { const left = nodes.filter((node) => !/(^|-)right(-|$)/.test(node)); return left.length ? left : nodes; };

// The file that has most of its nodes.
let best = null;
for (const name of readdirSync(join(root, 'assemblies'))) {
	const glb = globSync('*.glb', { cwd: join(root, 'assemblies', name) })[0];
	if (!glb || name === 'hardware' || name === 'details') continue;
	const { nodes } = await open(join(root, 'assemblies', name, glb));
	const has = chosen.filter((one) => one.nodes.some((node) => nodes.has(node))).length;
	if (has > (best?.has ?? 0)) best = { name, has, nodes };
}
const { name: file, nodes } = best;
const pieces = chosen.flatMap((part) => leftOf(part.nodes).filter((node) => nodes.has(node)).map((node) => ({ part, node })));
const own = new Map(pieces.map((one) => [one.node, one]));

// Where each piece is: its own meshes, without what hangs on it.
const drawn = (await scene([file], { bolts: true })).parts();
const aboveOf = (name) => { for (let node = nodes.get(name) ?? nodes.get(`look-${name}`); node; node = node.getParentNode()) if (own.has(bare(node.getName()))) return bare(node.getName()); return null; };
for (const { name, material, points } of drawn) {
	const one = own.get(aboveOf(name));
	if (one) ((one.points ??= []).push(points), (one.dark ??= []).push(/^(paint-(car|black)|plastic-black|rubber)/.test(material)));
}
const solid = pieces.filter((one) => one.points);

// Its number: 1 for what nothing has to come off before. What has no order of its own comes after what it's in.
const rank = new Map();
const rankOf = (id, seen = new Set()) => {
	if (rank.has(id)) return rank.get(id);
	const part = all.get(id);
	if (!part || seen.has(id)) return 0;
	seen.add(id);
	const holds = chosen.filter((one) => one.removal?.undo?.includes(id) && one.id !== wanted);
	const inside = chosen.includes(all.get(part.parent)) && part.parent !== wanted;
	const value = holds.length ? Math.min(...holds.map((one) => rankOf(one.id, seen))) : part.removal ? 1 + Math.max(0, ...(part.removal.after ?? []).filter((one) => below(one)).map((one) => rankOf(one, seen))) : inside ? rankOf(part.parent, seen) + 0.5 : 99;
	rank.set(id, value);
	return value;
};
for (const { part } of solid) rankOf(part.id);

// The camera.
const middleOf = (some) => { const low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity]; for (const points of some) for (let i = 0; i < points.length; i++) (low[i % 3] = Math.min(low[i % 3], points[i]), (high[i % 3] = Math.max(high[i % 3], points[i]))); return { middle: low.map((v, k) => (v + high[k]) / 2), long: Math.hypot(...low.map((v, k) => high[k] - v)), low, high }; };
const whole = middleOf(solid.flatMap((one) => one.points));
const [a, b] = [around, up].map((v) => (v * Math.PI) / 180);
const back = [Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)];
const right = [Math.cos(a), 0, -Math.sin(a)];
const above = [back[1] * right[2] - back[2] * right[1], back[2] * right[0] - back[0] * right[2], back[0] * right[1] - back[1] * right[0]];
const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
const flat = (p) => [dot(p, right), dot(p, above)];

// Each piece as a box on the picture, in mm. In the order from the inside out, it moves along its way until it lies on no other.
for (const one of solid) {
	const box = [Infinity, Infinity, -Infinity, -Infinity];
	for (const points of one.points) for (let i = 0; i < points.length; i += 3) {
		const [x, y] = flat([points[i], points[i + 1], points[i + 2]]);
		box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], y); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], y);
	}
	one.box = box;
	one.middle = middleOf(one.points).middle;
	const told = one.part.removal?.out?.some(Boolean) ? one.part.removal.out : nodes.get(one.node).getExtras().out;
	// In the picture's plane, since what only comes toward the eye would still hide the rest.
	const way = told?.some(Boolean) ? told : one.middle.map((v, k) => v - whole.middle[k]);
	const [x, y] = flat(way), far = Math.hypot(x, y);
	const free = [one.middle, whole.middle].map(flat);
	one.way = far > 0.25 * Math.hypot(...way) ? [x / far, y / far] : ((d) => { const l = Math.hypot(...d) || 1; return d.map((v) => v / l); })([free[0][0] - free[1][0] + 1e-3, free[0][1] - free[1][1] + 1e-3]);
	one.size = (box[2] - box[0]) * (box[3] - box[1]);
}
const gap = whole.long * 0.03;
/** Pixels per mm, which the finished layout says. A label's size in mm hangs on it, so it takes a few rounds. */
let scale = 1000 / (whole.long * 4);
// Equal ones, such as three screws, lie side by side as one.
const sets = [...Map.groupBy(solid, ({ part }) => part).values()].map((some) => {
	let x = some[0].box[2];
	for (const [k, one] of some.entries()) {
		one.beside = k ? [x + gap * 0.4 - one.box[0], some[0].box[1] - one.box[1]] : [0, 0];
		if (k) x += gap * 0.4 + one.box[2] - one.box[0];
	}
	const box = [some[0].box[0], some[0].box[1], x, Math.max(...some.map((one) => one.box[3] + one.beside[1]))];
	return { part: some[0].part, some, box, way: some[0].way, size: (box[2] - box[0]) * (box[3] - box[1]) };
});
const order = sets.toSorted((p, q) => rank.get(q.part.id) - rank.get(p.part.id) || q.size - p.size);
const placed = [];
let edges, wide, high, width, height;
for (let round = 0; round < 6; round++) {
placed.length = 0;
const room = 30 / scale; // below each, for its number
for (const one of order) {
	const letters = 30 / scale;
	const at = (s, turn) => {
		const [c, d] = [Math.cos(turn), Math.sin(turn)];
		const move = [(one.way[0] * c - one.way[1] * d) * s, (one.way[0] * d + one.way[1] * c) * s];
		const [x0, y0, x1, y1] = one.box.map((v, k) => v + move[k % 2]);
		const mid = (x0 + x1) / 2, half = Math.max((x1 - x0) / 2, letters / 2);
		return { move, room: [mid - half - gap / 2, y0 - room - gap / 2, mid + half + gap / 2, y1 + gap / 2] };
	};
	let found = null;
	for (let s = 0; !found && s < whole.long * 14; s += whole.long * 0.02) for (const turn of [0, 0.3, -0.3, 0.6, -0.6]) {
		const it = at(s, turn);
		if (placed.every(({ room: r }) => r[2] < it.room[0] || r[0] > it.room[2] || r[3] < it.room[1] || r[1] > it.room[3])) { found = it; break; }
	}
	Object.assign(one, found);
	for (const each of one.some) each.move = each.beside.map((v, k) => v + one.move[k]);
	placed.push(one);
}
edges = [0, 1, 2, 3].map((k) => (k < 2 ? Math.min : Math.max)(...placed.map(({ room: r }) => r[k])));
[wide, high] = [edges[2] - edges[0], edges[3] - edges[1]];
[width, height] = wide > high * 1.45 ? [1900, Math.round((1900 * high) / wide)] : [Math.round((1310 * wide) / high), 1310];
scale = width / wide;
}

// How far each goes on its own: what it hangs on takes it along.
const moveOf = new Map(solid.map((one) => [one.node, right.map((v, k) => (v * one.move[0] + above[k] * one.move[1]) / 1000)]));
const carried = (node) => { for (let up_ = nodes.get(node)?.getParentNode(); up_; up_ = up_.getParentNode()) { const name = bare(up_.getName()); if (moveOf.has(name)) return moveOf.get(name); } return [0, 0, 0]; };
const out = Object.fromEntries([...moveOf].map(([node, move]) => [node, move.map((v, k) => v - carried(node)[k])]));

// Both pictures, nearly without perspective, so that boxes and labels stand where they were worked out.
const far = 12 * Math.max(wide, high);
const point = (x, y) => right.map((v, k) => (v * x + above[k] * y + back[k] * dot(whole.middle, back)) / 1000);
const look = (x, y, tall) => ({ from: point(x, y).map((v, k) => v + (back[k] * far) / 1000), at: point(x, y), fov: (2 * Math.atan(tall / 2 / far) * 180) / Math.PI, ground: false });
const only = [...own.keys()];
const [cx, cy] = flat(whole.middle);
const tight = whole.long * 1.05;
const folder = flag('beside') === null ? join(root, 'renders/exploded') : join(root, 'private/compare/exploded');
const temp = join(import.meta.dirname, '.out/explode');
mkdirSync(folder, { recursive: true });
mkdirSync(temp, { recursive: true });
// Black on black says nothing: paint and black plastic get lighter, as in a workshop manual.
const color = Object.fromEntries(solid.filter(({ dark }) => dark.filter(Boolean).length * 2 > dark.length).map(({ node }, k) => [node, ['#4a4f55', '#565b60', '#41464b'][k % 3]]));
await stills(assembly(file).file, [{ name: 'closed', ...look(cx, cy, tight), only, width: 700, height: 700 }, { name: 'apart', ...look((edges[0] + edges[2]) / 2, (edges[1] + edges[3]) / 2, high), only, moved: out, width, height, color: flag('dark') === null ? color : {} }], temp);

const page = `<!doctype html><script>
const load = async (url) => createImageBitmap(await (await fetch(url)).blob());
window.sheet = async ({ width, height, labels, title, photo, crop, flip, said }) => {
	const [closed, apart, real] = await Promise.all([load('/closed'), load('/apart'), photo ? load('/photo') : null]);
	const side = 560, list = 480, row = 27, tall = Math.max(height, labels.length * row + 10, (real ? 2 : 1) * side);
	const canvas = new OffscreenCanvas(side + list + width + 20, tall + 46), pen = canvas.getContext('2d');
	pen.fillStyle = '#8d9093'; pen.fillRect(0, 0, canvas.width, canvas.height);
	const say = (words, x, y, font = '500 17px system-ui') => { pen.fillStyle = '#14171a'; pen.font = font; pen.fillText(words, x, y); };
	const badge = (number, x, y) => { pen.fillStyle = '#14171a'; pen.beginPath(); pen.arc(x, y, 12, 0, 7); pen.fill(); pen.textAlign = 'center'; pen.fillStyle = '#fff'; pen.font = '600 14px system-ui'; pen.fillText(number, x, y + 5); pen.textAlign = 'left'; };
	say(title, 14, 32, '600 24px system-ui');
	let y = 46;
	if (real) {
		const [x0, y0, w, h] = crop ?? [0, 0, real.width, real.height], by = side / w;
		pen.save();
		if (flip) { pen.translate(side + 14, 0); pen.scale(-1, 1); }
		pen.drawImage(real, x0, y0, w, h, 7, y, side, h * by);
		pen.restore();
		say(said, 14, y + h * by + 24);
		y += h * by + 34;
	}
	pen.drawImage(closed, 7, y, side, side);
	pen.drawImage(apart, side + list + 20, 46 + (tall - height) / 2, width, height);
	for (const [k, { x, y: down, number, text }] of labels.entries()) {
		badge(number, side + list + 20 + x, 46 + (tall - height) / 2 + down + 12);
		badge(number, side + 40, 62 + k * row);
		say(text, side + 60, 68 + k * row);
	}
	return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.9 })).arrayBuffer()).toBase64();
};
window.ready = true;
</script>`;
const labels = placed.toSorted((p, q) => rank.get(p.part.id) - rank.get(q.part.id)).map((one, k) => ({
	x: ((one.box[0] + one.box[2]) / 2 + one.move[0] - edges[0]) * scale,
	y: (edges[3] - one.box[1] - one.move[1]) * scale + 5,
	number: k + 1,
	text: one.part.name + (one.some.length > 1 ? ` × ${one.some.length}` : '')
}));
const files = { '/closed': join(temp, 'closed.webp'), '/apart': join(temp, 'apart.webp'), ...(flag('beside') ? { '/photo': resolve(root, flag('beside')) } : {}) };
const target = join(folder, `${wanted}.webp`);
await withPage(page, files, async (tab) => {
	const title = `${all.get(wanted)?.name ?? wanted}: ${solid.length} pieces. The numbers are the order of taking it apart`;
	writeFileSync(target, Buffer.from(await tab.evaluate((given) => window.sheet(given), { width, height, labels, title, photo: Boolean(flag('beside')), crop: flag('crop')?.split(',').map(Number), flip: rest.includes('--flip'), said: flag('said') ?? '' }), 'base64'));
});
rmSync(temp, { recursive: true });
console.log(target);
