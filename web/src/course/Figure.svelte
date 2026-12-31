<script lang="ts">
	import Icon from '../ui/Icon.svelte';
	import Rich from './Rich.svelte';
	import type { Figure, Lang } from './types';
	import Waiting from './Waiting.svelte';
	import { count, WORDS } from './words';

	let { figure, lang }: { figure: Figure; lang: Lang } = $props();
	const id = $props.id();
	const words = $derived(WORDS[lang]);
	// svelte-ignore state_referenced_locally
	let values = $state(Object.fromEntries(figure.sliders.map(({ id, start }) => [id, start])));
	let run = $state(!matchMedia('(prefers-reduced-motion: reduce)').matches);
	const now = $derived(figure.read(values));
	// svelte-ignore state_referenced_locally
	const picture = figure.draw();
	/** Moves the first slider once, slowly, until somebody else does. */
	function show(home: HTMLElement) {
		if (!figure.shows || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
		const { id, min, max, step } = figure.sliders[0];
		let [frame, since] = [0, 0];
		const stop = () => {
			cancelAnimationFrame(frame);
			near.disconnect();
		};
		const go = (time: number) => {
			since ||= time;
			const by = Math.min(Math.max((time - since - 1200) / 5000, 0), 1);
			values[id] = Math.round((min + (max - min) * by) / step) * step;
			if (by < 1) frame = requestAnimationFrame(go);
		};
		const near = new IntersectionObserver(
			([{ isIntersecting }]) => {
				if (!isIntersecting) return;
				near.disconnect();
				frame = requestAnimationFrame(go);
			},
			{ threshold: 0.7 }
		);
		near.observe(home);
		home.addEventListener('pointerdown', stop, { once: true });
		home.addEventListener('keydown', stop, { once: true });
		return stop;
	}
</script>

<div class="try" {@attach show}>
	<div class="picture">
		{#await picture}<Waiting phase="loading" {lang} />{:then { default: Picture }}
			<Picture {values} {run} says={now.says} {lang} />
		{:catch}<Waiting phase="failed" {lang} />{/await}
	</div>
	<div>
		{#if now.value !== undefined}<p class="big">
				{count(now.value, lang)} <small>{now.unit}</small>
			</p>{/if}
		<p class="says" aria-live="polite"><Rich text={now.says} /></p>
		{#each figure.sliders as one (one.id)}
			<label for={`${id}-${one.id}`}>
				<span class={{ dot: one.color }} style:--dot={one.color}>{one.name}</span>
				<output>{count(values[one.id], lang)}{one.unit === '%' ? '' : ' '}{one.unit}</output>
			</label>
			<input
				id={`${id}-${one.id}`}
				type="range"
				min={one.min}
				max={one.max}
				step={one.step}
				bind:value={values[one.id]}
			/>
		{/each}
		{#if figure.cases}
			<div class="opts">
				{#each figure.cases as one (one.name)}
					<button
						class="pill"
						aria-pressed={Object.entries(one.values).every(([id, value]) => values[id] === value)}
						onclick={() => Object.assign(values, one.values)}
					>
						{one.name}
					</button>
				{/each}
			</div>
		{/if}
		{#if figure.moves || figure.note}
			<p class="note">
				{#if figure.moves}
					<button aria-label={run ? words.pause : words.play} onclick={() => (run = !run)}>
						<Icon name={run ? 'player-pause' : 'player-play'} size={18} />
					</button>
				{/if}
				{#if figure.note}<span><Rich text={figure.note} /></span>{/if}
			</p>
		{/if}
	</div>
</div>

<style>
	.try {
		display: grid;
		grid-template-columns: minmax(0, 1.15fr) minmax(280px, 1fr);
		gap: clamp(20px, 4vw, 48px);
		align-items: center;
	}
	.picture {
		position: relative;
		min-height: 200px;
	}
	.big {
		font-size: clamp(44px, 6vw, 66px);
		font-weight: 600;
		letter-spacing: -0.03em;
		line-height: 1;
	}
	.big small {
		color: var(--quiet);
		font-size: 17px;
		font-weight: 400;
		letter-spacing: 0;
	}
	.says {
		min-height: 3em;
		margin: 10px 0 14px;
	}
	label {
		display: flex;
		justify-content: space-between;
		gap: 12px;
		margin-top: 10px;
	}
	output {
		white-space: nowrap;
	}
	.dot::before {
		content: '';
		display: inline-block;
		width: 10px;
		height: 10px;
		margin-right: 8px;
		border-radius: 50%;
		background: var(--dot);
	}
	.opts {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		margin-top: 16px;
	}
	.pill {
		padding: 0 14px;
		font-size: 15px;
	}
	.pill[aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
	.note {
		display: flex;
		align-items: center;
		gap: 6px;
		margin-top: 12px;
		color: var(--quiet);
		font-size: 14px;
	}
	.note button {
		display: grid;
		flex: none;
		place-items: center;
		width: 44px;
		height: 44px;
		margin-left: -13px;
		color: var(--ink);
	}
	@media (max-width: 760px) {
		.try {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>
