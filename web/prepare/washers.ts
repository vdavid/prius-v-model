/**
 * The washers' two ways from pump to glass, read off the model at each build, so that the lab's "Washer fluid" follows it: how the hoses run and how
 * wide they are inside, which part is where on the way, where each nozzle points, the glass, and the wiper blades.
 */
import { Matrix4, Vector3 } from 'three';
import type { Blade, Glass, Jet, WasherPack, Way } from '../src/washing/washers.ts';
import { assemblies, read } from './repo.ts';
import { io } from './shapes.ts';

type P = [number, number, number];
interface Skin {
	name: string;
	/** Three corners each, in the car's millimeters. */
	points: Float64Array;
}
const minus = (a: P, b: P): P => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: P, b: P) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: P, b: P): P => [
	a[1] * b[2] - a[2] * b[1],
	a[2] * b[0] - a[0] * b[2],
	a[0] * b[1] - a[1] * b[0]
];
const tenth = (v: number) => Math.round(v * 10) / 10;

/** All triangles of the parts that `wants`, at rest. */
async function skins(file: string, wants: RegExp): Promise<Skin[]> {
	const out: Skin[] = [];
	for (const node of (await io.read(file)).getRoot().listNodes()) {
		const mesh = node.getMesh();
		if (!mesh) continue;
		let up: ReturnType<typeof node.getParentNode> = node;
		while (up && !up.getName()) up = up.getParentNode();
		const name = up?.getName().replace(/^look-/, '') ?? '';
		if (!wants.test(name)) continue;
		const skin = node.getSkin();
		const bones = skin
			?.listJoints()
			.map((joint, k) =>
				new Matrix4()
					.fromArray(joint.getWorldMatrix())
					.multiply(
						new Matrix4().fromArray(skin.getInverseBindMatrices()!.getElement(k, []) as number[])
					)
			);
		const world = new Matrix4().fromArray(node.getWorldMatrix());
		for (const one of mesh.listPrimitives()) {
			const at = one.getAttribute('POSITION')!;
			const index = one.getIndices()!;
			const [which, weigh] = [one.getAttribute('JOINTS_0'), one.getAttribute('WEIGHTS_0')];
			const points = new Float64Array(index.getCount() * 3);
			for (let k = 0; k < index.getCount(); k++) {
				const i = index.getScalar(k);
				const from = new Vector3().fromArray(at.getElement(i, []));
				const to = new Vector3();
				if (bones && which && weigh) {
					const [names, shares] = [which.getElement(i, []), weigh.getElement(i, [])];
					names.forEach((bone, j) => {
						if (shares[j]) to.addScaledVector(from.clone().applyMatrix4(bones[bone]), shares[j]);
					});
				} else to.copy(from).applyMatrix4(world);
				to.multiplyScalar(1000).toArray(points, k * 3);
			}
			out.push({ name, points });
		}
	}
	return out;
}
const corner = (points: Float64Array, k: number): P => [points[k], points[k + 1], points[k + 2]];

/** How far a place is from a triangle (Ericson, "Real-time collision detection"). */
function apart(p: P, a: P, b: P, c: P): number {
	const [ab, ac, ap] = [minus(b, a), minus(c, a), minus(p, a)];
	const far = (x: number, y: number) => Math.hypot(...ap.map((v, j) => v - ab[j] * x - ac[j] * y));
	const [d1, d2] = [dot(ab, ap), dot(ac, ap)];
	if (d1 <= 0 && d2 <= 0) return far(0, 0);
	const bp = minus(p, b);
	const [d3, d4] = [dot(ab, bp), dot(ac, bp)];
	if (d3 >= 0 && d4 <= d3) return far(1, 0);
	const vc = d1 * d4 - d3 * d2;
	if (vc <= 0 && d1 >= 0 && d3 <= 0) return far(d1 / (d1 - d3), 0);
	const cp = minus(p, c);
	const [d5, d6] = [dot(ab, cp), dot(ac, cp)];
	if (d6 >= 0 && d5 <= d6) return far(0, 1);
	const vb = d5 * d2 - d1 * d6;
	if (vb <= 0 && d2 >= 0 && d6 <= 0) return far(0, d2 / (d2 - d6));
	const va = d3 * d6 - d5 * d4;
	if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) {
		const w = (d4 - d3) / (d4 - d3 + d5 - d6);
		return far(1 - w, w);
	}
	const sum = va + vb + vc;
	return far(vb / sum, vc / sum);
}

