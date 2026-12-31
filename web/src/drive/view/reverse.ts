/**
 * The reversing camera's picture, on the car's center screen and over the view from behind. One camera takes one flat picture, and a shader bends it like
 * the lens does. The lens and the lines are in `../reverse.ts`.
 */
import {
	CanvasTexture,
	Matrix4,
	Mesh,
	NoColorSpace,
	OrthographicCamera,
	PerspectiveCamera,
	PlaneGeometry,
	Scene,
	ShaderMaterial,
	SRGBColorSpace,
	Vector2,
	Vector3,
	WebGLRenderTarget,
	type WebGLRenderer
} from 'three';
import type { Car } from '../../car/car';
import { toward } from '../random';
import { AHEAD, EYE, LENS, lines, REACH, RIGHT, seenAt, SHAPE, UP, type Line } from '../reverse';

/** The flat picture's size: finer than the bent one, whose middle takes little of it. */
const PIXELS = [1024, Math.round((1024 * REACH.high) / REACH.side)] as const;
/** Seconds until it's there, or gone. */
const FADES = 0.3;
const COLORS: Record<Line['kind'], string> = {
	path: '#3f7dff',
	middle: '#3f7dff',
	near: '#ff3226',
	far: '#3f7dff'
};
/** Such a camera sees more in the dark than an eye does. */
const GAIN = 2.4;

/** The guide lines, once. */
function drawn() {
	const canvas = document.createElement('canvas');
	const [wide, high] = [1024, Math.round(1024 / SHAPE)];
	[canvas.width, canvas.height] = [wide, high];
	const pen = canvas.getContext('2d')!;
	pen.lineCap = pen.lineJoin = 'round';
	for (const [thick, dark] of [
		[13, true],
		[8, false]
	] as const)
		for (const { kind, points } of lines()) {
			pen.beginPath();
			for (const [x, y] of points.flatMap((one) => [seenAt(one) ?? []]))
				if (x !== undefined) pen.lineTo(((x + 1) / 2) * wide, ((1 - y!) / 2) * high);
			pen.strokeStyle = dark ? 'rgb(5 8 14 / 0.4)' : COLORS[kind];
			pen.lineWidth = thick;
			pen.stroke();
		}
	const texture = new CanvasTexture(canvas);
	// Both are already as a screen wants them.
	texture.colorSpace = NoColorSpace;
	texture.generateMipmaps = true;
	texture.anisotropy = 4;
	return texture;
}

export class Reverse {
	/** A new picture every so many frames. With 0 it's off. */
	every = 2;
	/** 0 to 1: how far it has come up. */
	shown = 0;
	readonly #target = new WebGLRenderTarget(...PIXELS, { samples: 4 });
	readonly #lines = drawn();
	readonly #camera = new PerspectiveCamera((Math.atan(REACH.high) * 360) / Math.PI);
	readonly #place = new Matrix4()
		.makeBasis(new Vector3(...RIGHT), new Vector3(...UP), new Vector3(...AHEAD).negate())
		.setPosition(...EYE);
	readonly #car: Car;
	/** On the center screen, and over the page's picture. */
	readonly #screen?: Mesh<PlaneGeometry, ShaderMaterial>;
	readonly #flat = new Scene();
	readonly #sheet: Mesh<PlaneGeometry, ShaderMaterial>;
	readonly #eye = new OrthographicCamera(-1, 1, 1, -1, 0, 1);
	#count = 0;

