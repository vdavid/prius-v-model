/** Finds the pieces of each thing in `things-list.ts`, by the parts list and by what hangs on what (`tree.ts`). */
import type { Season } from '../src/car/season.ts';
import type { ThingsData } from '../src/car/things.ts';
import type { RawPart } from './repo.ts';
import { KNOWN, THINGS, type Rule } from './things-list.ts';
import { pieces, type Piece } from './tree.ts';

const match = (pattern: string) => {
	const words = pattern.split('*').map((one) => one.replace(/[^\w-]/g, '\\$&'));
	return new RegExp(`^${words.join('.*')}$`);
};
/** Nearer to the middle than this is on neither side, in meters. */
const MIDDLE = 0.01;

export function findThings(
	list: RawPart[],
	all: Piece[] = pieces(list),
	rules: Rule[] = THINGS
): { data: ThingsData; problems: string[] } {
	const problems: string[] = [];
	const assemblyOf = new Map(list.map(({ id, assembly }) => [id, assembly]));
	const found = new Map<string, Set<number>>();
	const byId = new Map(rules.map((rule) => [rule.id, rule]));

	/** What one line of `of` or `but` stands for. */
	const take = (line: string, busy: string[]): number[] => {
		const [, kind, what] = line.match(/^(?:(on|assembly|thing):)?(.+)$/)!;
		if (kind === 'thing') return [...find(what, busy)];
		const is = match(what);
		const out: number[] = [];
		all.forEach(({ node, part, on }, k) => {
			const plain = node.replace(/^look-/, '');
			if (
				kind === 'on'
					? is.test(plain) || on.some((one) => is.test(one))
					: kind === 'assembly'
						? part && is.test(assemblyOf.get(part)!)
						: part && is.test(part)
			)
				out.push(k);
		});
		return out;
	};
	const find = (id: string, busy: string[] = []): Set<number> => {
		const known = found.get(id);
		if (known) return known;
		const rule = byId.get(id);
		if (!rule || busy.includes(id)) {
			problems.push(`${busy.at(-1)}: there’s no thing “${id}” to take in`);
			return new Set();
		}
		const { of, but = [], side } = rule;
		const onSide = (k: number) =>
			!side || (side === 'left' ? all[k].middle[0] > MIDDLE : all[k].middle[0] < -MIDDLE);
		const read = (line: string) => {
			const some = take(line, [...busy, id]);
			if (!some.length) problems.push(`${id}: “${line}” finds nothing`);
			return some.filter(onSide);
		};
		const roots = new Set(of.flatMap(read));
		// What hangs on one of its pieces is in it as well, such as a bolt.
		const nodes = new Set([...roots].map((k) => all[k].node.replace(/^look-/, '')));
		all.forEach(({ on }, k) => {
			if (!rule.bare && on.some((one) => nodes.has(one)) && onSide(k)) roots.add(k);
		});
		for (const k of but.flatMap(read)) roots.delete(k);
		if (!roots.size) problems.push(`${id} is empty`);
		found.set(id, roots);
		return roots;
	};

	const worn = (wheels: Season) => [...all.keys()].filter((k) => all[k].season === wheels);
	const partIds = [...new Set(all.map(({ part }) => part))].filter((id) => id !== undefined);
	const files = [...new Set(all.map(({ file }) => file))];
	const things = rules.map(({ id, name, also, was, axis, back }) => ({
		id,
		name,
		...(also && { also }),
		...(was && { was }),
		...(axis && { axis }),
		...(back && { back }),
		pieces: [...find(id)].sort((a, b) => a - b)
	}));
	const ids = rules.flatMap(({ id, was = [] }) => [id, ...was]);
	for (const id of ids) {
		if (ids.indexOf(id) !== ids.lastIndexOf(id)) problems.push(`${id} is there twice`);
		if (!/^[a-z0-9-]+$/.test(id)) problems.push(`${id} doesn’t fit into an address`);
	}
	for (const id of KNOWN) if (!byId.has(id)) problems.push(`KNOWN has ${id}, which is no thing`);
	return {
		data: {
			parts: partIds,
			files,
			pieces: all.map(({ node, part, file }) => [
				node,
				part === undefined ? -1 : partIds.indexOf(part),
				files.indexOf(file)
			]),
			things,
			known: KNOWN,
			summer: worn('summer'),
			winter: worn('winter')
		},
		problems
	};
}
