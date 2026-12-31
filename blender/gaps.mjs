/**
 * Where the model is glossed over (docs/gaps.md): what each part is made of, and Toyota's drawing beside our parts.
 *
 *   node blender/gaps.mjs                      # numbers of every part into blender/.out/gaps/parts.json, and the suspicious ones as a list
 *   node blender/gaps.mjs 87C875C 431999A      # these drawings, each beside the parts that it names, into one picture: blender/.out/gaps/sheet.jpg
 *   node blender/gaps.mjs 717850F=front-seat+front-seat-rails,front-buckle 676755B=front-door-lock   # only these parts, bigger, `+` in one picture, with all their nodes on the left
 *
 * The first one also writes parts/generated/held.json, which `parts check` and docs/redo.md show: what nothing holds, and what stands in a neighbor that has
 * no opening for it (exceptions in overlaps.json that say so). Each with its drawing's name, in private/drawings/. Two minutes, so run it after a new assembly.
 *
 * **pieces**: closed or open bits that share no corner, on the left side. A real assembly has many; a lump has one. **alone**: mm to the nearest other
 * part (5 means that it touches or nearly does), so a big number is a part that nothing holds. Both only say where to look: a molded housing is rightly
 * one piece, and a drawn weld touches nothing exactly. Look at the drawing before you call something a gap. The pictures are for private/ only.
 */
import { execFileSync } from 'node:child_process';
import { existsSync, globSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, dirname, join } from 'node:path';
import { withPage } from './browser.mjs';
import { open } from './gltf.mjs';
import { parts } from './motions.mjs';
import { scene } from './scene.mjs';

const root = join(import.meta.dirname, '..');
const out = join(import.meta.dirname, '.out/gaps');
const bare = (name) => name.replace(/^look-/, '');

/** Every part's triangles, node by node: `[{ part, assembly, nodes: Map(name → { points, index }) }]`. */
export async function shapes() {
	const names = globSync(join(root, 'assemblies/*/*.glb')).map((file) => basename(dirname(file))).filter((name) => !['details', 'hardware'].includes(name)).sort();
	const list = parts();
	const owner = new Map([...list.values()].flatMap((part) => (part.nodes ?? []).map((node) => [bare(node), part.id])));
	const found = new Map();
	for (const assembly of names) {
		const above = new Map();
		for (const node of (await open(join(root, 'assemblies', assembly, globSync('*.glb', { cwd: join(root, 'assemblies', assembly) })[0]))).every) {
			let top = node;
			while (top && !owner.has(bare(top.getName()))) top = top.getParentNode();
			if (top) above.set(bare(node.getName()), [owner.get(bare(top.getName())), bare(top.getName())]);
		}
		for (const { name, material, points, index } of (await scene([assembly], { bolts: true })).parts()) {
			const [id, node] = above.get(name) ?? [];
			if (!id) continue;
			const one = found.get(id) ?? found.set(id, { part: list.get(id), assembly, nodes: new Map() }).get(id);
			(one.nodes.get(node) ?? one.nodes.set(node, []).get(node)).push({ material, points, index });
		}
	}
	return found;
}

/** Bits that share no corner, within 0.05 mm, and the triangles. */
function pieces(meshes) {
	const ids = new Map(), up = [];
	const top = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
	let triangles = 0;
	for (const { points, index } of meshes) {
		const at = [];
		for (let i = 0; i < points.length; i += 3) {
			const key = `${Math.round(points[i] * 20)},${Math.round(points[i + 1] * 20)},${Math.round(points[i + 2] * 20)}`;
			if (!ids.has(key)) (ids.set(key, up.length), up.push(up.length));
			at.push(ids.get(key));
		}
		for (let i = 0; i < index.length; i += 3) for (const k of [1, 2]) up[top(at[index[i]])] = top(at[index[i + k]]);
		triangles += index.length / 3;
	}
	return { pieces: up.filter((v, i) => v === i).length, triangles };
}

/** A part's nodes on the left side, or all when it has none there. One node of a part is often only a piece of it, such as a ball without its arm. */
const leftOf = (nodes) => { const left = [...nodes].filter(([node]) => !/right/.test(node)); return left.length ? left : [...nodes]; };

