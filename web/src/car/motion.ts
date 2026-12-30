/** What moves, and what moves with it. The rules are the repo's own (blender/couplings.mjs), and so are the lists. */
import { follow } from '../../../blender/couplings.mjs';
import { nodesOf, place, readId } from '../../../blender/motions.mjs';

export interface Joint {
	id: string;
	part: string;
	node?: string;
	nodes?: string[];
	joint: string;
	limits?: { min?: number | null; max?: number | null; unit: string };
}
interface Coupling {
	id: string;
	like?: string;
	points?: unknown;
}
/** How a node stands apart from how it rests: turned by `turn` degrees around `about`, slid by `slide` meters. */
export interface Stand {
	turn?: number;
	about?: number[];
	slide: number[];
	scale?: number[];
}
export type Joints = Record<string, number>;

export class Motion {
	readonly joints: Map<string, Joint>;
	readonly #all: Coupling[];

	constructor({ joints, couplings }: { joints: Joint[]; couplings: Coupling[] }) {
		this.joints = new Map(joints.map((one) => [one.id, one]));
		this.#all = couplings.map((one) =>
			one.like ? { ...one, points: couplings.find(({ id }) => id === one.like)?.points } : one
		);
	}

	/** Every joint that follows from these, in degrees or millimeters. `speeds`: per time, such as rpm. */
	follow(given: Joints, speeds = false): Joints {
		return follow(given, { speeds, all: this.#all, joints: this.joints }) as Joints;
	}

	/** Where that puts the nodes, by name. The right side's end in `@right`. */
	pose(given: Joints): Map<string, Stand> {
		const out = new Map<string, Stand>();
		const put = (id: string, by: number) => {
			const { name, only, right } = readId(id) as { name: string; only?: string; right: boolean };
			const joint = this.joints.get(name);
			if (!joint) return;
			(nodesOf(joint) as string[]).forEach((node, nth) => {
				if (only && node !== only) return;
				out.set(right ? `${node}@right` : node, place(joint, by, nth) as Stand);
			});
		};
		for (const [id, by] of Object.entries(this.follow(given))) put(id, by);
		// One door by itself wins over what's said about both.
		for (const [id, by] of Object.entries(given)) put(id, by);
		return out;
	}
}
