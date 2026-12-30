/**
 * From the brake pedal to the pads: `node assemblies/brakes-and-wheels/press.mjs` prints it, and `--write` puts it into parts/couplings.json.
 *
 * The pedal pushes the booster's rod. Past its free way, the rod's piston moves fluid, and the fluid moves all four calipers' pistons until the
 * pads touch. Each piston comes out of its caliper by both gaps: one half pushes the inner pad, the other pulls the caliper and the outer pad.
 * After that nothing moves any more, and the rest of the pedal's way is pressure.
 *
 * It's the plain hydraulic way, as if the pump were off. In the real car a computer sits in between: the pedal pushes against a spring in the booster,
 * and the pump sets the pressure at each wheel, after the motor has braked as much as it can.
 */
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

/** mm. `gap` is what the build draws between lining and disc. */
export const BRAKE = { front: 63, rear: 43, master: 22.2, gap: 0.2, free: 1, stroke: 35 };
const area = (d) => (Math.PI * d * d) / 4;
/** What all four pistons need until the pads touch, in mm3. */
export const volume = 2 * 2 * BRAKE.gap * (area(BRAKE.front) + area(BRAKE.rear));
/** Where the rod is when they touch. */
export const TOUCH = BRAKE.free + volume / area(BRAKE.master);

export function couplings() {
	const round = (v) => Math.round(v * 100) / 100;
	const both = 2 * BRAKE.gap;
	const half = 'A floating caliper: what pushes one pad pulls the other. The springy clips share the gap out evenly';
	return ['front', 'rear'].flatMap((corner) => [
		{
			id: `brake-press-${corner}-piston`, type: 'table', why: 'The rod’s piston moves fluid into all four calipers, until the pads touch the discs. After that only the pressure grows',
			input: 'brake-booster-rod-slide', output: `${corner}-piston-press-slide`,
			points: {
				value: [[0, 0], [BRAKE.free, 0], [round(TOUCH), both], [BRAKE.stroke, both]], source: 'brembo reasoning', basis: 'estimated',
				why: `Pistons of ${BRAKE.front} and ${BRAKE.rear} mm are published, two each. Guesses: the gap of ${BRAKE.gap} mm at each pad, the rod’s free way of ${BRAKE.free} mm, a piston of ${BRAKE.master} mm (7/8 inch) at the rod, and that all four move at once. In the car, a computer and a pump sit in between`
			}
		},
		...[['caliper', -0.5], ['brake-pad-outer', -0.5], ['brake-pad-inner', 0.5]].map(([part, value]) => ({
			id: `brake-press-${corner}-${part}`, type: 'linear', why: 'The piston pushes the inner pad, and pulls the caliper with the outer pad the other way',
			input: `${corner}-piston-press-slide`, output: `${corner}-${part}-press-slide`, ratio: { value, source: 'reasoning', basis: 'estimated', why: half }
		}))
	]);
}

if (import.meta.filename === process.argv[1]) {
	console.log(`${(volume / 1000).toFixed(1)} cm3 until all pads touch, with the rod ${TOUCH.toFixed(1)} mm in`);
	if (process.argv.includes('--write')) {
		const root = join(import.meta.dirname, '../..');
		const file = join(root, 'parts/couplings.json');
		const own = couplings();
		const rest = JSON.parse(readFileSync(file, 'utf8')).filter(({ id }) => !id.startsWith('brake-press-'));
		writeFileSync(file, JSON.stringify([...rest, ...own]));
		execFileSync('go', ['run', './cmd/parts', 'fmt', 'parts/couplings.json'], { cwd: root, stdio: 'inherit' });
	}
}