	constructor(car: Car) {
		this.#car = car;
		// As in the mirrors: like this, three.js uses the page's own shaders for it.
		Object.assign(this.#target, { isXRRenderTarget: true });
		this.#target.texture.colorSpace = SRGBColorSpace;
		this.#target.texture.internalFormat = 'RGBA8';
		const camera = this.#camera;
		camera.matrixAutoUpdate = camera.matrixWorldAutoUpdate = false;
		camera.aspect = PIXELS[0] / PIXELS[1];
		// Beyond the plate and the strip around it, which our model has a bit too close to the lens.
		camera.near = 0.16;
		camera.far = 600;
		camera.updateProjectionMatrix();

		this.#sheet = new Mesh(new PlaneGeometry(2, 2), this.#material(false));
		this.#sheet.frustumCulled = false;
		this.#flat.add(this.#sheet);
		const label = car.sheetOf('screen-radio');
		if (!label) return;
		const own = label.geometry.clone() as PlaneGeometry;
		// Its places on the label go from the top down, and may be a part of a larger picture.
		const uv = own.getAttribute('uv');
		const all = Array.from({ length: uv.count }, (_, k) => [uv.getX(k), uv.getY(k)]);
		const [us, vs] = [all.map(([u]) => u), all.map(([, v]) => v)];
		const [l, r, t, b] = [Math.min(...us), Math.max(...us), Math.min(...vs), Math.max(...vs)];
		all.forEach(([u, v], k) => uv.setXY(k, (u - l) / (r - l), 1 - (v - t) / (b - t)));
		this.#screen = new Mesh(own, this.#material(true));
		this.#screen.visible = false;
		this.#screen.renderOrder = 12;
		label.add(this.#screen);
	}
	#material(inCar: boolean) {
		return new ShaderMaterial({
			transparent: true,
			depthTest: inCar,
			depthWrite: false,
			polygonOffset: inCar,
			polygonOffsetFactor: -4,
			polygonOffsetUnits: -4,
			uniforms: {
				map: { value: this.#target.texture },
				lines: { value: this.#lines },
				shown: { value: 0 },
				lens: { value: new Vector2(LENS.side, LENS.high).multiplyScalar(Math.PI / 180) },
				reach: { value: new Vector2(REACH.side, REACH.high) },
				size: { value: new Vector2(1, 1) },
				round: { value: 0 }
			},
			vertexShader: `varying vec2 at;
				void main() {
					at = uv;
					gl_Position = ${inCar ? 'projectionMatrix * modelViewMatrix * vec4(position, 1.0)' : 'vec4(position.xy, 0.0, 1.0)'};
				}`,
			fragmentShader: `varying vec2 at;
				uniform sampler2D map, lines;
				uniform vec2 lens, reach, size;
				uniform float shown, round;
				void main() {
					vec2 way = (at * 2.0 - 1.0) * lens;
					float angle = max(length(way), 1e-4);
					vec2 flat_ = way / angle * tan(angle) / reach;
					// Left and right are swapped here.
					vec3 seen = texture2D(map, vec2(-flat_.x, flat_.y) * 0.5 + 0.5).rgb;
					vec4 line = texture2D(lines, at);
					vec2 off = abs(at - 0.5) * size - 0.5 * size + round;
					float edge = 1.0 - smoothstep(-0.7, 0.7, length(max(off, 0.0)) - round);
					gl_FragColor = vec4(mix(seen, line.rgb, line.a), shown * (round > 0.0 ? edge : 1.0));
				}`
		});
	}

	/** Fades it in or out, and takes a new picture when it's time. `draw` draws what's behind the car. */
	step(
		renderer: WebGLRenderer,
		on: boolean,
		inside: boolean,
		seconds: number,
		draw: (camera: PerspectiveCamera, tall: number) => void
	) {
		this.shown = toward(this.shown, on && this.every ? 1 : 0, seconds / FADES);
		if (this.#screen) {
			this.#screen.visible = this.shown > 0 && inside;
			this.#screen.material.uniforms.shown.value = this.shown;
		}
		if (!this.shown) {
			this.#count = 0;
			return;
		}
		if (!this.every || this.#count++ % this.every) return;
		const { group } = this.#car;
		group.updateWorldMatrix(true, false);
		const camera = this.#camera;
		camera.matrixWorld.multiplyMatrices(group.matrixWorld, this.#place);
		camera.matrixWorldInverse.copy(camera.matrixWorld).invert();
		camera.position.setFromMatrixPosition(camera.matrixWorld);
		const exposure = renderer.toneMappingExposure;
		renderer.toneMappingExposure = GAIN;
		renderer.setRenderTarget(this.#target);
		draw(camera, this.#target.height);
		renderer.setRenderTarget(null);
		renderer.toneMappingExposure = exposure;
	}
	/** Over the page's picture, in the part that's set as the viewport, whose size that is in pixels. */
	over(renderer: WebGLRenderer, wide: number, high: number, round: number) {
		const { uniforms } = this.#sheet.material;
		uniforms.shown.value = this.shown;
		uniforms.size.value.set(wide, high);
		uniforms.round.value = round;
		const clears = renderer.autoClear;
		renderer.autoClear = false;
		renderer.render(this.#flat, this.#eye);
		renderer.autoClear = clears;
	}
	dispose() {
		this.#target.dispose();
		this.#lines.dispose();
		this.#sheet.geometry.dispose();
		this.#sheet.material.dispose();
		this.#screen?.geometry.dispose();
		this.#screen?.material.dispose();
		this.#screen?.removeFromParent();
	}
}
