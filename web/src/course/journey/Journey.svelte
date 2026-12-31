<script lang="ts">
	/**
	 * A guided way through the car. The picture stays while the words go by: each stop that comes up sends the camera on. Scrolling back goes
	 * back, a finger across turns the car, and all words are there without the picture as well.
	 */
	import { tick } from 'svelte';
	import journeys from '../../generated/journeys.json';
	import type { At } from '../../lab/stage';
	import Icon from '../../ui/Icon.svelte';
	import Rich from '../Rich.svelte';
	import type { Journey, Lang, Tag } from '../types';
	import Waiting from '../Waiting.svelte';
	import { WORDS } from '../words';
	import { settle, type Placed } from './names';
	import Locator from './Locator.svelte';
	import type { JourneyFile, JourneyScene } from './scene';

	let { journey, lang }: { journey: Journey; lang: Lang } = $props();
	const words = $derived(WORDS[lang]);
	const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
	let scene = $state.raw<JourneyScene>();
	let phase = $state<'loading' | 'failed' | 'here'>('loading');
	let wide = $state(0);
	let high = $state(0);
	let now = $state(0);
	let eye = $state.raw<At>([2, 1, 4]);
	let aim = $state.raw<At>([0, 0.5, 0]);
	const tags = $derived(journey.stops[now].tags ?? []);
	const items: HTMLElement[] = $state([]);
	const names: HTMLElement[] = $state([]);
	let picture: HTMLElement;
	let sizes: { w: number; h: number }[] = [];
	let placed = $state.raw<Placed[]>([]);

	function draw(canvas: HTMLCanvasElement) {
		let made: JourneyScene | undefined;
		let gone = false;
		let begun = false;
		const start = () =>
			import('./scene')
				.then(async ({ JourneyScene }) => {
					if (gone) return;
					made = new JourneyScene(canvas, still);
					for (const [id, stream] of Object.entries(journey.streams ?? {}))
						made.addStream(id, stream);
					for (const one of journey.dirt ?? []) made.addDirt(one);
					made.ondraw = place;
					scene = made;
					await made.load((journeys as unknown as Record<string, JourneyFile>)[journey.map]);
					phase = 'here';
				})
				.catch((error) => {
					if (gone) return;
					console.warn(error);
					phase = 'failed';
				});
		const near = new IntersectionObserver(
			([{ isIntersecting }]) => {
				if (isIntersecting && !begun) void start();
				begun ||= isIntersecting;
				made?.setSeen(isIntersecting);
			},
			{ rootMargin: '300px' }
		);
		near.observe(canvas);
		return () => {
			gone = true;
			near.disconnect();
			made?.dispose();
		};
	}
	/** Puts the names where their parts are now. */
	function place() {
		if (!scene) return;
		eye = scene.camera.position.toArray();
		aim = scene.controls.target.toArray();
		const spots = tags.map(({ at, side }, k) => ({
			at: scene!.project(at),
			side,
			...(sizes[k] ?? { w: 0, h: 0 })
		}));
		placed = settle(spots, { wide, high });
	}
	$effect(() => {
		scene?.go(journey.stops[now]);
	});
	$effect(() => scene?.setSize(wide, high));
	$effect(() => {
		void [tags, wide, phase];
		void tick().then(() => {
			sizes = tags.map((_, k) => ({
				w: names[k]?.offsetWidth ?? 0,
				h: names[k]?.offsetHeight ?? 0
			}));
			place();
		});
	});

	/** Whether the words stand beside the picture, and not below it. */
	const beside = () => picture.offsetHeight > innerHeight * 0.7;
	function follow() {
		const { bottom } = picture.getBoundingClientRect();
		const line = beside() ? innerHeight * 0.6 : bottom + (innerHeight - bottom) * 0.5;
		now = Math.max(
			0,
			items.findLastIndex((one) => one.getBoundingClientRect().top < line)
		);
	}
	function turnTo(k: number) {
		const top = beside() ? innerHeight * 0.4 : picture.offsetHeight + 76;
		scrollBy({
			top: items[k].getBoundingClientRect().top - top,
			behavior: still ? 'auto' : 'smooth'
		});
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
		scene?.orbit(...step);
	}
	const kindOf = ({ kind }: Tag) =>
		kind === 'from' ? words.from : kind === 'to' ? words.to : undefined;
</script>

<svelte:window onscroll={follow} onresize={follow} />

