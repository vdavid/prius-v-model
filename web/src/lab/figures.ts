/** Plain figures for people and luggage, and a dot for the middle of the weight. */
import {
	BoxGeometry,
	CapsuleGeometry,
	Group,
	Mesh,
	MeshBasicMaterial,
	MeshStandardMaterial,
	DirectionalLight,
	HemisphereLight,
	SphereGeometry,
	type BufferGeometry
} from 'three';

type At = [number, number, number];

export class Figures {
	readonly group = new Group();
	readonly #people = new Map<string, Group>();
	readonly #boxes: [Mesh, Mesh];
	readonly #middle: Mesh;
	readonly #made: BufferGeometry[] = [];
	readonly #body = new MeshStandardMaterial({ color: '#b9c6d2', roughness: 0.7 });
	readonly #cloth = new MeshStandardMaterial({ color: '#7d8a96', roughness: 0.8 });
	readonly #dot = new MeshBasicMaterial({ color: '#ffb547', depthTest: false });

	constructor(seats: { id: string; at: At }[], trunk: At, roof: At) {
		const keep = <T extends BufferGeometry>(one: T) => (this.#made.push(one), one);
		const chest = keep(new CapsuleGeometry(0.125, 0.3, 6, 16));
		const head = keep(new SphereGeometry(0.1, 20, 14));
		const thigh = keep(new CapsuleGeometry(0.07, 0.36, 4, 12));
		const shin = keep(new CapsuleGeometry(0.052, 0.34, 4, 12));
		for (const { id, at } of seats) {
			const one = new Group();
			const add = (shape: BufferGeometry, [x, y, z]: At, lean: number, cloth = true) => {
				const mesh = new Mesh(shape, cloth ? this.#cloth : this.#body);
				mesh.position.set(x, y, z);
				mesh.rotation.x = lean;
				one.add(mesh);
			};
			add(chest, [0, 0.15, -0.13], -0.35);
			add(head, [0, 0.52, -0.24], 0, false);
			for (const side of [-0.09, 0.09]) {
				add(thigh, [side, -0.09, 0.16], 1.45);
				add(shin, [side, -0.28, 0.42], -0.35);
			}
			one.position.set(...at);
			this.#people.set(id, one);
			this.group.add(one);
		}
		const box = keep(new BoxGeometry(1, 1, 1));
		this.#boxes = [new Mesh(box, this.#body), new Mesh(box, this.#body)];
		this.#boxes[0].position.set(...trunk);
		this.#boxes[1].position.set(...roof);
		this.#middle = new Mesh(keep(new SphereGeometry(0.045, 24, 16)), this.#dot);
		this.#middle.renderOrder = 60;
		const sun = new DirectionalLight('#ffffff', 1.8);
		sun.position.set(2, 4, 3);
		this.group.add(
			...this.#boxes,
			this.#middle,
			sun,
			new HemisphereLight('#dfe8f2', '#20262c', 1.2)
		);
	}
	set({
		people,
		luggage,
		roof,
		middle
	}: {
		people: string[];
		luggage: number;
		roof: number;
		middle: At;
	}) {
		for (const [id, one] of this.#people) one.visible = people.includes(id);
		// Packed tight, that's 350 kg in a cubic meter.
		[luggage, roof].forEach((kg, k) => {
			const box = this.#boxes[k];
			box.visible = kg > 0;
			const [wide, long] = k ? [0.8, 1.3] : [0.95, 0.62];
			box.scale.set(wide, Math.max(kg / 350 / wide / long, 0.05), long);
			box.position.y = (k ? 1.6 : 0.62) + box.scale.y / 2;
		});
		this.#middle.position.set(...middle);
	}
	dispose() {
		for (const one of this.#made) one.dispose();
		for (const one of [this.#body, this.#cloth, this.#dot]) one.dispose();
	}
}
