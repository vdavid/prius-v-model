/**
 * What the gallery page knows, and what David said about the pictures. The index and the files come from /gallery/files/, which only he gets
 * (worker/index.ts), so nothing of theirs is in here. What he saw and noted stays in his browser.
 */
export type Kind = 'video' | 'photo' | 'render';
export interface Version {
	/** Its content's hash, cut short. */
	v: string;
	/** When it was made, and when it was first there if that differs: then the time is a guess. */
	time: string;
	first?: string;
	text: string;
	path?: string;
	w: number;
	h: number;
	seconds?: number;
	small: string;
	large: string;
	full: string;
}
export interface Item {
	/** Its path in the repo. */
	id: string;
	kind: Kind;
	area: string;
	title: string;
	/** The oldest first. */
	versions: Version[];
}
export interface Index {
	made: string;
	areas: Record<string, string>;
	items: Item[];
	left: { why: string; count: number }[];
}
/** One tile: a picture in one of its versions. */
export interface Shot {
	item: Item;
	version: Version;
	/** Which one of its versions, from 0. */
	nth: number;
}

export const FILES = '/gallery/files/';
export async function loadIndex(): Promise<Index> {
	// Without a login it's an answer from elsewhere, and that never gets through.
	const response = await fetch(`${FILES}index.json`);
	if (!response.ok || !response.headers.get('Content-Type')?.includes('json'))
		throw new Error(String(response.status));
	return response.json();
}

function kept<T>(name: string, empty: T): T {
	try {
		return JSON.parse(localStorage.getItem(name) ?? 'null') ?? empty;
	} catch {
		return empty;
	}
}
function keep(name: string, value: unknown) {
	try {
		localStorage.setItem(name, JSON.stringify(value));
	} catch {
		// Full, or not allowed: it stays for as long as the page is open.
	}
}

/** Whether this browser got in once. Only then the menu has the gallery, since nobody else could open it. */
export const known = $state({ yes: kept('gallery-known', false) });
export function remember() {
	known.yes = true;
	keep('gallery-known', true);
}

export interface Note {
	text: string;
	/** Which picture it's about, for the one who reads it. */
	title: string;
	path: string;
	time: string;
}
/** By `keyOf`. */
export const mine = $state({
	seen: kept<Record<string, true>>('gallery-seen', {}),
	notes: kept<Record<string, Note>>('gallery-notes', {})
});
export const keyOf = ({ item, version }: Shot) => `${item.id}@${version.v}`;
export function see(shot: Shot, yes: boolean) {
	if (yes) mine.seen[keyOf(shot)] = true;
	else delete mine.seen[keyOf(shot)];
	keep('gallery-seen', mine.seen);
}
export function note(shot: Shot, text: string) {
	const { item, version } = shot;
	if (text.trim())
		mine.notes[keyOf(shot)] = {
			text,
			title: item.title,
			path: version.path ?? item.id,
			time: version.time
		};
	else delete mine.notes[keyOf(shot)];
	keep('gallery-notes', mine.notes);
}

const ZONE = 'Europe/Stockholm';
const format = (options: Intl.DateTimeFormatOptions) => {
	const made = new Intl.DateTimeFormat('en-GB', { timeZone: ZONE, ...options });
	return (time: string) => made.format(new Date(time));
};
const longDay = format({ weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
/** With a comma or not, that depends on the browser. */
export const dayOf = (time: string) => longDay(time).replace(',', '');
export const clockOf = format({ hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });
const isoDay = format({ year: 'numeric', month: '2-digit', day: '2-digit' });
export const stampOf = (time: string) =>
	`${isoDay(time).split('/').reverse().join('-')} ${clockOf(time)}`;

/** All notes as text to paste, by picture, the oldest picture first. */
export function notesAsText(notes: Record<string, Note>): string {
	const list = Object.values(notes).sort((a, b) => Date.parse(a.time) - Date.parse(b.time));
	return [
		`Notes on ${list.length} ${list.length === 1 ? 'picture' : 'pictures'} in the gallery:`,
		...list.map(
			({ text, title, path, time }) =>
				`- ${title} (${path}, ${stampOf(time)}): ${text.trim().replace(/\s*\n\s*/g, ' / ')}`
		)
	].join('\n');
}

/** The newest first, by day and hour. */
export function byHour(shots: Shot[]) {
	const days: { day: string; count: number; hours: { hour: string; shots: Shot[] }[] }[] = [];
	for (const shot of shots) {
		const day = dayOf(shot.version.time);
		const from = Number(clockOf(shot.version.time).slice(0, 2));
		const hour = `${String(from).padStart(2, '0')}:00–${String((from + 1) % 24).padStart(2, '0')}:00`;
		if (days.at(-1)?.day !== day) days.push({ day, count: 0, hours: [] });
		const { hours } = days.at(-1)!;
		if (hours.at(-1)?.hour !== hour) hours.push({ hour, shots: [] });
		hours.at(-1)!.shots.push(shot);
		days.at(-1)!.count++;
	}
	return days;
}
