/**
 * What the driver sees in the inner mirror and in the left door mirror. A mirror is a window: whoever looks into it sees what an eye behind it would
 * see through it. So each gets a camera at that eye, whose picture is exactly as wide as the glass, and the glass shows that picture. Left and right
 * come out swapped by themselves.
 *
 * The right door mirror is some 60 degrees to the side from the driver's eyes, which no picture here is wide enough for.
 */
import {
	BufferAttribute,
	BufferGeometry,
	Matrix4,
	Mesh,
	PerspectiveCamera,
	SRGBColorSpace,
	ShaderMaterial,
	Vector3,
	WebGLRenderTarget,
	type Material,
	type WebGLRenderer
} from 'three';
import type { Car } from '../../car/car';
import type { Joints, Motion } from '../../car/motion';

interface Look {
	name: 'look-inner-mirror' | 'mirror-glass-left';
	/** Where the driver has turned it, as what's seen in its middle: a way from the glass, in the car. */
	at: Vector3;
	/** How strongly the glass bulges, as a radius in meters. The door mirror's is the model's (`plate` in assemblies/door-mirrors/build.py). */
	bulge: number;
	/** The picture's size, about what the glass has on a sharp screen. */
	pixels: [number, number];
	/** How much of the light comes back. */
	gives: number;
	/** Where the line is beyond which the real glass bulges more, 0 to 1 across. */
	line: number;
}
const LOOKS: Look[] = [
	{
		// To the middle of the rear window.
		name: 'look-inner-mirror',
		at: new Vector3(0, -0.028, -1),
		bulge: Infinity,
		pixels: [672, 160],
		gives: 0.92,
		line: 9
	},
	{
		// So that the car's own side has the inner quarter of it.
		name: 'mirror-glass-left',
		at: new Vector3(0.115, -0.045, -1),
		bulge: 1.4,
		pixels: [288, 208],
		gives: 0.85,
		line: 0.79
	}
];
/** How far the picture lies above the model's own glass, whose coarse versions are off by a bit. */
const ABOVE = 0.0015;
/** How dark the rear window is in the inner mirror. In our model it hides six sevenths, and at night nothing would be left to see. */
const TINT = 0.18;
const UP = new Vector3(0, 1, 0);

interface Mirror {
	look: Look;
	glass: Mesh<BufferGeometry, ShaderMaterial>;
	target: WebGLRenderTarget;
	camera: PerspectiveCamera;
	/** The camera, in the car. It never moves there. */
	place: Matrix4;
	corners: Vector3[];
}

/** As often as `every` says, on a device that keeps up. */
export const OFTEN = matchMedia('(pointer: coarse)').matches ? 2 : 1;

export class Mirrors {
	/** How they have to be turned: joints for the car, always. */
	readonly joints: Joints;
	/** Every so many frames, one of them has its turn, so each gets a new picture half as often. With 0 they're off. */
	every = OFTEN;
	readonly #all: Mirror[] = [];
	readonly #car: Car;
	#count = 0;