/** Beside each place of a way: the part around it, and how far its inner wall is. */
function walls(parts: Skin[]) {
	const SIZE = 12;
	const cells = new Map<string, [string, P, P, P][]>();
	for (const { name, points } of parts)
		for (let k = 0; k < points.length; k += 9) {
			const three = [corner(points, k), corner(points, k + 3), corner(points, k + 6)] as const;
			const [lo, hi] = [Math.min, Math.max].map((pick, side) =>
				[0, 1, 2].map((j) => Math.floor((pick(...three.map((p) => p[j])) + (side ? 4 : -4)) / SIZE))
			);
			for (let x = lo[0]; x <= hi[0]; x++)
				for (let y = lo[1]; y <= hi[1]; y++)
					for (let z = lo[2]; z <= hi[2]; z++) {
						const key = `${x},${y},${z}`;
						const list = cells.get(key);
						if (list) list.push([name, ...three]);
						else cells.set(key, [[name, ...three]]);
					}
		}
	return (p: P) => {
		let [name, far] = ['', 4];
		for (const [one, a, b, c] of cells.get(p.map((v) => Math.floor(v / SIZE)).join()) ?? []) {
			const now = apart(p, a, b, c);
			if (now < far) [name, far] = [one, now];
		}
		return { name, far };
	};
}

/** Where a straight line from `a` to `b` first meets one of these, as a share of its length. */
export function meets(a: P, b: P, parts: Skin[]) {
	const way = minus(b, a);
	let first: { at: number; name: string } | undefined;
	for (const { name, points } of parts)
		for (let k = 0; k < points.length; k += 9) {
			const p = corner(points, k);
			const [u, v] = [minus(corner(points, k + 3), p), minus(corner(points, k + 6), p)];
			const h = cross(way, v);
			const det = dot(u, h);
			if (Math.abs(det) < 1e-9) continue;
			const s = minus(a, p);
			const l = dot(s, h) / det;
			if (l < 0 || l > 1) continue;
			const q = cross(s, u);
			const m = dot(way, q) / det;
			if (m < 0 || l + m > 1) continue;
			const at = dot(v, q) / det;
			if (at >= 0 && at <= 1 && at < (first?.at ?? 2)) first = { at, name };
		}
	return first;
}

/** The glass from above, as heights on a grid. -1 where there's none. */
function glass(name: string, parts: Skin[], step: number): Glass {
	const mine = parts.filter((one) => one.name === name);
	let [x0, z0, x1, z1] = [Infinity, Infinity, -Infinity, -Infinity];
	for (const { points } of mine)
		for (let k = 0; k < points.length; k += 3) {
			x0 = Math.min(x0, points[k]);
			x1 = Math.max(x1, points[k]);
			z0 = Math.min(z0, points[k + 2]);
			z1 = Math.max(z1, points[k + 2]);
		}
	const n: [number, number] = [Math.floor((x1 - x0) / step) + 1, Math.floor((z1 - z0) / step) + 1];
	const y: number[] = new Array(n[0] * n[1]).fill(-1);
	for (const { points } of mine)
		for (let k = 0; k < points.length; k += 9) {
			const [a, b, c] = [corner(points, k), corner(points, k + 3), corner(points, k + 6)];
			const det = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
			if (Math.abs(det) < 1e-6) continue;
			const [xs, zs] = [0, 2].map((j) => [Math.min(a[j], b[j], c[j]), Math.max(a[j], b[j], c[j])]);
			for (let i = Math.ceil((xs[0] - x0) / step); x0 + i * step <= xs[1]; i++)
				for (let j = Math.ceil((zs[0] - z0) / step); z0 + j * step <= zs[1]; j++) {
					const [x, z] = [x0 + i * step, z0 + j * step];
					const u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / det;
					const v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / det;
					if (u < -1e-6 || v < -1e-6 || u + v > 1 + 1e-6) continue;
					const high = tenth(u * a[1] + v * b[1] + (1 - u - v) * c[1]);
					if (high > y[i + n[0] * j]) y[i + n[0] * j] = high;
				}
		}
	return { x: tenth(x0), z: tenth(z0), step, n, y };
}

/** Both ends of a blade's rubber, from the pivot's side outward, by the parts of its two halves. */
function blade(heel: string, tip: string, parts: Skin[]): Blade {
	const ends = (name: string) => {
		const all = parts.filter((one) => one.name === name);
		const xs = all.flatMap(({ points }) => [...points.filter((_, k) => k % 3 === 0)]);
		const [low, high] = [Math.min, Math.max].map((pick) => xs.reduce((a, b) => pick(a, b)));
		// The middle of the rubber's last centimeter.
		return [low, high].map((end) => {
			const sum = [0, 0, 0];
			let count = 0;
			for (const { points } of all)
				for (let k = 0; k < points.length; k += 3) {
					const p = corner(points, k);
					if (Math.abs(p[0] - end) > 10) continue;
					p.forEach((v, j) => (sum[j] += v));
					count++;
				}
			return sum.map((v) => tenth(v / count));
		}) as [P, P];
	};
	return { halves: [heel, tip].map((node) => ({ node, ends: ends(node) })) };
}

