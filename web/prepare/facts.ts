/** What the site says about the car, taken from the parts list, why/, and docs/course.md. Nothing here is typed in by hand. */
import { execFileSync } from 'node:child_process';
import { layerOfPart, type LayerId } from '../src/car/layers.ts';
import type { Course, Lesson, Mark, PartFacts, Progress, Snapshot, Weight } from '../src/facts.ts';
import { tidied } from './hungarian.ts';
import { json, read, root, type Motion, type RawPart } from './repo.ts';

interface Compared {
	Kind: string;
	Text: string;
	Sure: string;
}
interface Reason {
	Parts: string[];
	Purpose: string;
	Sure: string;
	Features: { Name: string; Text: string; Sure: string; Model: string }[] | null;
	Compared: Compared | null;
}

const reasons = (): Reason[] =>
	JSON.parse(
		execFileSync('go', ['run', './cmd/site'], { cwd: root, encoding: 'utf8', maxBuffer: 1e9 })
	);

interface Published {
	part: string[];
	kg: number | [number, number];
	source: string;
	why?: string;
}
/** A maker's or a shop's site, such as `febi mahle`, or the document that says it. */
const sourceNames = (ids: string, sources: Record<string, { title: string }>) =>
	ids
		.split(' ')
		.map((id) => sources[id]?.title ?? id)
		.filter((name) => !name.includes('/'));

/** Published weights only: those of one part, and never what our model would weigh. */
function weights(list: RawPart[], sources: Record<string, { title: string }>): Map<string, Weight> {
	const out = new Map<string, Weight>();
	for (const { part, kg, source } of json<{ published: Published[] }>('blender/weights.json')
		.published)
		if (part.length === 1)
			out.set(part[0], { kg: [kg].flat(), from: sourceNames(source, sources) });
	for (const { id, facts } of list) {
		const { value, source, basis, unit } = facts?.weight ?? {};
		if (typeof value === 'number' && unit === 'kg' && basis === 'published')
			out.set(id, { kg: [value], from: sourceNames(source ?? '', sources) });
	}
	return out;
}

/** The reasons start in the middle of a sentence, after the part's name. On its card they stand alone. */
const upper = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);

export function partFacts(list: RawPart[]): PartFacts[] {
	const sources = json<Record<string, { title: string }>>('parts/sources.json');
	const why = new Map(reasons().flatMap((one) => one.Parts.map((id) => [id, one] as const)));
	const weight = weights(list, sources);
	const names = new Map(list.map(({ id, name }) => [id, name]));
	return list
		.filter(({ nodes }) => nodes?.length)
		.map((part) => {
			const layer: LayerId | undefined = layerOfPart(part.system, part.assembly);
			if (!layer) throw new Error(`${part.id}: no layer for ${part.system} in src/car/layers.ts`);
			const reason = why.get(part.id);
			const text = (fact?: { value: unknown }) => (fact?.value ? String(fact.value) : undefined);
			return {
				id: part.id,
				name: part.name,
				layer,
				nodes: part.nodes!,
				quantity: typeof part.quantity?.value === 'number' ? part.quantity.value : undefined,
				number: text(part.part_number),
				material: text(part.material),
				weight: weight.get(part.id),
				shape: part.accuracy,
				place: part.place?.basis ?? 'unknown',
				beside: part.place?.to && names.get(part.place.to),
				purpose: reason && { text: upper(tidied(reason.Purpose)), sure: reason.Sure },
				features: (reason?.Features ?? []).map((one) => ({
					name: tidied(one.Name),
					text: tidied(one.Text),
					sure: one.Sure,
					model: one.Model
				})),
				compared:
					reason?.Compared && reason.Compared.Kind !== 'standard'
						? {
								kind: reason.Compared.Kind,
								text: tidied(reason.Compared.Text),
								sure: reason.Compared.Sure
							}
						: undefined
			};
		});
}