	/** `eye` is the driver's, in the car. */
	constructor(car: Car, motion: Motion, eye: Vector3) {
		this.#car = car;
		const [inner, left] = LOOKS.map(({ name, at }) => {
			const { middle, normal } = glassOf(car, name);
			// Halfway between the eye and what it should show.
			const to = eye.clone().sub(middle).normalize().add(at.clone().normalize()).normalize();
			return { normal, to };
		});
		// The inner one turns on a ball, for which the parts list has no axis.
		const about = inner.normal.clone().cross(inner.to).normalize();
		motion.joints.set('inner-mirror-aim', {
			id: 'inner-mirror-aim',
			part: 'inner-mirror',
			node: 'inner-mirror',
			joint: 'turn',
			axis: { value: about.toArray() }
		} as never);
		const degrees = 180 / Math.PI;
		this.joints = {
			'inner-mirror-aim': inner.normal.angleTo(inner.to) * degrees,
			'door-mirror-glass-swing/mirror-glass-plate-left':
				(Math.asin(-left.to.x) - Math.asin(-left.normal.x)) * degrees,
			'door-mirror-glass-tilt/mirror-ball-left': Math.atan2(left.to.y, -left.to.z) * degrees
		};
		car.setJoints(this.joints);
		for (const look of LOOKS) this.#all.push(mirror(car, look, eye));
		car.group.add(...this.#all.map(({ glass }) => glass));
	}

	/** Whether they show anything: not from outside, and not on a device that's too slow for it. */
	set on(on: boolean) {
		for (const { glass } of this.#all) glass.visible = on && this.every > 0;
		if (!on) this.#count = 0;
	}
	get on() {
		return this.#all[0].glass.visible;
	}

	/**
	 * Takes a new picture for the one whose turn it is, if `seen` has it in sight, or for all of them at first. `draw` draws what's behind the car, and gets the camera and
	 * the picture's height.
	 */
	step(
		renderer: WebGLRenderer,
		seen: PerspectiveCamera,
		draw: (camera: PerspectiveCamera, tall: number) => void
	) {
		if (!this.on) return;
		const first = !this.#count;
		if (this.#count++ % this.every) return;
		const { group } = this.#car;
		group.updateWorldMatrix(true, false);
		const inSight = ({ corners }: Mirror) =>
			corners.some((corner) => {
				const { x, y, z } = spot.copy(corner).applyMatrix4(group.matrixWorld).project(seen);
				return Math.abs(x) < 1 && Math.abs(y) < 1 && z < 1;
			});
		const next = Math.floor(this.#count / this.every) % this.#all.length;
		const now = this.#all.filter((one, k) => first || (k === next && inSight(one)));
		if (!now.length) return;
		const tinted = this.#car.materialOf('glass-tinted');
		const was = tinted?.opacity ?? 1;
		for (const { glass } of this.#all) glass.visible = false;
		if (tinted) tinted.opacity = TINT;
		for (const { camera, place, target } of now) {
			camera.matrixWorld.multiplyMatrices(group.matrixWorld, place);
			camera.matrixWorldInverse.copy(camera.matrixWorld).invert();
			camera.position.setFromMatrixPosition(camera.matrixWorld);
			renderer.setRenderTarget(target);
			draw(camera, target.height);
		}
		renderer.setRenderTarget(null);
		if (tinted) tinted.opacity = was;
		for (const { glass } of this.#all) glass.visible = true;
	}
	/** The glasses' corners in the car, for whoever wants to know where they are. */
	get corners() {
		return this.#all.map(({ look, corners }) => ({ name: look.name, corners }));
	}
	dispose() {
		for (const { glass, target } of this.#all) {
			glass.removeFromParent();
			glass.geometry.dispose();
			glass.material.dispose();
			target.dispose();
		}
	}
}

/** The side of the glass that one looks into, as corners of triangles in the car, with its middle and where it faces. */
function glassOf(car: Car, name: string) {
	const at: Vector3[] = [];
	const normal = new Vector3();
	for (const { geometry, matrix, material } of car.drawnOf(name)) {
		if ((material as Material).name !== 'chrome') continue;
		const flat = geometry.index ? geometry.toNonIndexed() : geometry;
		const from = flat.getAttribute('position');
		for (let k = 0; k < from.count; k += 3) {
			const [a, b, c] = [0, 1, 2].map((i) =>
				new Vector3().fromBufferAttribute(from, k + i).applyMatrix4(matrix)
			);
			const faces = b.clone().sub(a).cross(spot.copy(c).sub(a));
			// All else is its back, and its rim.
			if (faces.z > -0.8 * faces.length()) continue;
			normal.add(faces);
			at.push(a, b, c);
		}
	}
	normal.normalize();
	const middle = at.reduce((sum, one) => sum.add(one), new Vector3()).divideScalar(at.length || 1);
	return { at, normal, middle };
}

function mirror(car: Car, look: Look, eye: Vector3): Mirror {
	const { at, normal, middle } = glassOf(car, look.name);
	const right = normal.clone().cross(UP).normalize();
	const up = right.clone().cross(normal);
	const [us, vs] = [right, up].map((axis) => at.map((one) => spot.copy(one).sub(middle).dot(axis)));
	const [l, r, b, t] = [Math.min(...us), Math.max(...us), Math.min(...vs), Math.max(...vs)];

	const geometry = new BufferGeometry();
	const raised = at.flatMap((one) => spot.copy(one).addScaledVector(normal, ABOVE).toArray());
	geometry.setAttribute('position', new BufferAttribute(new Float32Array(raised), 3));
	const uv = us.flatMap((u, k) => [(u - l) / (r - l), (vs[k] - b) / (t - b)]);
	geometry.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));

	const target = new WebGLRenderTarget(...look.pixels, { samples: 4 });
	// Like this, three.js treats it as the page's own picture: the same tones, and no second set of shaders, which would take seconds to make.
	Object.assign(target, { isXRRenderTarget: true });
	target.texture.colorSpace = SRGBColorSpace;
	target.texture.internalFormat = 'RGBA8';
	const material = new ShaderMaterial({
		uniforms: {
			map: { value: target.texture },
			gives: { value: look.gives },
			line: { value: look.line }
		},
		vertexShader: `varying vec2 at;
			void main() {
				at = uv;
				gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
			}`,
		fragmentShader: `varying vec2 at;
			uniform sampler2D map;
			uniform float gives, line;
			void main() {
				float thin = smoothstep(0.004, 0.001, abs(at.x - line + 0.08 * (at.y - 0.5)));
				gl_FragColor = vec4(texture2D(map, at).rgb * gives * (1.0 - 0.6 * thin), 1.0);
			}`
	});
	const glass = new Mesh(geometry, material);
	glass.visible = false;

	// The eye behind the glass: as far as the real one is before it, and closer behind a bulging one, which so shows more.
	const way = middle.clone().sub(eye);
	const far = way.length();
	const behind = 1 / (1 / far + 2 / look.bulge);
	const goes = way.divideScalar(far).reflect(normal);
	const back = middle.clone().addScaledVector(goes, -behind);
	const place = new Matrix4().makeBasis(right, up, normal.clone().negate()).setPosition(back);
	const off = middle.clone().sub(back);
	const [x, y, deep] = [off.dot(right), off.dot(up), off.dot(normal)];
	// It begins at the glass, so nothing between it and that eye is in the way.
	const near = deep + 0.003;
	const scale = near / deep;
	const camera = new PerspectiveCamera((Math.atan((t - b) / 2 / deep) * 360) / Math.PI);
	camera.matrixAutoUpdate = camera.matrixWorldAutoUpdate = false;
	camera.near = near;
	camera.far = 600;
	camera.projectionMatrix.makePerspective(
		(x + l) * scale,
		(x + r) * scale,
		(y + t) * scale,
		(y + b) * scale,
		near,
		camera.far
	);
	camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
	const corners = [l, r].flatMap((u) =>
		[b, t].map((v) => middle.clone().addScaledVector(right, u).addScaledVector(up, v))
	);
	return { look, glass, target, camera, place, corners };
}
const spot = new Vector3();
