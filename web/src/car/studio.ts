/** A dark photo studio: what the paint mirrors, and the floor under the car. */
import {
	BoxGeometry,
	CanvasTexture,
	Color,
	Group,
	Mesh,
	MeshBasicMaterial,
	PlaneGeometry,
	PMREMGenerator,
	Scene,
	type WebGLRenderer
} from 'three';

/** Taken over from car-logger's scene: long strips draw the car's shoulders and roof, low ones its flanks. */
export function studio(renderer: WebGLRenderer) {
	const room = new Scene();
	const box = new BoxGeometry();
	const made: MeshBasicMaterial[] = [];
	const add = (color: string, power: number, size: number[], at: number[]) => {
		const material = new MeshBasicMaterial({
			color: new Color(color).multiplyScalar(power),
			side: 2
		});
		made.push(material);
		const mesh = new Mesh(box, material);
		mesh.scale.fromArray(size);
		mesh.position.fromArray(at);
		room.add(mesh);
	};
	add('#1c2126', 1, [24, 12, 24], [0, 4, 0]);
	add('#0c0e10', 1, [24, 0.1, 24], [0, -1.9, 0]);
	add('#ffffff', 9, [1.1, 0.1, 11], [3.4, 7.5, 0]);
	add('#ffffff', 9, [1.1, 0.1, 11], [-3.4, 7.5, 0]);
	add('#dfeaff', 5, [0.1, 1.1, 14], [11, 2.6, 0]);
	add('#dfeaff', 5, [0.1, 1.1, 14], [-11, 2.6, 0]);
	add('#c8d6e6', 1.1, [0.1, 1.7, 16], [10, -0.9, 0]);
	add('#c8d6e6', 1.1, [0.1, 1.7, 16], [-10, -0.9, 0]);
	add('#c8d6e6', 0.8, [14, 1.7, 0.1], [0, -0.9, 10]);
	add('#c8d6e6', 0.8, [14, 1.7, 0.1], [0, -0.9, -10]);
	add('#ffffff', 5, [9, 1.2, 0.1], [0, 3, 11]);
	add('#ffffff', 5, [9, 1.2, 0.1], [0, 3, -11]);
	const maker = new PMREMGenerator(renderer);
	const target = maker.fromScene(room, 0.012, 0.1, 100, { size: 512 });
	maker.dispose();
	box.dispose();
	for (const one of made) one.dispose();
	return target;
}

/** A pool of light, and the car's soft shadow in it. `set(0)` when the car has come apart and floats. */
export function floor() {
	const group = new Group();
	const patch = (
		wide: number,
		long: number,
		color: string,
		stops: [number, number][],
		order: number
	) => {
		const canvas = document.createElement('canvas');
		canvas.width = canvas.height = 256;
		const context = canvas.getContext('2d')!;
		const gradient = context.createRadialGradient(128, 128, 0, 128, 128, 128);
		for (const [at, alpha] of stops) gradient.addColorStop(at, `rgb(255 255 255 / ${alpha})`);
		context.fillStyle = gradient;
		context.fillRect(0, 0, 256, 256);
		const material = new MeshBasicMaterial({
			map: new CanvasTexture(canvas),
			color,
			transparent: true,
			depthWrite: false,
			toneMapped: false
		});
		const mesh = new Mesh(new PlaneGeometry(wide, long), material);
		mesh.rotation.x = -Math.PI / 2;
		mesh.position.y = 0.001 * order - 0.004;
		mesh.renderOrder = order - 10;
		group.add(mesh);
		return material;
	};
	patch(
		11,
		13,
		'#4a555f',
		[
			[0, 0.7],
			[0.4, 0.42],
			[0.75, 0.11],
			[1, 0]
		],
		1
	);
	const shadow = patch(
		2.7,
		5.7,
		'#000000',
		[
			[0, 0.96],
			[0.55, 0.82],
			[0.8, 0.35],
			[1, 0]
		],
		2
	);
	return {
		group,
		set: (dark: number) => (shadow.opacity = dark),
		dispose() {
			for (const mesh of group.children as Mesh<PlaneGeometry, MeshBasicMaterial>[]) {
				mesh.geometry.dispose();
				mesh.material.map?.dispose();
				mesh.material.dispose();
			}
		}
	};
}