/** Joints and couplings, without the notes on where they come from. */
export function motionData(list: RawPart[]) {
	const slim = (one: unknown): unknown =>
		Array.isArray(one)
			? one.map(slim)
			: one && typeof one === 'object'
				? Object.fromEntries(
						Object.entries(one)
							.filter(([key]) => !['why', 'source', 'basis', 'also', 'note'].includes(key))
							.map(([key, value]) => [key, slim(value)])
					)
				: one;
	return {
		joints: list.flatMap(({ id, motion = [] }) =>
			motion
				.filter(({ joint }) => joint !== 'flex' && joint !== 'fixed')
				.map((one) => ({ part: id, ...(slim(one) as Motion) }))
		),
		couplings: json<unknown[]>('parts/couplings.json').map(slim)
	};
}

const count = (values: string[]) => {
	const out: Record<string, number> = {};
	for (const value of values) out[value] = (out[value] ?? 0) + 1;
	return out;
};

/** What the list says by itself is counted now. Only the comparison with the private catalog comes from `progress.json`. */
export function progress(list: RawPart[], facts: PartFacts[]): Progress {
	const systems = Object.fromEntries(
		[...new Set(list.map(({ system }) => system))].map((id) => [
			id,
			json<{ name: string }>(`parts/${id}.json`).name
		])
	);
	const moving = list.filter(({ motion }) => motion?.length);
	return {
		snapshot: json<Snapshot>('web/progress.json'),
		systems,
		list: list.length,
		modeled: facts.length,
		shapes: count(facts.map(({ shape }) => shape)),
		places: count(facts.map(({ place }) => place)),
		moving: moving.length,
		joints: moving.reduce((sum, { motion }) => sum + motion!.length, 0),
		couplings: json<unknown[]>('parts/couplings.json').length,
		reasons: count(facts.flatMap(({ purpose }) => purpose?.sure ?? [])),
		weights: facts.filter(({ weight }) => weight).length
	};
}

/** The units and lessons of docs/course.md, section "The units". */
export function course(text = read('docs/course.md')): Course {
	const section = text.split('\n## ').find((one) => one.startsWith('The units'));
	if (!section) throw new Error('docs/course.md has no section "The units"');
	const groups: Course = [];
	for (const line of section.split('\n')) {
		const group = line.match(/^### (.+)$/);
		const unit = line.match(/^(\d+)\. \*\*(.+?)\*\* \(`(u\d+)`\): (.+)$/);
		const lesson = line.match(/^ {4}- (.+?) \[(ready|fix|missing), (\d+) min\]: (.+)$/);
		const more = line.match(/^ {4}- \*(In the model|On your car|Gaps)\*: (.+)$/);
		if (group) groups.push({ name: group[1], intro: '', units: [] });
		else if (unit)
			groups.at(-1)!.units.push({
				id: unit[3],
				number: +unit[1],
				name: unit[2],
				question: unit[4],
				lessons: [],
				model: '',
				car: '',
				gaps: ''
			});
		else if (lesson)
			groups
				.at(-1)!
				.units.at(-1)!
				.lessons.push({
					name: lesson[1],
					plan: lesson[1],
					mark: lesson[2] as Mark,
					minutes: +lesson[3],
					goal: lesson[4]
				});
		else if (more)
			groups.at(-1)!.units.at(-1)![
				({ 'In the model': 'model', 'On your car': 'car', Gaps: 'gaps' } as const)[more[1]]!
			] = more[2];
		else if (/^\S/.test(line) && groups.length && !groups.at(-1)!.units.length)
			groups.at(-1)!.intro = line;
		else if (line.trim() && groups.length)
			throw new Error(`docs/course.md: can't read this line of the units: ${line}`);
	}
	return groups;
}
/** The children's track of docs/course.md. */
export function childrensTrack(text = read('docs/course.md')): Lesson[] {
	const section = text.split('\n## ').find((one) => one.startsWith("The children's track"));
	const found = [...(section ?? '').matchAll(/^\d+\. (.+?) \[(ready|fix|missing)\]: (.+)$/gm)];
	if (!found.length) throw new Error("docs/course.md has no list in “The children's track”");
	return found.map(([, name, mark, goal]) => ({
		name,
		plan: name,
		mark: mark as Mark,
		minutes: 10,
		goal
	}));
}
