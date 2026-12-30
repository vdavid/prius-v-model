<script lang="ts">
	import { contacts, nameOf } from '../../lab/data';
	import type { At, Look, Stage } from '../../lab/stage';
	import View from '../../lab/View.svelte';
	import Switch from '../../ui/Switch.svelte';

	const SIDE: Look = { from: [5.2, 2.1, 3.6], at: [0.3, 0.8, 0.1] };
	const CABIN: Look = { from: [3.6, 2.1, 1.6], at: [0.2, 0.75, -0.3] };
	/** What one can move, in the order of the list. `both`: the test moved both sides at once, and so does this. */
	const MOVES: {
		id: string;
		name: string;
		look: Look;
		both?: true;
		cabin?: true;
		ends: [string, string];
	}[] = [
		{ id: 'front-door-turn', name: 'Front doors', look: SIDE, ends: ['shut', 'open'] },
		{ id: 'rear-door-turn', name: 'Rear doors', look: SIDE, ends: ['shut', 'open'] },
		{ id: 'front-door-window-turn', name: 'Front windows', look: SIDE, ends: ['up', 'down'] },
		{ id: 'rear-door-window-turn', name: 'Rear windows', look: SIDE, ends: ['up', 'down'] },
		{
			id: 'hood-turn',
			name: 'Hood',
			look: { from: [3.4, 2.2, 5], at: [0, 0.9, 1.5] },
			ends: ['shut', 'open']
		},
		{
			id: 'tailgate-turn',
			name: 'Tailgate',
			look: { from: [3.6, 2, -5.4], at: [0, 1.1, -1.7] },
			ends: ['shut', 'open']
		},
		{
			id: 'steering-wheel-turn',
			name: 'Steering',
			look: { from: [2.6, 1.6, 5], at: [0, 0.5, 1] },
			ends: ['full right', 'full left']
		},
		{
			id: 'front-lower-arm-swing',
			name: 'Front wheels',
			look: { from: [3.2, 0.9, 3.8], at: [0.3, 0.4, 1.35] },
			both: true,
			ends: ['hanging', 'pushed up']
		},
		{
			id: 'rear-axle-arm-swing',
			name: 'Rear wheels',
			look: { from: [3.2, 0.9, -3.6], at: [0.3, 0.4, -1.3] },
			both: true,
			ends: ['hanging', 'pushed up']
		},
		{
			id: 'front-seat-left-slide',
			name: 'Driver’s seat, back and forth',
			look: CABIN,
			cabin: true,
			ends: ['back', 'forward']
		},
		{
			id: 'front-seat-left-recline',
			name: 'Driver’s backrest',
			look: CABIN,
			cabin: true,
			ends: ['flat', 'forward']
		},
		{
			id: 'middle-seat-left-slide',
			name: 'Middle row, back and forth',
			look: CABIN,
			cabin: true,
			ends: ['back', 'forward']
		},
		{
			id: 'middle-seat-left-fold',
			name: 'Middle row, folded',
			look: CABIN,
			cabin: true,
			ends: ['up', 'folded']
		},
		{
			id: 'third-seat-left-fold',
			name: 'Third row, folded',
			look: { from: [3.4, 2.2, -3.4], at: [0.1, 0.75, -1.4] },
			cabin: true,
			ends: ['up', 'folded']
		}
	];

	let move = $state.raw(MOVES[0]);
	let at = $state(0);
	let through = $state(false);
	let stage = $state.raw<Stage>();
	let ready = $state(false);
	let marks = $state<{ x: number; y: number; mm: number; key: string }[]>([]);
	let one = $state<string>();

	const run = $derived(contacts[move.id]);
	const limits = $derived.by(() => {
		void ready;
		const found = stage?.motion?.joints.get(move.id)?.limits;
		return {
			min: found?.min ?? run?.poses[0] ?? 0,
			max: found?.max ?? run?.poses.at(-1) ?? 1,
			unit: found?.unit ?? 'deg'
		};
	});
	const unit = $derived(limits.unit === 'mm' ? ' mm' : '°');
	/** The recorded pose nearest to where it stands now. Nothing in between is made up. */
	const pose = $derived(
		run?.poses.reduce((best, now) => (Math.abs(now - at) < Math.abs(best - at) ? now : best), 0) ??
			0
	);
	const now = $derived(
		(run?.found ?? [])
			.flatMap(({ parts, seen }) => {
				const hit = seen.find(([where]) => where === pose);
				return hit
					? [
							{
								parts,
								mm: hit[1],
								spot: hit.slice(2).map((v) => v / 1000) as At,
								key: parts.join()
							}
						]
					: [];
			})
			.sort((a, b) => b.mm - a.mm)
	);

	function choose(to: (typeof MOVES)[number]) {
		move = to;
		at = 0;
		one = undefined;
		through = !!to.cabin;
		stage?.go(to.look);
	}
	const begin = (made: Stage) => {
		stage = made;
		made.onframe = () => {
			ready = !!made.motion;
			marks = now.flatMap(({ mm, spot, key }) => {
				const p = made.project(spot);
				return p ? [{ x: p[0], y: p[1], mm, key }] : [];
			});
			return false;
		};
		return () => (stage = undefined);
	};
	$effect(() => {
		stage?.pose({ [move.id]: at, ...(move.both && { [`${move.id}@right`]: at }) }, true);
	});
	$effect(() => stage?.through(through));
