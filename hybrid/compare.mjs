/**
 * Photo, hybrid, and what we drew from the same side, once `blender/make.sh` has put the hybrid in: `node hybrid/compare.mjs front-caliper-bracket …`, into private/compare/hybrid/<part>.webp.
 * Where the photos were taken from is in the recipe's `look`: [{ photo, view: [around, up, roll] in degrees, as in docs/looks.md }].
 */
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { withPage } from '../blender/browser.mjs';
import { open } from '../blender/gltf.mjs';
import { stills } from '../blender/stills.mjs';
import { drawnFile } from './swap.mjs';

const root = join(import.meta.dirname, '..');
const out = join(root, 'private/compare/hybrid');
mkdirSync(out, { recursive: true });
const page = `<!doctype html><script>
window.sheet = async (rows) => {
	const [w, h] = [700, 560];
	const canvas = new OffscreenCanvas(3 * w, rows.length * (h + 30));
	const pen = canvas.getContext('2d');
	pen.fillStyle = '#8d9093';
	pen.fillRect(0, 0, canvas.width, canvas.height);
	for (const [r, cells] of rows.entries()) for (const [c, { url, name }] of cells.entries()) {
		const picture = await createImageBitmap(await (await fetch(url)).blob());
		const by = Math.min((w - 6) / picture.width, h / picture.height);
		pen.drawImage(picture, c * w + (w - picture.width * by) / 2, r * (h + 30) + 28, picture.width * by, picture.height * by);
		pen.fillStyle = '#1b1e21';
		pen.font = '600 17px system-ui';
		pen.fillText(name, c * w + 8, r * (h + 30) + 20);
	}
	return new Uint8Array(await (await canvas.convertToBlob({ type: 'image/webp', quality: 0.88 })).arrayBuffer()).toBase64();
};
window.ready = true;
</script>`;

for (const name of process.argv.slice(2)) {
	const recipe = JSON.parse(readFileSync(join(root, 'hybrid/parts', `${name}.json`), 'utf8'));
	const file = join(root, recipe.model);
	const { nodes, bounds } = await open(file);
	const boxes = recipe.nodes.filter((one) => nodes.has(one)).map(bounds);
	const low = [0, 1, 2].map((k) => Math.min(...boxes.map((one) => one.min[k]))), high = [0, 1, 2].map((k) => Math.max(...boxes.map((one) => one.max[k])));
	const at = low.map((v, k) => (v + high[k]) / 2);
	const far = Math.hypot(...high.map((v, k) => v - at[k])) / Math.sin((12.5 * Math.PI) / 180) / 1.1;
	const shots = recipe.look.map(({ view: [around, up, roll = 0], photo }, k) => {
		const [a, b] = [(around * Math.PI) / 180, (up * Math.PI) / 180];
		return { name: `${name}-${k}`, photo, from: [at[0] + far * Math.sin(a) * Math.cos(b), at[1] + far * Math.sin(b), at[2] + far * Math.cos(a) * Math.cos(b)], at, roll: (roll * Math.PI) / 180, fov: 25, width: 1000, height: 800, only: [...recipe.nodes, ...(recipe.beside ?? [])], ground: false };
	});
	const files = {}, made = [];
	const draw = async (model, kind) => {
		await stills(model, shots.map(({ photo, ...one }) => ({ ...one, name: `${one.name}-${kind}` })), out);
		for (const one of shots) { made.push(join(out, `${one.name}-${kind}.webp`)); files[`/${one.name}-${kind}`] = made.at(-1); }
	};
	await draw(file, 'hybrid');
	await draw(drawnFile(basename(file, '.glb')), 'ours');
	const rows = shots.map((one, k) => { files[`/photo-${k}`] = join(root, one.photo); return [{ url: `/photo-${k}`, name: `${name}: ${basename(one.photo)}` }, { url: `/${one.name}-hybrid`, name: 'hybrid' }, { url: `/${one.name}-ours`, name: 'ours' }]; });
	await withPage(page, files, async (tab) => writeFileSync(join(out, `${name}.webp`), Buffer.from(await tab.evaluate((r) => window.sheet(r), rows), 'base64')));
	for (const one of made) rmSync(one, { force: true });
	console.log(join(out, `${name}.webp`));
}
