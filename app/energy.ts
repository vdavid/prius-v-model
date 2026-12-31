/**
 * The hybrid system in the glass car: the car's own engine, motors, inverter, battery, and tank, with the energy between them. The orange cable and
 * the fuel's line are where the real ones are, so the flows follow them.
 */
import {
	Color,
	Group,
	Mesh,
	MeshStandardMaterial,
	Plane,
	Vector3,
	type PerspectiveCamera
} from 'three';
import type { Paint, Part } from '../../src/logic/energy';
import { colorsOf, createFlows, glass, type EnergyPicture, type Paths } from '../../src/car/hybrid';
import type { Anchor } from '../../src/car/labels';
import type { Body } from './body';

/** In the car's own places: `docs/research/hybrid-view.md` says how they were found for the plain one. */
const paths: Paths = {
	'tank-engine': [
		{
			hidden: true,
			points: [
				[-0.12, 0.34, -0.5],
				[-0.2, 0.24, -0.1],
				[-0.2, 0.23, 0.5],
				[-0.24, 0.3, 0.98],
				[-0.28, 0.5, 1.15],
				[-0.28, 0.66, 1.32]
			]
		}
	],
	'engine-gears': [
		{
			points: [
				[-0.32, 0.46, 1.57],
				[0, 0.42, 1.57],
				[0.24, 0.42, 1.57]
			]
		}
	],
	'engine-generator': [
		{
			points: [
				[-0.34, 0.46, 1.57],
				[-0.1, 0.43, 1.57],
				[0.12, 0.42, 1.57]
			]
		}
	],
	'generator-inverter': [
		{
			points: [
				[0.13, 0.55, 1.6],
				[0.15, 0.68, 1.66],
				[0.22, 0.78, 1.64],
				[0.32, 0.82, 1.58]
			]
		}
	],
	'inverter-battery': [
		{
			points: [
				[0.36, 0.76, 1.36],
				[0.3, 0.62, 1.16],
				[0.18, 0.42, 0.98],
				[0.07, 0.32, 0.75],
				[0, 0.42, 0.5]
			]
		}
	],
	'inverter-motor': [
		{
			points: [
				[0.46, 0.78, 1.66],
				[0.5, 0.68, 1.7],
				[0.48, 0.56, 1.66],
				[0.42, 0.48, 1.6]
			]
		}
	],
	'gears-wheels': [
		{
			points: [
				[0.3, 0.42, 1.55],
				[0.32, 0.34, 1.44],
				[0.45, 0.32, 1.42],
				[0.72, 0.32, 1.4]
			]
		},
		{
			hidden: true,
			points: [
				[0.3, 0.42, 1.55],
				[0.28, 0.34, 1.44],
				[0.1, 0.32, 1.42],
				[-0.72, 0.32, 1.4]
			]
		}
	]
};

/** The motors' turning parts get theirs from `shafts.ts`, by their own readings. What gets a color with each part, and where its name points: at the middle of the first one, moved by so many meters. */
const parts: Record<
	Exclude<Part, 'wheels'>,
	{ text: string; lit: string[]; up: number; strong: number }
> = {
	engine: { text: 'Engine', lit: ['engine-cover', 'head-cover'], up: 0.03, strong: 1.1 },
	inverter: { text: 'Inverter', lit: ['inverter-lid', 'inverter-guard'], up: 0.03, strong: 0.7 },
	motor: { text: 'Motor', lit: ['motor-stator'], up: 0.08, strong: 0.7 },
	generator: {
		text: 'Generator',
		lit: ['generator-stator'],
		up: 0,
		strong: 0.7
	},
	battery: { text: 'Battery', lit: [], up: 0.08, strong: 0 },
	tank: { text: 'Fuel', lit: [], up: 0.06, strong: 0 }
};
/** Off, so that one sees what works inside. */
const covers = [
	'transaxle-case',
	'transaxle-rear-cover',
	'transaxle-housing',
	'transaxle-generator-cover',
	'transaxle-case-bolts',
	'transaxle-cover-bolts',
	'transaxle-generator-cover-bolts',
	'case-top',
	'case-front',
	'case-side-left',
	'case-side-right',
	'case-nose-left',
	'case-nose-right',
	'plug-cover',
	'busbar-lid',
	'air-channel-left',
	'air-channel-right',
	'duct-left',
	'duct-right',
	'frame-upper',
	'busbars-upper-left',
	'busbars-upper-right',
	'ecu',
	'wiring',
	'fuel-tank',
	'fuel-tank-shield'
];