</script>

<View
	title="Open and move"
	kind="Recorded"
	without="The car moves live. The contacts come from our own test, measured in a few poses of each way, and the nearest one shows. What already touches at rest isn’t listed."
	look={SIDE}
	onstage={begin}
>
	{#snippet over()}
		{#each marks as { x, y, mm, key }, k (k)}
			<span class={['mark', { one: key === one }]} style:transform={`translate(${x}px, ${y}px)`}>
				<i></i><b>{mm.toFixed(1)} mm</b>
			</span>
		{/each}
	{/snippet}

	<div class="row">
		{#each MOVES as to (to.id)}
			<button class="pill" aria-pressed={move === to} onclick={() => choose(to)}>{to.name}</button>
		{/each}
	</div>
	<h2>{move.name}</h2>
	<input
		type="range"
		aria-label={move.name}
		min={limits.min}
		max={limits.max}
		step={(limits.max - limits.min) / 200}
		bind:value={at}
	/>
	<p class="ends quiet">
		<span>{move.ends[0]}</span><b>{Math.round(at)}{unit}</b><span>{move.ends[1]}</span>
	</p>
	<Switch on={through} onchange={(on) => (through = on)}>See-through body</Switch>

	{#if !run}
		<p class="warn">Nobody has tested this one yet, so it moves without contacts.</p>
	{:else}
		<h2 class={{ warn: now.length }}>
			{now.length
				? `${now.length} ${now.length === 1 ? 'pair runs' : 'pairs run'} into each other here`
				: 'Nothing runs into anything here'}
		</h2>
		<ul class="list" data-contacts={run.found.length}>
			{#each now as { parts, mm, spot, key } (key)}
				<li>
					<button onclick={() => ((one = key), stage?.goTo(spot, 0.8))}>
						{mm.toFixed(1)} mm deep
						<small>{parts.map(nameOf).join(' and ')}</small>
					</button>
				</li>
			{/each}
		</ul>
		<p class="quiet">
			Measured on {run.day} at {Math.round(pose * 10) / 10}{unit}, one of {run.poses.length} poses.
			{run.found.length
				? `${run.found.length} pairs over the whole way.`
				: 'Nothing over the whole way.'}
			These are faults of the model: real parts would bend, or be a bit smaller.
		</p>
	{/if}
</View>

<style>
	.ends {
		display: flex;
		justify-content: space-between;
	}
	.ends b {
		color: var(--ink);
	}
	.mark {
		position: absolute;
		top: 0;
		left: 0;
		pointer-events: none;
	}
	.mark i {
		position: absolute;
		width: 14px;
		height: 14px;
		margin: -7px;
		border-radius: 50%;
		background: #ff9a4d;
		box-shadow: 0 0 14px 5px rgb(255 154 77 / 0.55);
	}
	.mark b {
		position: absolute;
		left: 12px;
		top: -11px;
		padding: 1px 7px;
		border-radius: 6px;
		background: var(--glass);
		font-size: 13.5px;
		white-space: nowrap;
	}
	.mark.one i {
		background: var(--point);
		box-shadow: 0 0 14px 5px rgb(195 173 255 / 0.6);
	}
</style>
