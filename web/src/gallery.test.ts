/** Times and notes of the gallery, with made-up pictures. */
import { expect, test } from 'vitest';
import { byHour, notesAsText, type Shot } from './gallery.svelte.ts';

const shot = (time: string) => ({ item: {}, version: { time }, nth: 0 }) as unknown as Shot;
test('hours and days are Stockholm’s, also past midnight', () => {
	const days = byHour(
		[
			'2026-12-30T23:10:00Z',
			'2026-12-30T22:59:00Z',
			'2026-12-30T22:01:00Z',
			'2026-12-30T08:00:00Z'
		].map(shot)
	);
	expect(days.map(({ day, count }) => [day, count])).toEqual([
		['Thursday 31 December 2026', 1],
		['Wednesday 30 December 2026', 3]
	]);
	expect(days[1].hours.map(({ hour, shots }) => [hour, shots.length])).toEqual([
		['23:00–00:00', 2],
		['09:00–10:00', 1]
	]);
});
test('notes say which picture they’re about, one line each', () => {
	const one = {
		title: 'Doors',
		path: 'renders/doors.webp',
		time: '2026-12-30T18:42:00Z',
		text: 'Too flat.\n\nLook at the handle '
	};
	expect(
		notesAsText({ b: one, a: { ...one, time: '2026-12-30T09:00:00Z', text: 'Good' } }).split('\n')
	).toEqual([
		'Notes on 2 pictures in the gallery:',
		'- Doors (renders/doors.webp, 2026-12-30 10:00): Good',
		'- Doors (renders/doors.webp, 2026-12-30 19:42): Too flat. / Look at the handle'
	]);
});
