<script lang="ts">
	/** The car's own parts, to turn by hand, in a few prepared views. It loads when it comes near the screen. */
	import type { Stage } from '../lab/stage';
	import Icon from '../ui/Icon.svelte';
	import Rich from './Rich.svelte';
	import type { Lang, Model } from './types';
	import Waiting from './Waiting.svelte';
	import { WORDS } from './words';

	interface Props {
		model: Model;
		lang: Lang;
		/** Which view shows, when the page decides that itself. Then there are no buttons for them. */
		show?: number;
	}
	let { model, lang, show }: Props = $props();
	const words = $derived(WORDS[lang]);
	let stage = $state.raw<Stage>();
	let phase = $state<'loading' | 'failed' | 'here'>('loading');
	let wide = $state(0);
	let high = $state(0);
	let chosen = $state(0);
	const shot = $derived(model.shots[show ?? chosen]);
	let by = $state(0);

	function draw(canvas: HTMLCanvasElement) {
		let made: Stage | undefined;
		let gone = false;
		const start = () =>
			import('../lab/stage')
				.then(({ Stage }) => {
					if (gone) return;
					made = new Stage(
						canvas,
						model.shots[0].look,
						{
							onload: (share) => share === 1 && (phase = 'here'),
							onfail: () => (phase = 'failed')
						},
						model.files
					);
					// The page scrolls with a finger up and down, and with the wheel. Across turns the parts.
					canvas.style.touchAction = 'pan-y';
					made.controls.enableZoom = false;
					made.controls.enablePan = false;
					stage = made;
				})
				.catch(() => (phase = 'failed'));
		const near = new IntersectionObserver(
			([{ isIntersecting }]) => {
				if (!isIntersecting) return;
				near.disconnect();
				void start();
			},
			{ rootMargin: '400px' }
		);
		near.observe(canvas);
		return () => {
			gone = true;
			near.disconnect();
			made?.dispose();
		};
	}
	const KEYS: Record<string, [number, number, number?]> = {
		ArrowLeft: [-12, 0],
		ArrowRight: [12, 0],
		ArrowUp: [0, 8],
		ArrowDown: [0, -8],
		'+': [0, 0, 0.85],
		'=': [0, 0, 0.85],
		'-': [0, 0, 1.18]
	};
	function key(event: KeyboardEvent) {
		const step = KEYS[event.key];
		if (!step || event.metaKey || event.ctrlKey || event.altKey) return;
		event.preventDefault();
		stage?.orbit(...step);
	}
	$effect(() => stage?.setSize(wide, high));
	$effect(() => stage?.go(shot.look));
	$effect(() => {
		// What's named here has to have come first.
		if (!stage || phase !== 'here') return;
		stage.show(shot.layers);
		const { car } = stage;
		const { off } = shot;
		car?.setOff(off ? car.names().filter((name) => off.test(name)) : []);
		stage.through(!!shot.through);
		stage.cut(shot.cut);
		car?.mark(shot.mark);
	});
	$effect(() => {
		const { move } = model;
		const far = move ? move.from + (move.to - move.from) * by : 0;
		stage?.pose({
			...shot.joints,
			...Object.fromEntries((move?.joints ?? []).map((id) => [id, far]))
		});
	});
</script>

<figure>
	<div class="stage" bind:clientWidth={wide} bind:clientHeight={high}>
		<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
		<div
			class="turn"
			tabindex="0"
			role="application"
			aria-label={`${model.label} ${words.turnable}`}
			onkeydown={key}
		>
			<canvas {@attach draw}></canvas>
		</div>
		<Waiting {phase} {lang} />
		<p class="zoom">
			<button aria-label={words.closer} onclick={() => stage?.orbit(0, 0, 0.8)}>
				<Icon name="zoom-in" size={20} />
			</button>
			<button aria-label={words.farther} onclick={() => stage?.orbit(0, 0, 1.25)}>
				<Icon name="zoom-out" size={20} />
			</button>
		</p>
	</div>
	{#if show === undefined && model.shots.length > 1}
		<div class="opts">
			{#each model.shots as one, k (one.name)}
				<button class="pill" aria-pressed={chosen === k} onclick={() => (chosen = k)}>
					{one.name}
				</button>
			{/each}
		</div>
	{/if}
	{#if model.move}
		<label>
			<span>{model.move.name}</span>
			<input type="range" min="0" max="1" step="0.01" bind:value={by} />
			<span class="ends"><i>{model.move.ends[0]}</i><i>{model.move.ends[1]}</i></span>
		</label>
	{/if}
	{#if show === undefined}
		<figcaption aria-live="polite"><Rich text={shot.says ?? model.label} /></figcaption>
	{/if}
</figure>

<style>
	.stage {
		position: relative;
		aspect-ratio: 16 / 9;
		overflow: hidden;
		border-radius: 14px;
	}
	.turn {
		position: absolute;
		inset: 0;
		border-radius: 14px;
	}
	canvas {
		display: block;
		width: 100%;
		height: 100%;
		cursor: grab;
	}
	.turn:focus-visible {
		outline-offset: -2px;
	}
	.zoom {
		position: absolute;
		right: 8px;
		bottom: 8px;
		display: flex;
		gap: 4px;
	}
	.zoom button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		border-radius: 50%;
		background: var(--glass);
	}
	.opts {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		margin-top: 14px;
	}
	.pill {
		padding: 0 14px;
		font-size: 15px;
	}
	.pill[aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
	label {
		display: block;
		max-width: 40em;
		margin-top: 14px;
	}
	.ends {
		display: flex;
		justify-content: space-between;
		color: var(--quiet);
		font-size: 14px;
	}
	i {
		font-style: normal;
	}
	figcaption {
		max-width: 40em;
		min-height: 3em;
		margin-top: 12px;
		color: var(--quiet);
	}
	@media (max-width: 760px) {
		.stage {
			aspect-ratio: 1;
		}
	}
</style>
