/** What the car's page shows, as the end of its address: `?show=left-mirror&apart=1`. Short, and readable by people. */
import { LAYERS, type LayerId } from './layers';
import type { Ref } from './things';

export interface View {
	/** The only thing or part that shows. */
	show?: Ref;
	/** The one that's picked, whose card is open. */
	pick?: Ref;
	/** Taken off, in this order. */
	hide: Ref[];
	/** Layers that are off. */
	off: LayerId[];
	/** 0 to 1. */
	apart: number;
	through: boolean;
}

/** More than this doesn't get into a link. */
const LONGEST = 900;
const IDS = LAYERS.map(({ id }) => id);

export function write({ show, pick, hide, off, apart, through }: View): string {
	const out: string[] = [];
	if (show) out.push(`show=${show}`);
	if (pick && pick !== show) out.push(`pick=${pick}`);
	// Whichever is shorter.
	if (off.length > IDS.length / 2)
		out.push(`layers=${IDS.filter((id) => !off.includes(id)).join() || 'none'}`);
	else if (off.length) out.push(`without=${IDS.filter((id) => off.includes(id)).join()}`);
	const gone = hide.join();
	if (gone && gone.length < LONGEST) out.push(`hide=${gone}`);
	if (apart > 0) out.push(`apart=${+apart.toFixed(2)}`);
	if (through) out.push('through=1');
	return out.length ? `?${out.join('&')}` : '';
}

export function read(search: string): View {
	const given = new URLSearchParams(search);
	const list = (name: string) => (given.get(name) ?? '').split(',').filter(Boolean);
	const layers = list('layers');
	const without = list('without');
	const apart = Number(given.get('apart'));
	return {
		show: given.get('show') || undefined,
		pick: given.get('pick') || undefined,
		hide: list('hide'),
		off: IDS.filter((id) => (layers.length ? !layers.includes(id) : without.includes(id))),
		apart: apart > 0 ? Math.min(apart, 1) : 0,
		through: given.get('through') === '1'
	};
}