const NOZZLES = {
	'right nozzle': 'washer-nozzle-right',
	'left nozzle': 'washer-nozzle-left',
	'rear nozzle': 'washer-nozzle-rear'
};

/** Takes half a second. */
export async function washers(): Promise<WasherPack> {
	const files = new Map(assemblies());
	const lines = JSON.parse(read('assemblies/washer-lines/ways.json')) as Record<string, P[]>;
	const [hoses, tank, panes, front, rear, body] = await Promise.all([
		skins(
			files.get('washer-lines')!,
			/^washer-(hose|joint|elbow|valve|nozzle)/ // not what lies around them: clips and grommets
		),
		skins(files.get('bay-electrics-and-fluids')!, /^washer-tank$/),
		skins(files.get('glass')!, /^(windshield|rear-window)$/),
		skins(files.get('spark-plug-area')!, /^wiper-rubber/),
		skins(files.get('rear-wiper')!, /^rear-wiper-rubber/),
		skins(files.get('body')!, /^(hood|spoiler|tailgate)/)
	]);
	const beside = walls(hoses);
	const ways: Record<string, Way> = {};
	const jets: Record<string, Jet> = {};
	for (const [name, line] of Object.entries(lines)) {
		const nozzle = NOZZLES[name as keyof typeof NOZZLES];
		if (!nozzle) throw new Error(`ways.json has a new way: ${name}`);
		// The last two places are outside, on the jet.
		const inside = line.slice(0, -2);
		const pieces: Way['pieces'] = [];
		const points: Way['points'] = [];
		let along = 0;
		inside.forEach((p, k) => {
			if (k) along += Math.hypot(...minus(p, inside[k - 1]));
			const { name: node, far } = beside(p);
			points.push([...(p.map(tenth) as P), tenth(Math.min(far, 3.2))]);
			// A place that's in the open, such as at a pipe's end, counts to what was before it.
			const last = pieces.at(-1);
			const now = node || last?.node || '';
			if (last?.node === now) last.to = along;
			else if (now) {
				if (last) last.to = along;
				pieces.push({ node: now, from: last ? along : 0, to: along });
			}
		});
		// A pipe's end inside a hose looks like the hose for a step or two.
		for (let k = pieces.length - 2; k > 0; k--)
			if (pieces[k].to - pieces[k].from < 6 && pieces[k - 1].node === pieces[k + 1].node) {
				pieces[k - 1].to = pieces[k + 1].to;
				pieces.splice(k, 2);
			}
		for (const one of pieces) [one.from, one.to] = [tenth(one.from), tenth(one.to)];
		ways[nozzle] = { points, pieces };

		const [end, from] = [line.at(-1)!, line.at(-2)!];
		const step = minus(end, from);
		const long = Math.hypot(...step);
		const way = step.map((v) => v / long) as P;
		// Half a meter ahead, or up to the glass: is the model's own body in the way?
		const ahead = end.map((v, j) => v + way[j] * 500) as P;
		const pane = meets(end, ahead, panes);
		const wall = meets(end, ahead, body);
		const hit = wall && wall.at < (pane?.at ?? 2) ? wall : undefined;
		jets[nozzle] = {
			from: end.map(tenth) as P,
			way: way.map((v) => Math.round(v * 1e4) / 1e4) as P,
			...(hit && { blocked: { by: hit.name, after: Math.round(hit.at * 500) } })
		};
	}
	const high = tank.flatMap(({ points }) => [...points.filter((_, k) => k % 3 === 1)]);
	const reach = [Math.min, Math.max].map((pick) => tenth(high.reduce((a, b) => pick(a, b)))) as [
		number,
		number
	];
	return {
		ways,
		jets,
		tank: reach,
		windshield: glass('windshield', panes, 10),
		rear: glass('rear-window', panes, 8),
		blades: {
			front: ['left', 'right'].map((side) =>
				blade(`wiper-rubber-${side}-heel`, `wiper-rubber-${side}-tip`, front)
			),
			rear: [blade('rear-wiper-rubber-heel', 'rear-wiper-rubber-tip', rear)]
		}
	};
}
