/** Reads what the site needs from the rest of the repo. */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

export const web = join(import.meta.dirname, '..');
export const root = join(web, '..');
export const read = (path: string) => readFileSync(join(root, path), 'utf8');
export const json = <T>(path: string): T => JSON.parse(read(path)) as T;

export interface Fact {
	value: unknown;
	unit?: string;
	source?: string;
	basis?: string;
	why?: string;
}
export interface Motion {
	id: string;
	node?: string;
	nodes?: string[];
	joint: string;
	axis?: { value: number[] };
	path?: { value: number[][] };
	pitch_mm?: { value: number };
	full_mm?: { value: number };
	limits?: { min?: number | null; max?: number | null; unit: string };
}
export interface RawPart {
	id: string;
	name: string;
	parent?: string;
	quantity?: Fact;
	part_number?: Fact;
	material?: Fact;
	facts?: Record<string, Fact>;
	nodes?: string[];
	accuracy: string;
	place?: { basis: string; to?: string; why?: string };
	motion?: Motion[];
	system: string;
	assembly: string;
}

/** Every part of the list, with its system and assembly. */
export function parts(): RawPart[] {
	return readdirSync(join(root, 'parts'))
		.filter((file) => file.endsWith('.json') && !['couplings.json', 'sources.json'].includes(file))
		.sort()
		.flatMap((file) => {
			const { id: system, assemblies } = json<{
				id: string;
				assemblies: { id: string; parts?: RawPart[] }[];
			}>(`parts/${file}`);
			return assemblies.flatMap(({ id: assembly, parts: list = [] }) =>
				list.map((part) => ({ ...part, system, assembly }))
			);
		});
}

/** `[file's name, its path]` of every assembly's .glb. `details` is a board of samples, and no part of the car. */
export function assemblies(): [string, string][] {
	return readdirSync(join(root, 'assemblies'), { withFileTypes: true })
		.filter((one) => one.isDirectory() && one.name !== 'details')
		.flatMap(({ name }) => {
			const folder = join(root, 'assemblies', name);
			const file = readdirSync(folder).find((one) => one.endsWith('.glb') && !one.startsWith('.'));
			return file ? ([[name, join(folder, file)]] as [string, string][]) : [];
		})
		.sort(([a], [b]) => (a < b ? -1 : 1));
}

/** `[node, what it hangs on]`, from every assembly's joins.json. A whole file's name isn't a node. */
export function joins(): [string, string][] {
	const files = new Set(assemblies().map(([name]) => name));
	const all = new Map<string, string>();
	for (const name of files) {
		const path = `assemblies/${name}/joins.json`;
		if (!existsSync(join(root, path))) continue;
		for (const pairs of Object.values(json<Record<string, Record<string, string>>>(path)))
			for (const [node, onto] of Object.entries(pairs)) if (!files.has(node)) all.set(node, onto);
	}
	return [...all];
}
