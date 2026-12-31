<script lang="ts">
	import { contacts, nameOf } from '../../lab/data';
	import type { At, Look, Stage } from '../../lab/stage';
	import View from '../../lab/View.svelte';
	import { day, list, num, short, T } from '../../texts';
	import Switch from '../../ui/Switch.svelte';

	const t = T.lab.open;

	const SIDE: Look = { from: [5.2, 2.1, 3.6], at: [0.3, 0.8, 0.1] };
	const CABIN: Look = { from: [3.6, 2.1, 1.6], at: [0.2, 0.75, -0.3] };
	/** What one can move, in the order of the list. `both`: the test moved both sides at once, and so does this. */
	const MOVES: {
		id: string;
		look: Look;
		both?: true;
		cabin?: true;
	}[] = [
		{ id: 'front-door-turn', look: SIDE },
		{ id: 'rear-door-turn', look: SIDE },
		{ id: 'front-door-window-turn', look: SIDE },
		{ id: 'rear-door-window-turn', look: SIDE },
		{
			id: 'hood-turn',
			look: { from: [3.4, 2.2, 5], at: [0, 0.9, 1.5] }
		},
		{
			id: 'tailgate-turn',
			look: { from: [3.6, 2, -5.4], at: [0, 1.1, -1.7] }
		},
		{
			id: 'steering-wheel-turn',
			look: { from: [2.6, 1.6, 5], at: [0, 0.5, 1] }
		},
		{
			id: 'front-lower-arm-swing',
			look: { from: [3.2, 0.9, 3.8], at: [0.3, 0.4, 1.35] },
			both: true
		},
		{
			id: 'rear-axle-arm-swing',
			look: { from: [3.2, 0.9, -3.6], at: [0.3, 0.4, -1.3] },
			both: true
		},
		{
			id: 'front-seat-left-slide',
			look: CABIN,
			cabin: true
		},
		{
			id: 'front-seat-left-recline',
			look: CABIN,
			cabin: true
		},
		{
			id: 'middle-seat-left-slide',
			look: CABIN,
			cabin: true
		},
		{
			id: 'middle-seat-left-fold',
			look: CABIN,
			cabin: true
		},
		{
			id: 'third-seat-left-fold',
			look: { from: [3.4, 2.2, -3.4], at: [0.1, 0.75, -1.4] },
			cabin: true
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
	title={T.site.names['/lab/open']}
	kind="recorded"
	without={t.without}
	look={SIDE}
	onstage={begin}
>
	{#snippet over()}
		{#each marks as { x, y, mm, key }, k (k)}
			<span class={['mark', { one: key === one }]} style:transform={`translate(${x}px, ${y}px)`}>
				<i></i><b>{num(mm, 1)} mm</b>
			</span>
		{/each}
	{/snippet}

	<div class="row">
		{#each MOVES as to (to.id)}
			<button class="pill" aria-pressed={move === to} onclick={() => choose(to)}>
				{t.moves[to.id].name}
			</button>
		{/each}
	</div>
	<h2>{t.moves[move.id].name}</h2>
	<input
		type="range"
		aria-label={t.moves[move.id].name}
		min={limits.min}
		max={limits.max}
		step={(limits.max - limits.min) / 200}
		bind:value={at}
	/>
	<p class="ends quiet">
		<span>{t.moves[move.id].ends[0]}</span><b>{Math.round(at)}{unit}</b><span>
			{t.moves[move.id].ends[1]}
		</span>
	</p>
	<Switch on={through} onchange={(on) => (through = on)}>{T.lab.through}</Switch>

	{#if !run}
		<p class="warn">{t.untested}</p>
	{:else}
		<h2 class={{ warn: now.length }}>
			{now.length ? t.pairs(now.length) : t.none}
		</h2>
		<ul class="list" data-contacts={run.found.length}>
			{#each now as { parts, mm, spot, key } (key)}
				<li>
					<button onclick={() => ((one = key), stage?.goTo(spot, 0.8))}>
						{t.deep(num(mm, 1))}
						<small>{list(parts.map(nameOf))}</small>
					</button>
				</li>
			{/each}
		</ul>
		<p class="quiet">
			{t.measured(
				day(run.day),
				short(Math.round(pose * 10) / 10) + unit,
				run.poses.length,
				run.found.length
			)}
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