export function createEnergy(body: Body) {
	const { car } = body;
	const group = new Group();
	const flows = createFlows(paths);
	group.add(flows.group);
	const owned: { dispose(): void }[] = [flows];

	// The tank is glass, and the fuel in it is the same shape once more, cut off at its level.
	const shell = glass('#c9d2d9', 0.1, 0.55, 1.6);
	const surface = new Plane(new Vector3(0, -1, 0), 0);
	const fuel = new MeshStandardMaterial({
		color: '#c98a35',
		roughness: 0.25,
		side: 2,
		clippingPlanes: [surface]
	});
	owned.push(shell, fuel);
	const own = new Set(['fuel-tank']);
	const tank = car.boxOf(own)!;
	const middle = tank.getCenter(new Vector3());
	const inTank: Mesh[] = [];
	for (const { geometry, matrix } of car.drawnOf('fuel-tank')) {
		for (const material of [fuel, shell]) {
			const mesh = new Mesh(geometry, material);
			mesh.matrixAutoUpdate = false;
			mesh.matrix.copy(matrix);
			mesh.renderOrder = material === shell ? 3 : 0;
			if (material === fuel) {
				// A little smaller, so it doesn't fight with the wall.
				mesh.matrix.premultiply(mesh.matrix.clone().makeTranslation(middle.clone().negate()));
				mesh.matrix.premultiply(mesh.matrix.clone().makeScale(0.97, 0.94, 0.97));
				mesh.matrix.premultiply(mesh.matrix.clone().makeTranslation(middle));
				inTank.push(mesh);
			}
			group.add(mesh);
		}
	}

	const at = Object.fromEntries(
		Object.entries(parts).map(([part, { lit, up }]) => {
			const names =
				part === 'battery' ? body.under(['battery']) : part === 'tank' ? own : body.under(lit);
			const box = car.boxOf(names);
			const center = box?.getCenter(new Vector3()) ?? new Vector3();
			if (box) center.y = box.max.y - 0.02 + (up ? 0 : -0.05);
			return [part, center];
		})
	) as Record<keyof typeof parts, Vector3>;
	const cellNames = body.nodesOf('hybrid-battery').filter((name) => /^cell-\d-\d$/.test(name));
	// From the rear to the front, as the plain car's slabs.
	cellNames.sort((a, b) => (car.placeOf(a)?.z ?? 0) - (car.placeOf(b)?.z ?? 0));

	let picture: EnergyPicture = { flows: {}, lit: {}, kw: 0 };
	let painted = '';
	const plain = new Color(1, 1, 1);
	const light = (paint: Paint | undefined, strong: number) => {
		if (!paint) return plain;
		// Above 1, a color is light of its own.
		return new Color(colorsOf(paint)[0]).multiplyScalar(strong).addScalar(1);
	};
	function paint() {
		const { lit, charge } = picture;
		const full = charge === undefined ? 0 : Math.round(charge * cellNames.length);
		const key = JSON.stringify([lit, full]);
		if (key === painted) return;
		painted = key;
		for (const [part, { lit: names, strong }] of Object.entries(parts)) {
			const tone = lit[part as Part];
			if (names.length) car.shine(names, light(tone, strong * 0.35));
		}
		cellNames.forEach((name, k) =>
			car.shine(
				[name],
				k < full ? light(lit.battery ?? undefined, 0.8) : new Color(0.55, 0.57, 0.6)
			)
		);
	}

	const spot = new Vector3();
	return {
		group,
		/** What the glass car leaves out besides its layers. */
		covers,
		set(next: EnergyPicture, jump: boolean) {
			picture = next;
			flows.set(next, jump);
			const level = Math.min(1, Math.max(0, next.fuel ?? 0));
			for (const mesh of inTank) mesh.visible = level > 0.01;
			surface.constant = tank.min.y + 0.01 + (tank.max.y - tank.min.y - 0.03) * level;
			paint();
		},
		/** Everything back to its own color, for the painted car. */
		leave() {
			painted = '';
			for (const { lit } of Object.values(parts)) if (lit.length) car.shine(lit, plain);
			for (const name of cellNames) car.shine([name], plain);
		},
		step: flows.step,
		flowing: flows.flowing,
		anchors(camera: PerspectiveCamera, width: number, height: number, azimuth: number): Anchor[] {
			return Object.entries(parts).map(([part, { text }]) => {
				const from = at[part as keyof typeof parts];
				spot.copy(from).project(camera);
				return {
					text,
					lit: !!picture.lit[part as Part],
					side: Math.sign(from.x * Math.cos(azimuth)) || 1,
					x: ((spot.x + 1) / 2) * width,
					y: ((1 - spot.y) / 2) * height
				};
			});
		},
		dispose() {
			for (const item of owned) item.dispose();
		}
	};
}
export type Energy = ReturnType<typeof createEnergy>;
