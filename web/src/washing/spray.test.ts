import { expect, test } from 'vitest';
import { washers } from '../../prepare/washers';
import { heightOn, Spray, type Swipe } from './spray';

const pack = await washers();
const glasses = [pack.windshield, pack.rear];
/** The same row each time. */
const row = () => {
	let seed = 7;
	return () => (seed = (seed * 16807) % 2147483647) / 2147483647;
};
function wash(nozzles: string[], seconds: number) {
	const spray = new Spray(glasses, 8000, row());
	const mouths = nozzles.map((nozzle) => ({
		at: pack.jets[nozzle].from,
		look: pack.jets[nozzle].way,
		flow: 10,
		speed: 6.8,
		nozzle
	}));
	for (let t = 0; t < seconds; t += 0.016) {
		spray.emit(mouths, pack.jets, 0.016);
		spray.step(0.016);
	}
	return spray;
}

test('the model’s own nozzles hit their glass, by their own aim', () => {
	for (const [nozzle, glass] of [
		['washer-nozzle-right', 0],
		['washer-nozzle-left', 0],
		['washer-nozzle-rear', 1]
	] as const) {
		const spray = wash([nozzle], 1);
		const made = (10 * 1) / 0.015;
		expect(spray.landed[glass] / made, nozzle).toBeGreaterThan(0.85);
		expect(spray.landed[1 - glass]).toBe(0);
	}
});

test('drops lie on the glass, run down, and stop', () => {
	const spray = wash(['washer-nozzle-rear'], 0.6);
	const middle = () => {
		let [sum, count] = [0, 0];
		for (let k = 0; k < spray.high; k++) {
			const [x, y, z, there] = spray.places.subarray(k * 4, k * 4 + 4);
			const on = heightOn(pack.rear, x * 1000, z * 1000);
			if (!there || on === undefined || Math.abs(on - y * 1000) > 1) continue;
			sum += y;
			count++;
		}
		return sum / count;
	};
	const before = middle();
	for (let t = 0; t < 1; t += 0.016) spray.step(0.016);
	expect(middle()).toBeLessThan(before - 0.01);
	for (let t = 0; t < 12; t += 0.016) spray.step(0.016);
	expect(spray.moving).toBe(0);
	expect(spray.on(1)).toBeGreaterThan(20);
});

test('a wiper leaves nothing where it went', () => {
	const spray = wash(['washer-nozzle-rear'], 1);
	for (let t = 0; t < 12; t += 0.016) spray.step(0.016);
	const { x, z, step, n } = pack.rear;
	const [far, long] = [x + step * n[0], z + step * n[1]];
	let at = x;
	while (at < far) {
		const swipe: Swipe = {
			before: [at, z - 50, at, long + 50],
			now: [at + 25, z - 50, at + 25, long + 50]
		};
		at += 25;
		spray.step(0.016, [[], [swipe]]);
	}
	expect(spray.on(1)).toBeLessThan(5);
});
