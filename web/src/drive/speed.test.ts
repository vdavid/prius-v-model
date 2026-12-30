/** The speed on the car's own display. */
import { expect, test } from 'vitest';
import { bars } from './view/speed';

test('the display rounds, hides leading zeros, and stays at three digits', () => {
	expect(bars(0)).toEqual([0, 0, 0x3f]);
	expect(bars(67.4)).toEqual([0, 0x7d, 0x07]);
	expect(bars(100)).toEqual([0x06, 0x3f, 0x3f]);
	expect(bars(-0.4)).toEqual(bars(0));
	expect(bars(500)).toEqual(bars(199));
});
