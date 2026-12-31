/** The detailed car's lamps: its own lamp shapes shine, with the plain car's haze around them and light on the floor. */
import { Color, Group, Mesh, PlaneGeometry, Vector3 } from 'three';
import type { LivingCar } from '../../src/logic/living';
import { blinks, createFloorLight, hazeMaterial, kinds } from '../../src/car/lamps';
import type { Body } from './body';

/** By the plain car's kinds of lamps: which shapes shine, how strongly, and which one the haze is around. */
const lamps: Record<string, { nodes: string[]; shine: [number, number, number]; both?: boolean }> =
	{
		position: {
			nodes: ['headlamp-light-guide', 'daytime-lamp'],
			shine: [3.2, 3.3, 3.5],
			both: true
		},
		low: { nodes: ['headlamp-projector'], shine: [3.4, 3.4, 3.7], both: true },
		high: { nodes: ['headlamp-projector'], shine: [5, 5, 5.4], both: true },
		'fog-front': {
			nodes: ['front-fog-lamp', 'front-fog-lamp-inside'],
			shine: [3.2, 3, 2.6],
			both: true
		},
		'turn-front': {
			nodes: ['front-turn-signal', 'turn-signal-bulb'],
			shine: [4.4, 2.3, 0.9],
			both: true
		},
		'turn-mirror': { nodes: ['mirror-turn-signal'], shine: [6, 3, 0.8], both: true },
		'turn-rear': {
			nodes: ['tail-lamp-clear-cover', 'tail-bulb-turn'],
			shine: [4.4, 2.3, 0.9],
			both: true
		},
		tail: { nodes: ['tail-lamp-red-cover'], shine: [2.6, 1.08, 1.06], both: true },
		brake: { nodes: ['tail-lamp-red-cover'], shine: [3.6, 1.16, 1.1], both: true },
		stop: { nodes: ['high-stop-lamp'], shine: [3, 1.1, 1.08] },
		'fog-rear': { nodes: ['rear-fog-lamp'], shine: [3.6, 1.16, 1.1] },
		reverse: { nodes: ['reversing-lamp', 'tail-bulb-reverse'], shine: [4.5, 4.5, 4.6] }
	};
const dark = new Color(1, 1, 1);
/** White plastic that looks lit in any light, unless it's told that it isn't. */
const frosted = /^(daytime-lamp|headlamp-light-guide)-/;
const unlit = new Color(0.32, 0.33, 0.35);

export function createDetailedLamps({ car }: Body) {
	const group = new Group();
	const square = new PlaneGeometry(1, 1);
	const floor = createFloorLight();
	const all = Object.entries(lamps).flatMap(([name, { nodes, shine, both }]) =>
		(both ? ['left', 'right'] : ['']).flatMap((side) => {
			const names = nodes.map((node) => (side ? `${node}-${side}` : node));
			const center = car.boxOf(new Set(names.slice(0, 1)))?.getCenter(new Vector3());
			if (!center) return [];
			const front = Math.sign(center.z);
			const facing = new Vector3(Math.sign(center.x) * (side ? 0.45 : 0), 0.1, front);
			if (name === 'turn-mirror') facing.set(Math.sign(center.x) * 0.5, 0, 1);
			const kind = kinds[name];
			const haze = new Mesh(square, hazeMaterial(kind, facing.normalize()));
			haze.position.copy(center);
			haze.renderOrder = 30;
			haze.frustumCulled = false;
			haze.visible = false;
			group.add(haze);
			return [{ names, shine: new Color(...shine), kind, side, haze, of: names[0] }];
		})
	);
	/** Those on doors and on the tailgate go with them. */
	const rest = new Map(all.map(({ of }) => [of, car.placeOf(of)]));
	let was = 'nothing yet';
	return {
		group,
		floor: floor.mesh,
		/** `blink` is where the turn signals are in their rhythm, 0 to 1. */
		set({ lamps, turn }: Pick<LivingCar, 'lamps' | 'turn'>, blink: number, shown: boolean) {
			floor.light({ lamps, turn }, blink, shown);
			const levels = all.map(({ kind, side }) =>
				shown ? kind.level(lamps, blinks(turn, side) ? blink : 0) : 0
			);
			const now = levels.join();
			if (now === was) return;
			was = now;
			/** Two kinds may share a shape, like low and high beam. The brighter one wins. */
			const colors = new Map<string, Color>();
			all.forEach(({ names, shine, kind, haze }, k) => {
				const level = levels[k];
				haze.visible = level > 0;
				// Its small shapes don't fill the lens as the plain car's patches do, so the light around them says more.
				haze.material.uniforms.level.value =
					level * kind.haze[1] * (kind.color === '#ff8a10' ? 1.6 : 1);
				for (const name of names) {
					const color = (frosted.test(name) ? unlit : dark).clone();
					color.lerp(shine, Math.min(level, 1.2));
					const other = colors.get(name);
					if (!other || color.r > other.r) colors.set(name, color);
				}
			});
			for (const [name, color] of colors) car.shine([name], color);
		},
		/** After a door or the tailgate moved. */
		follow() {
			for (const { haze, of } of all) {
				const [then, now] = [rest.get(of), car.placeOf(of)];
				if (!then || !now) continue;
				haze.userData.home ??= haze.position.clone();
				haze.position.copy(haze.userData.home).add(now).sub(then);
			}
		},
		dispose() {
			square.dispose();
			floor.dispose();
			for (const { haze } of all) haze.material.dispose();
		}
	};
}
