<script lang="ts">
	/** The frame of every lab view: the car on the left, the controls on the right, and what the view is worth. */
	import type { Snippet } from 'svelte';
	import type { Stage, Look, Told } from './stage';
	import type { Pack } from './types';

	interface Props {
		title: string;
		/** What one sees: computed here and now, or played back from a test. */
		kind: 'Live, simplified' | 'Recorded' | 'Recorded, with live parts';
		/** One sentence on what it leaves out. */
		without: string;
		look: Look;
		/** The test's result that this view plays with. It says so when that's older than the model. */
		result?: Pack;
		busy?: string;
		onstage: (stage: Stage) => (() => void) | void;
		onpick?: Told['onpick'];
		children: Snippet;
		over?: Snippet;
	}
	let { title, kind, without, look, result, busy, onstage, onpick, children, over }: Props =
		$props();
	let share = $state(0);
	let failed = $state(false);
	let wide = $state(0);
	let high = $state(0);
	let stage = $state.raw<Stage>();

	function draw(canvas: HTMLCanvasElement) {
		let gone = false;
		let made: Stage | undefined;
		let done: (() => void) | void;
		import('./stage')
			.then(({ Stage }) => {
				if (gone) return;
				made = new Stage(canvas, look, {
					onload: (now) => (share = now),
					onfail: () => (failed = true),
					onpick
				});
				stage = made;
				// The smoke test looks at it.
				(window as unknown as { lab?: Stage }).lab = made;
				done = onstage(made);
			})
			.catch(() => (failed = true));
		return () => {
			gone = true;
			done?.();
			made?.dispose();
			delete (window as unknown as { lab?: Stage }).lab;
		};
	}
	$effect(() => stage?.setSize(wide, high));
</script>

<main>
	<div class="stage" bind:clientWidth={wide} bind:clientHeight={high}>
		<canvas {@attach draw} aria-label={`The car: ${title}`}></canvas>
		{@render over?.()}
		{#if failed}
			<p class="load">
				The car didn’t load. <button class="pill" onclick={() => location.reload()}>
					Try again
				</button>
			</p>
		{:else if share < 1 || busy}
			<p class="load" data-loading>
				{share < 1 ? `Loading the car, ${Math.round(share * 100)}%` : busy}
			</p>
		{/if}
	</div>
	<aside>
		<p class="back"><a href="/lab">Lab</a></p>
		<h1>{title}</h1>
		<p class="worth"><b class={{ live: kind !== 'Recorded' }}>{kind}</b> {without}</p>
		{#if result?.old}
			<p class="warn older" data-older>
				Its walls come from a test on {result.day}, of an older version of our model. The model has
				changed since.
			</p>
		{/if}
		{@render children()}
	</aside>
</main>

<style>
	main {
		position: fixed;
		inset: var(--head) 0 0;
		display: grid;
		grid-template-columns: minmax(0, 1fr) 372px;
	}
	.stage {
		position: relative;
		min-width: 0;
		overflow: hidden;
	}
	canvas {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		touch-action: none;
	}
	.load {
		position: absolute;
		left: 50%;
		bottom: 24px;
		padding: 8px 16px;
		border-radius: 999px;
		background: var(--glass);
		color: var(--quiet);
		transform: translateX(-50%);
		white-space: nowrap;
	}
	aside {
		overflow-y: auto;
		padding: 12px 24px 40px 20px;
	}
	h1 {
		font-size: 28px;
		letter-spacing: -0.015em;
	}
	.back {
		color: var(--quiet);
	}
	.worth {
		margin: 10px 0 18px;
		color: var(--quiet);
		font-size: 14.5px;
	}
	.worth b {
		display: block;
		color: var(--fuel);
		font-weight: 650;
	}
	.worth b.live {
		color: var(--charge);
	}
	.older {
		margin: -8px 0 18px;
		font-size: 14.5px;
	}
	aside :global {
		h2 {
			margin: 22px 0 8px;
			font-size: 17px;
		}
		.row {
			display: flex;
			flex-wrap: wrap;
			gap: 6px;
		}
		.pill {
			min-height: 40px;
			padding: 0 14px;
			font-size: 15px;
		}
		.pill[aria-pressed='true'] {
			background: var(--ink);
			color: var(--page);
		}
		label {
			display: flex;
			justify-content: space-between;
			gap: 12px;
			margin-top: 10px;
		}
		output,
		.quiet {
			color: var(--quiet);
		}
		.quiet {
			font-size: 14.5px;
		}
		dl {
			display: grid;
			grid-template-columns: 1fr auto;
			gap: 6px 12px;
			margin-top: 12px;
		}
		dt {
			color: var(--quiet);
		}
		dd {
			font-weight: 600;
			text-align: right;
		}
		.warn {
			color: #ff9a4d;
		}
		.list {
			display: grid;
			gap: 2px;
		}
		.list button {
			width: 100%;
			min-height: 40px;
			padding: 6px 10px;
			margin-left: -10px;
			border-radius: 10px;
			font-size: 15px;
			line-height: 1.3;
			text-align: left;
		}
		.list button:hover {
			background: var(--raised);
		}
		.list small {
			display: block;
			color: var(--quiet);
			font-size: 13.5px;
		}
	}
	@media (max-width: 860px) {
		main {
			position: static;
			display: block;
			padding-top: var(--head);
		}
		.stage {
			position: sticky;
			z-index: 1;
			top: var(--head);
			height: 46svh;
			background: var(--page);
		}
		aside {
			padding: 16px 20px 80px;
		}
	}
</style>