const CELL = 5;
const key = (x, y, z) => (x + 1000) * 4e6 + (y + 1000) * 2000 + z + 1000;
/** The cells that a mesh's surface goes through. */
function cells(meshes) {
	const set = new Map();
	for (const { points, index } of meshes) for (let i = 0; i < index.length; i += 3) {
		const [a, b, c] = [0, 1, 2].map((k) => points.subarray(index[i + k] * 3, index[i + k] * 3 + 3));
		const n = Math.min(400, Math.ceil(Math.max(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), Math.hypot(a[0] - c[0], a[1] - c[1], a[2] - c[2]), Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2])) / 4) || 1);
		for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) {
			const at = [0, 1, 2].map((k) => Math.round((a[k] + ((b[k] - a[k]) * u) / n + ((c[k] - a[k]) * v) / n) / CELL));
			set.set(key(...at), at);
		}
	}
	return set;
}

/** Every part's numbers, and what's suspicious among them. */
async function numbers() {
	const all = await shapes(), taken = new Map(), rows = [];
	for (const [id, one] of all) {
		one.cells = new Map();
		for (const [node, meshes] of one.nodes) {
			const own = cells(meshes);
			one.cells.set(node, own);
			for (const k of own.keys()) { const has = taken.get(k); if (!has) taken.set(k, [id]); else if (has.length < 2 && has[0] !== id) has.push(id); }
		}
	}
	for (const [id, { part, assembly, nodes, cells: own }] of all) {
		const left = leftOf(nodes), meshes = left.flatMap(([, some]) => some);
		const low = [Infinity, Infinity, Infinity], high = [-Infinity, -Infinity, -Infinity];
		for (const { points } of meshes) for (let i = 0; i < points.length; i++) (low[i % 3] = Math.min(low[i % 3], points[i]), (high[i % 3] = Math.max(high[i % 3], points[i])));
		let alone = 99, near = '';
		const around = left.flatMap(([node]) => [...own.get(node).values()]);
		for (let r = 0; r <= 8 && alone === 99; r++) for (const [x, y, z] of around) {
			for (let i = -r; i <= r && alone === 99; i++) for (let j = -r; j <= r && alone === 99; j++) for (let k = -r; k <= r; k++) {
				if (Math.max(Math.abs(i), Math.abs(j), Math.abs(k)) !== r) continue;
				const other = taken.get(key(x + i, y + j, z + k))?.find((v) => v !== id);
				if (other) { alone = Math.max(1, r) * CELL; near = other; break; }
			}
			if (alone !== 99) break;
		}
		rows.push({ id, assembly, kind: part.kind, parent: part.parent, nodes: nodes.size, ...pieces(meshes), size: high.map((v, k) => Math.round(v - low[k])), materials: new Set(meshes.map((m) => m.material)).size, alone, near, place: part.place?.basis, accuracy: part.accuracy, number: part.part_number?.value, groups: part.catalog_groups ?? [], missing: part.missing ?? [] });
	}
	// Parts that touch hang together. What doesn't lead to the biggest such group floats, also when it has company.
	const group = new Map([...all.keys()].map((id) => [id, id]));
	const head = (id) => { while (group.get(id) !== id) id = group.get(id); return id; };
	for (const [id, { cells: own }] of all) for (const set of own.values()) for (const [x, y, z] of set.values()) for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++) for (const other of taken.get(key(x + i, y + j, z + k)) ?? []) if (head(other) !== head(id)) group.set(head(other), head(id));
	const groups = Map.groupBy(all.keys(), head), loose = [...groups.values()].sort((a, b) => b.length - a.length).slice(1);
	for (const row of rows) row.floats = loose.find((some) => some.includes(row.id)) ?? null;
	mkdirSync(out, { recursive: true });
	writeFileSync(join(out, 'parts.json'), JSON.stringify(rows));
	writeFileSync(join(root, 'parts/generated/held.json'), `${JSON.stringify(held(loose), null, '\t')}\n`);
	const big = (row) => row.size.toSorted((a, b) => b - a);
	console.log(`${rows.length} parts with a shape`);
	const show = (title, some) => console.log(`\n${title}: ${some.length}\n${some.map((r) => `  ${r.assembly}/${r.id} ${r.size.join('×')} mm, ${r.pieces} pieces, ${r.triangles} triangles${r.alone > 5 ? `, ${r.alone > 45 ? 'more than 45' : r.alone} mm from the next` : ''}`).join('\n')}`);
	console.log(`\nGroups that touch nothing else: ${loose.length}\n${loose.map((some) => `  ${some.join(', ')}`).join('\n')}`);
	show('Held by nothing', rows.filter((r) => r.alone > 10));
	show('One or two pieces, and over 60 mm in all directions', rows.filter((r) => r.pieces <= 2 && big(r)[2] > 60));
	show('Few triangles for their size', rows.filter((r) => big(r)[1] > 50 && r.triangles < 150));
}

