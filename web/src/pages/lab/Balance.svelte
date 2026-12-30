<script lang="ts">
	import { untrack } from 'svelte';
	import { gate, stand, swing, type Load } from '../../lab/balance';
	import { lab } from '../../lab/data';
	import type { Look, Stage } from '../../lab/stage';
	import View from '../../lab/View.svelte';
	import { thousands } from '../../words';

	const SIDE: Look = { from: [6.6, 1.5, 0.9], at: [0, 0.7, 0] };
	const REAR: Look = { from: [4.2, 1.9, -5.4], at: [0, 1.05, -1.6] };
	const found = lab.balance;

	/** Around each seat's hinge in frame/points.json: a sitting person's middle is a bit above and ahead of it. A guess. */
	const SEATS: { id: string; name: string; at: Load['at'] }[] = [
		{ id: 'driver', name: 'Driver', at: [0.37, 0.71, 0.08] },
		{ id: 'front', name: 'Front', at: [-0.37, 0.71, 0.08] },
		{ id: 'left', name: 'Middle left', at: [0.42, 0.79, -0.74] },
		{ id: 'center', name: 'Middle', at: [0, 0.79, -0.74] },
		{ id: 'right', name: 'Middle right', at: [-0.42, 0.79, -0.74] },
		{ id: 'back-left', name: 'Back left', at: [0.26, 0.81, -1.44] },
		{ id: 'back-right', name: 'Back right', at: [-0.26, 0.81, -1.44] }
	];
	const TRUNK: Load['at'] = [0, 0.85, -1.95];
	const ROOF: Load['at'] = [0, 1.72, -0.35];

	let people = $state<string[]>(['driver']);
	let each = $state(75);
	let luggage = $state(0);
	let roof = $state(0);
	let angle = $state(0);
	let loose = $state(false);
	let held = $state(true);
	let stage = $state.raw<Stage>();
	let ghosts:
		| { set: (to: { people: string[]; luggage: number; roof: number; middle: Load['at'] }) => void }
		| undefined;

	const loads = $derived<Load[]>([
		...SEATS.filter(({ id }) => people.includes(id)).map(({ at }) => ({ kg: each, at })),
		{ kg: luggage, at: TRUNK },
		{ kg: roof, at: ROOF }
	]);
	const now = $derived(found && stand(found, loads));
	const lid = $derived(found && gate(found.gate, angle));

	function begin(made: Stage) {
		made.through(true);
		let gone = false;
		let clean = () => {};
		void import('../../lab/figures').then(({ Figures }) => {
			if (gone) return;
			const figures = new Figures(SEATS, TRUNK, ROOF);
			made.inside.add(figures.group);
			ghosts = figures;
			clean = () => figures.dispose();
			stage = made;
		});
		let speed = 0;
		made.onframe = (ms) => {
			if (!loose || !found) {
				speed = 0;
				return false;
			}
			let state = { angle, speed };
			for (let k = 0; k < 4; k++) state = swing(found.gate, state, ms / 4000);
			({ angle, speed } = state);
			if (!speed && (angle === 0 || angle >= found.gate.steps.at(-1)![0])) loose = false;
			return true;
		};
		return () => {
			gone = true;
			clean();
			stage = undefined;
		};
	}
	$effect(() => {
		if (!stage || !now) return;
		const { front, rear } = now.sinks;
		const { group } = stage.car ?? {};
		const down = -(front + rear) / 2000;
		const nose = Math.atan((front - rear) / 2780);
		ghosts?.set({ people: $state.snapshot(people), luggage, roof, middle: now.middle });
		for (const one of [group, stage.inside.children[0]]) {
			one?.position.setY(down);
			one?.rotation.set(nose, 0, 0);
		}
		// The wheels stay on the ground: their arms are 36 and 40 cm long (frame/points.json).
		const turn = (mm: number, arm: number) => (Math.asin(Math.min(mm / arm, 0.2)) * 180) / Math.PI;
		stage.pose(
			{
				'front-lower-arm-swing': turn(front, 360),
				'rear-axle-arm-swing': turn(rear, 400),
				'rear-axle-arm-swing@right': turn(rear, 400),
				'tailgate-turn': angle
			},
			true
		);
	});
	const flip = (id: string) =>
		(people = people.includes(id) ? people.filter((one) => one !== id) : [...people, id]);
	const part = (kg: number) => (found ? `${Math.min(100, (kg / found.axle) * 100)}%` : '0%');
	$effect(() => {
		if (angle > 0 && held) {
			held = false;
			untrack(() => stage?.go(REAR));
		}
	});
