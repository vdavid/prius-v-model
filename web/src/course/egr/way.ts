/** The gas on its way, and the soot in it, drawn over the car's own parts. */
import { Color, InstancedMesh, Matrix4, MeshBasicMaterial, SphereGeometry, Vector3 } from 'three';
import { COLD, DISC, gasOf, HOT, WAYS } from '../../../../blender/gas-way.mjs';
import type { Stage } from '../../lab/stage';
import { AWAY, COLORS } from './gas';

const [MANY, WAITING, SOOT] = [260, 46, 620];
/** The same numbers each time, so that nothing jumps. */
const dice = (k: number) => {
	const v = Math.sin(k * 127.1 + 311.7) * 43758.5453;
	return v - Math.floor(v);
};
export interface State {
	load: number;
	temp: number;
	soot: number;
}

export class Way {
	#gas = new InstancedMesh(new SphereGeometry(0.0034, 10, 8), new MeshBasicMaterial(), MANY);
	#still = new InstancedMesh(new SphereGeometry(0.0034, 10, 8), new MeshBasicMaterial(), WAITING);
	#soot = new InstancedMesh(
		new SphereGeometry(0.0038, 8, 6),
		new MeshBasicMaterial({ color: COLORS.soot }),
		SOOT
	);
	#far = Array.from({ length: MANY }, (_, k) => dice(k));
	#stage: Stage;
	#state: State = { load: 0, temp: 90, soot: 0 };
	/** Set at once and eased to, so that a slider's jump doesn't make the gas jump. */
	#flow = 0;
	#run = true;
	readonly #hot = new Color(COLORS.hot);
	readonly #cool = new Color(COLORS.cool);

	constructor(stage: Stage) {
		this.#stage = stage;
		for (const mesh of [this.#soot, this.#still, this.#gas]) {
			mesh.frustumCulled = false;
			stage.inside.add(mesh);
		}
		const [at, spin] = [new Vector3(), new Matrix4()];
		for (let k = 0; k < SOOT; k++) {
			const way = WAYS[k % 4];
			at.set(...this.#beside(way.at(HOT + dice(k + 900) * (way.long - HOT - 0.06)), k, 1));
			this.#soot.setMatrixAt(k, spin.makeTranslation(at).scale(at.setScalar(0.6 + dice(k + 77))));
		}
		const { car } = stage;
		car?.setOff(car.names().filter((name) => AWAY.test(name)));
		stage.onframe = (ms) => this.#step(ms);
		this.set(this.#state, true);
	}
	/** A place near the way's middle, or at its wall. */
	#beside([x, y, z]: number[], k: number, wall = 0): [number, number, number] {
		const turn = dice(k + 31) * Math.PI * 2;
		const r = 0.0065 * (wall || Math.sqrt(dice(k + 57)));
		return [x + r * Math.cos(turn), y + r * Math.sin(turn), z + r * Math.sin(turn * 3) * 0.7];
	}
	set(state: State, run: boolean) {
		this.#state = state;
		this.#run = run;
		const { open } = gasOf(state);
		this.#stage.pose({ 'egr-valve-rotor-turn': 360 * open });
		this.#soot.count = Math.round((SOOT * state.soot) / 100);
		if (!run) this.#flow = gasOf(state).share;
		this.#lay(0);
		this.#stage.invalidate();
	}
	#lay(ms: number) {
		const matrix = new Matrix4();
		const color = new Color();
		const shown = Math.round((MANY * this.#flow) / 15);
		this.#gas.count = shown;
		for (let k = 0; k < shown; k++) {
			const way = WAYS[k % 4];
			this.#far[k] = (this.#far[k] + (ms / 5200) * (0.8 + 0.4 * dice(k + 5))) % 1;
			const far = this.#far[k] * way.long;
			this.#gas.setMatrixAt(k, matrix.makeTranslation(...this.#beside(way.at(far), k)));
			const cooled = Math.min(Math.max((far - HOT) / (COLD - HOT), 0), 1);
			this.#gas.setColorAt(k, color.copy(this.#hot).lerp(this.#cool, cooled));
		}
		// With the valve shut, some gas stands in front of it.
		this.#still.count = this.#flow < 1 ? WAITING : 0;
		for (let k = 0; k < this.#still.count; k++) {
			const far = dice(k + 400) * (DISC - 0.012);
			this.#still.setMatrixAt(k, matrix.makeTranslation(...this.#beside(WAYS[0].at(far), k)));
			this.#still.setColorAt(k, color.copy(this.#hot).lerp(this.#cool, far > HOT ? 0.35 : 0));
		}
		for (const mesh of [this.#gas, this.#still]) {
			mesh.instanceMatrix.needsUpdate = true;
			if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
		}
	}
	#step(ms: number) {
		if (!this.#run) return false;
		const goal = gasOf(this.#state).share;
		this.#flow += (goal - this.#flow) * (1 - Math.exp(-ms / 450));
		if (this.#flow < 0.05 && goal === 0) {
			if (!this.#flow) return false;
			this.#flow = 0;
		}
		this.#lay(ms);
		return true;
	}
	dispose() {
		for (const mesh of [this.#gas, this.#still, this.#soot]) {
			mesh.geometry.dispose();
			(mesh.material as MeshBasicMaterial).dispose();
			mesh.dispose();
		}
	}
}