/** Groups that touch nothing else, and pairs whose exception says that an opening is missing, with the drawings that show how it's really held. */
function held(loose) {
	const db = join(root, 'private/catalog.sqlite'), list = parts();
	const figures = (id) => {
		const { part_number: { value } = {}, catalog_groups: groups = [] } = list.get(id) ?? {};
		if (!existsSync(db) || (!value && !groups.length)) return [];
		const words = (some) => some.map((one) => `'${one}'`).join(',');
		const rows = execFileSync('sqlite3', ['-readonly', db, `select distinct f.figure from figure_lines f join lines l on l.id=f.line where l.number=${words([value ?? ''])} or l.grp in (${words(groups)}) order by 1`], { encoding: 'utf8' });
		return rows.split('\n').filter((name) => name && existsSync(join(root, 'private/drawings', `${name}.png`)));
	};
	const missing = /closed skin|isn’t cut out|isn't cut out|aren’t cut out|no opening/;
	return {
		about: 'Written by node blender/gaps.mjs. Look at the drawing first: it often shows what holds a part.',
		loose: loose.map((some) => ({ parts: some, drawings: [...new Set(some.flatMap(figures))] })),
		pierce: JSON.parse(readFileSync(join(import.meta.dirname, 'overlaps.json'), 'utf8')).filter(({ why }) => missing.test(why)).map(({ pair, most }) => ({ pair: pair.map((one) => one.replace(/[-$]+$/, '')), most }))
	};
}