<div class="journey" data-journey={now}>
	<div class="picture" bind:this={picture} bind:clientWidth={wide} bind:clientHeight={high}>
		<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions -->
		<div
			class="turn"
			tabindex="0"
			role="application"
			aria-label={`${journey.label} ${words.turnable}`}
			onkeydown={key}
		>
			<canvas {@attach draw}></canvas>
		</div>
		{#if journey.poster && phase !== 'here'}
			<picture>
				<source media="(max-width: 899px)" srcset={`/course/${journey.poster}-tall.webp`} />
				<img src={`/course/${journey.poster}.webp`} alt="" />
			</picture>
		{/if}
		<div class={{ tags: true, here: phase === 'here' }} aria-hidden="true">
			<svg>
				{#each tags as tag, k (`${now}/${tag.name}`)}
					{#if placed[k]}
						<line
							x1={placed[k].at[0]}
							y1={placed[k].at[1]}
							x2={placed[k].edge[0]}
							y2={placed[k].edge[1]}
						/>
						<circle class={tag.kind} cx={placed[k].at[0]} cy={placed[k].at[1]} r="4.5" />
					{/if}
				{/each}
			</svg>
			{#each tags as tag, k (`${now}/${tag.name}`)}
				<span
					bind:this={names[k]}
					class={tag.kind}
					style:transform={placed[k] && `translate(${placed[k].x}px, ${placed[k].y}px)`}
				>
					{#if kindOf(tag)}<small>{kindOf(tag)}</small>{/if}{tag.name}
				</span>
			{/each}
		</div>
		{#if phase === 'failed' || !journey.poster}<Waiting {phase} {lang} />{/if}
		<Locator {eye} {aim} {lang} />
		<p class="steps">
			<button aria-label={words.back} disabled={now === 0} onclick={() => turnTo(now - 1)}>
				<Icon name="chevron-left" size={20} />
			</button>
			<span>{now + 1}/{journey.stops.length}</span>
			<button
				aria-label={words.next}
				disabled={now === journey.stops.length - 1}
				onclick={() => turnTo(now + 1)}
			>
				<Icon name="chevron-right" size={20} />
			</button>
		</p>
	</div>
	<div class="stops">
		{#each journey.stops as one, k (one.name)}
			<section bind:this={items[k]} class={{ now: k === now }}>
				<h3>{one.name}</h3>
				{#each [one.text].flat() as text (text)}<p><Rich {text} /></p>{/each}
				{#if journey.chain && one.at !== undefined}
					<p class="chain">
						{#each journey.chain as name, at (name)}
							{#if at}<i>→</i>{/if}<span
								class={{ this: at === one.at, beside: Math.abs(at - one.at) === 1 }}
							>
								{name}
							</span>
						{/each}
					</p>
				{/if}
			</section>
		{/each}
	</div>
</div>

<style>
	.picture {
		position: sticky;
		z-index: 2;
		overflow: hidden;
		background: var(--page);
	}
	.turn,
	.tags,
	.tags svg,
	img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
	}
	img {
		object-fit: cover;
		pointer-events: none;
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
	.tags {
		pointer-events: none;
		opacity: 0;
		transition: opacity 0.3s;
	}
	.tags.here {
		opacity: 1;
	}
	line {
		stroke: var(--ink);
		stroke-width: 1.5;
	}
	circle {
		fill: var(--tag, var(--ink));
		stroke: #0b0d10;
		stroke-width: 1.5;
	}
	.in {
		--tag: #8cc0ff;
	}
	.out {
		--tag: #ff9a5f;
	}
	.tags .this {
		--tag: var(--point);
	}
	.tags span {
		position: absolute;
		top: 0;
		left: 0;
		max-width: 44%;
		padding: 4px 10px 5px;
		border-radius: 10px;
		background: var(--tag, var(--ink));
		color: #0b0d10;
		font-size: 15px;
		font-weight: 650;
		line-height: 1.2;
	}
	small {
		display: block;
		font-size: 12px;
		font-weight: 500;
	}
	.steps {
		position: absolute;
		right: 6px;
		bottom: 6px;
		display: flex;
		align-items: center;
		border-radius: 999px;
		background: var(--glass);
		font-size: 14px;
	}
	.steps button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
	}
	.steps button:disabled {
		opacity: 0.3;
	}
	h3 {
		font-size: 21px;
		letter-spacing: -0.01em;
	}
	section p {
		margin-top: 8px;
	}
	.chain {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 7px;
		align-items: center;
		color: var(--quiet);
		font-size: 14px;
	}
	.chain i {
		font-style: normal;
	}
	.chain .beside {
		color: var(--ink);
	}
	.chain .this {
		padding: 2px 8px;
		border-radius: 8px;
		background: var(--point);
		color: #0b0d10;
		font-weight: 650;
	}
	/* Wider than the page's column: the picture needs the room. */
	.journey {
		--wide: min(1360px, 100vw - 80px);
		width: var(--wide);
		margin-left: calc(50% - var(--indent, 0px) / 2 - var(--wide) / 2);
	}
	@media (min-width: 900px) {
		.journey {
			display: grid;
			grid-template-columns: minmax(0, clamp(330px, 29vw, 430px)) minmax(0, 1fr);
			gap: 40px;
		}
		.picture {
			order: 2;
			top: calc(var(--head) + 8px);
			height: calc(100vh - var(--head) - 32px);
			border-radius: 16px;
		}
		section {
			min-height: 62vh;
			opacity: 0.35;
			transition: opacity 0.3s;
		}
		h3 {
			font-size: 27px;
			line-height: 1.2;
		}
		section p {
			font-size: 19px;
			line-height: 1.5;
		}
		section .chain {
			font-size: 16px;
		}
		.tags span {
			font-size: 17px;
		}
		small {
			font-size: 14px;
		}
		section:first-child {
			padding-top: 12vh;
		}
		section.now {
			opacity: 1;
		}
	}
	@media (max-width: 899px) {
		.journey {
			--wide: 100vw;
		}
		.picture {
			top: var(--head);
			height: 46svh;
			box-shadow: 0 10px 18px var(--page);
		}
		.stops {
			padding: 0 20px;
		}
		section {
			min-height: 33svh;
			padding: 16px 0 10px;
		}
	}
</style>