</script>

<View
	title="Balance and weight"
	kind="Live, simplified"
	without="Computed from the car’s published weight, and from springs and struts as our balance test has them. It leaves out leaning sideways, the tires’ give, and where exactly a person’s weight sits."
	look={SIDE}
	onstage={begin}
>
	{#if !found || !now || !lid}
		<p class="warn">
			The balance test reads differently today, so there’s nothing to weigh here for now.
		</p>
	{:else}
		<h2>Who’s in</h2>
		<div class="row">
			{#each SEATS as { id, name } (id)}
				<button class="pill" aria-pressed={people.includes(id)} onclick={() => flip(id)}>
					{name}
				</button>
			{/each}
		</div>
		<label for="each">Each person <output>{each} kg</output></label>
		<input id="each" type="range" min="15" max="130" step="5" bind:value={each} />
		<label for="luggage">In the trunk <output>{luggage} kg</output></label>
		<input id="luggage" type="range" min="0" max="400" step="10" bind:value={luggage} />
		<label for="roof">On the roof <output>{roof} kg</output></label>
		<input id="roof" type="range" min="0" max="150" step="5" bind:value={roof} />

		<h2>What carries it</h2>
		{#each [['Rear axle', now.rear, now.sinks.rear], ['Front axle', now.front, now.sinks.front]] as [name, kg, sinks] (name)}
			<div class="axle">
				<span>{name}</span><b>{thousands(Math.round(+kg))} kg</b>
				<span class="bar">
					<span style:width={part(+kg)} class={{ over: +kg > found.axle }}></span>
				</span>
				<small>
					{Math.abs(+sinks) < 0.5
						? 'as when empty'
						: +sinks > 0
							? `sinks ${Math.round(+sinks)} mm`
							: `rises ${Math.round(-sinks)} mm`}
				</small>
			</div>
		{/each}
		<dl>
			<dt>The whole car</dt>
			<dd>{thousands(Math.round(now.kg))} kg</dd>
			<dt>On the front wheels</dt>
			<dd>{Math.round((now.front / now.kg) * 100)}%</dd>
			<dt>Weight’s middle, above the ground</dt>
			<dd>{Math.round(now.middle[1] * 100)} cm</dd>
		</dl>
		<p class={now.over.length ? 'warn' : 'quiet'}>
			{now.over.length
				? `Too much: ${now.over.join(', and ')}.`
				: `It may weigh up to ${thousands(found.most)} kg, and each axle may carry ${thousands(found.axle)} kg.`}
		</p>
		<p class="quiet">The bright dot is the middle of all weight.</p>

		<h2>The tailgate</h2>
		<label for="gate">Open it <output>{Math.round(angle)}°</output></label>
		<input
			id="gate"
			type="range"
			min="0"
			max={found.gate.steps.at(-1)![0]}
			step="0.5"
			bind:value={angle}
			oninput={() => (loose = false)}
		/>
		<dl>
			<dt>Its {found.gate.kg} kg pull it down with</dt>
			<dd>{Math.round(lid.needs)} Nm</dd>
			<dt>The two struts push it up with</dt>
			<dd>{Math.round(lid.gives)} Nm</dd>
		</dl>
		<p>
			{lid.gives > lid.needs
				? 'It rises by itself from here.'
				: angle
					? 'It falls shut from here.'
					: 'It stays shut.'}
		</p>
		<button class="pill" disabled={!angle} onclick={() => (loose = true)}>Let go of it</button>

		<h2>The hood</h2>
		<p class="quiet">
			{found.hood.kg} kg, with no struts. A hand lifts it at its front edge with {found.hood.edge} N.
			Open at 42°, its rod carries {found.hood.rod} kg, when it stands 60 cm in front of the hinge.
		</p>
	{/if}
</View>

<style>
	.axle {
		display: grid;
		grid-template-columns: 1fr auto;
		gap: 4px 12px;
		margin-top: 10px;
	}
	.bar {
		grid-column: 1 / -1;
		height: 8px;
		border-radius: 4px;
		background: var(--lifted);
		overflow: hidden;
	}
	.bar span {
		display: block;
		height: 100%;
		border-radius: 4px;
		background: var(--use);
	}
	.bar .over {
		background: var(--warn);
	}
	.axle small {
		grid-column: 1 / -1;
		color: var(--quiet);
		font-size: 14px;
	}
	button:disabled {
		opacity: 0.45;
		cursor: default;
	}
</style>