/** Which parts a drawing names: by the catalog's codes on it, or by their number in its section. */
export function named(figure) {
	const db = join(root, 'private/catalog.sqlite');
	const ask = (sql) => execFileSync('sqlite3', ['-readonly', db, sql], { encoding: 'utf8' }).split('\n').filter(Boolean);
	const codes = new Set(ask(`select distinct code from callouts where figure='${figure}'`));
	const lines = new Map(ask(`select l.number, l.grp from figure_lines f join lines l on l.id=f.line where f.figure='${figure}'`).map((row) => row.split('|')));
	return [...parts().values()].filter((p) => p.nodes?.length).map((p) => ({ id: p.id, code: (p.catalog_groups ?? []).find((g) => codes.has(g)) ?? lines.get(p.part_number?.value) ?? (codes.has(p.part_number?.value) ? 'bolt' : null) })).filter((p) => p.code);
}

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
const from = new T.Vector3(1, 0.62, 1).normalize();
const soft = (name) => { let h = 7; for (const c of name) h = (h * 31 + c.charCodeAt(0)) % 360; return new T.Color().setHSL(h / 360, 0.35, 0.62); };
window.one = (meshes, wide, tall) => {
	const scene = new T.Scene(), all = new T.Group();
	for (const { material, points, index } of meshes) {
		const geo = new T.BufferGeometry();
		geo.setAttribute('position', new T.Float32BufferAttribute(points, 3));
		geo.setIndex(index);
		all.add(new T.Mesh(geo, new T.MeshStandardMaterial({ color: soft(material), flatShading: true, side: T.DoubleSide, roughness: 0.8 })));
		all.add(new T.LineSegments(new T.EdgesGeometry(geo, 32), new T.LineBasicMaterial({ color: '#30343a', transparent: true, opacity: 0.55 })));
	}
	const ball = new T.Box3().setFromObject(all).getBoundingSphere(new T.Sphere());
	scene.add(all, new T.HemisphereLight('#ffffff', '#777788', 2));
	const sun = new T.DirectionalLight('#ffffff', 2); sun.position.set(0.3, 1, 1.2); scene.add(sun);
	const r = ball.radius * 1.02, camera = new T.OrthographicCamera(-r * Math.max(1, wide / tall), r * Math.max(1, wide / tall), r * Math.max(1, tall / wide), -r * Math.max(1, tall / wide), 0.1, 20000);
	camera.position.copy(ball.center).addScaledVector(from, 8000); camera.lookAt(ball.center);
	renderer.setSize(wide, tall); renderer.setClearColor('#ffffff'); renderer.render(scene, camera);
	return renderer.domElement;
};
const canvas = document.createElement('canvas'), pen = canvas.getContext('2d');
window.start = (w, h) => { canvas.width = w; canvas.height = h; pen.fillStyle = '#fff'; pen.fillRect(0, 0, w, h); };
window.drawing = async (url, x, y, w, h) => {
	const p = await createImageBitmap(await (await fetch(url)).blob()), own = new OffscreenCanvas(p.width, p.height).getContext('2d');
	own.drawImage(p, 0, 0);
	const { data } = own.getImageData(0, 0, p.width, p.height), box = [p.width, p.height, 0, 0];
	for (let i = 0; i < data.length; i += 4) if (data[i + 3] > 99 && data[i] < 128) { const u = (i / 4) % p.width, v = Math.floor(i / 4 / p.width); box[0] = Math.min(box[0], u); box[1] = Math.min(box[1], v); box[2] = Math.max(box[2], u); box[3] = Math.max(box[3], v); }
	const [a, b, c, d] = [Math.max(0, box[0] - 6), Math.max(0, box[1] - 6), box[2] - box[0] + 12, box[3] - box[1] + 12], by = Math.min(w / c, h / d);
	pen.imageSmoothingQuality = 'high'; pen.drawImage(p, a, b, c, d, x, y, c * by, d * by);
};
window.part = (meshes, title, x, y, w, h) => { pen.drawImage(window.one(meshes, w, h - 13), x, y + 13, w, h - 13); pen.fillStyle = '#a01818'; pen.font = '11px system-ui'; pen.fillText(title, x + 2, y + 10, w - 4); };
window.text = (title, x, y) => { pen.fillStyle = '#00f'; pen.font = '700 13px system-ui'; pen.fillText(title, x, y); };
window.done = () => canvas.toDataURL('image/jpeg', 0.82).split(',')[1];
window.ready = true;
</script>`;

/** The drawings, each beside its parts, two to a row. Parts from the biggest on, as many as there's room for. */
export async function sheets(wanted, file, { columns = 2, titles = {} } = {}) {
	const all = await shapes(), chosen = wanted.map((one) => one.split('=')), figures = chosen.map(([figure]) => figure), big = chosen.some(([, parts]) => parts);
	const [tall, wide] = big ? [430, 1000] : [410, 900];
	const per = big ? 2 : 5, drawn = big ? 560 : 440;
	await withPage(page, Object.fromEntries(figures.map((f) => [`/${f}.png`, join(root, 'private/drawings', `${f}.png`)])), async (tab) => {
		const rows = Math.ceil(figures.length / columns);
		await tab.evaluate((w, h) => window.start(w, h), wide * Math.min(columns, figures.length), tall * rows);
		for (const [n, figure] of figures.entries()) {
			const [x, y] = [(n % columns) * wide, Math.floor(n / columns) * tall];
			if (existsSync(join(root, 'private/drawings', `${figure}.png`))) await tab.evaluate((...a) => window.drawing(...a), `/${figure}.png`, x, y + 18, drawn - 6, tall - 22);
			const only = chosen[n][1]?.split(','), room = Math.floor((wide - drawn) / per), names = only ? only.map((id) => ({ id, code: '' })) : named(figure).filter(({ id }) => all.has(id));
			const sized = names.map(({ id, code }) => {
				const meshes = id.split('+').flatMap((one) => { if (!all.has(one)) throw new Error(`No part ${one} with a shape`); return leftOf(all.get(one).nodes).flatMap(([, meshes]) => meshes); });
				const low = [1e9, 1e9, 1e9], high = [-1e9, -1e9, -1e9];
				for (const { points } of meshes) for (let i = 0; i < points.length; i++) (low[i % 3] = Math.min(low[i % 3], points[i]), (high[i % 3] = Math.max(high[i % 3], points[i])));
				return { id, code, meshes, reach: Math.hypot(...high.map((v, k) => v - low[k])) };
			});
			if (!only) sized.sort((a, b) => b.reach - a.reach);
			const fit = per * Math.floor(tall / room);
			for (const [k, { id, code, meshes }] of sized.slice(0, fit).entries()) await tab.evaluate((...a) => window.part(...a), meshes.map(({ material, points, index }) => ({ material, points: Array.from(points, (v) => Math.round(v * 100) / 100), index: Array.from(index) })), `${code} ${id}`, x + drawn + (k % per) * room, y + Math.floor(k / per) * room, room - 4, room - 4);
			await tab.evaluate((...a) => window.text(...a), titles[figure] ?? `${figure}: ${sized.length} parts${sized.length > fit ? `, ${fit} shown` : ''}`, x + 6, y + 14);
		}
		writeFileSync(file, Buffer.from(await tab.evaluate(() => window.done()), 'base64'));
	});
}

if (import.meta.filename === process.argv[1]) {
	const figures = process.argv.slice(2);
	mkdirSync(out, { recursive: true });
	if (!figures.length) await numbers();
	else (await sheets(figures, join(out, 'sheet.jpg')), console.log(join(out, 'sheet.jpg')));
}
