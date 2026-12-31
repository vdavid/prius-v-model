<script lang="ts">
	/** One thing at a time, big enough for a child: a picture, what to say, and what the grown-up does. */
	import { tick } from 'svelte';
	import { route } from '../../route.svelte';
	import Head from '../Head.svelte';
	import { addressAt } from '../lessons';
	import Brakes from './Brakes.svelte';
	import { STOP } from './words';

	const address = addressAt(route.path)!;
	const { lang, told } = address;
	const words = STOP[lang];
	/** −1 is what to know before. */
	let at = $state(-1);
	const part = $derived(words.parts[at]);
	let heading = $state<HTMLElement>();

	async function go(to: number) {
		at = to;
		await tick();
		scrollTo(0, 0);
		heading?.focus({ preventScroll: true });
	}
</script>

<main class="page" data-next>
	<Head {address} />
	{#if !part}
		<h1 tabindex="-1" bind:this={heading}>{told.name}</h1>
		<p class="lead">{words.lead}</p>
		<section>
			<h2>{words.before}</h2>
			<ul>
				{#each words.rules as rule (rule)}<li>{rule}</li>{/each}
			</ul>
		</section>
		<p class="way"><button class="main" onclick={() => go(0)}>{words.start}</button></p>
	{:else}
		<div class="part">
			<div>
				{#if part.picture}
					<img
						src={`/course/${part.picture[0]}.webp`}
						alt={part.picture[1]}
						width="1280"
						height="800"
					/>
				{:else}<Brakes {lang} />{/if}
			</div>
			<div>
				<h1 tabindex="-1" bind:this={heading}>
					<span aria-hidden="true">{at + 1}</span>{part.name}
				</h1>
				{#each part.say as text (text)}<p class="say">{text}</p>{/each}
				<ul class="do">
					{#each part.do as text (text)}<li>{text}</li>{/each}
				</ul>
			</div>
		</div>
		<p class="way">
			<button onclick={() => go(at - 1)}>{words.back}</button>
			<button class="main" onclick={() => go(at + 1 < words.parts.length ? at + 1 : -1)}>
				{at + 1 < words.parts.length ? words.next : words.again}
			</button>
		</p>
		{#if !part.picture}<p class="truth">{words.truth}</p>{/if}
	{/if}
</main>

<style>
	h1:focus {
		outline: none;
	}
	section {
		max-width: 46em;
		margin-top: 32px;
		padding: clamp(20px, 3vw, 32px);
		border-radius: 18px;
		background: var(--raised);
	}
	h2 {
		color: var(--fuel);
		font-size: 21px;
	}
	ul {
		display: grid;
		gap: 10px;
		margin-top: 12px;
		padding-left: 1.1em;
		list-style: disc;
		font-size: 17px;
	}
	.part {
		display: grid;
		grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
		gap: clamp(20px, 4vw, 48px);
		align-items: start;
		margin-top: 18px;
	}
	img {
		display: block;
		width: 100%;
		height: auto;
		border-radius: 18px;
	}
	h1 span {
		display: inline-grid;
		place-items: center;
		width: 1.35em;
		height: 1.35em;
		margin-right: 0.35em;
		border-radius: 50%;
		background: var(--lifted);
		font-size: 0.72em;
		vertical-align: 0.1em;
	}
	.part h1 {
		font-size: clamp(28px, 3.4vw, 40px);
	}
	.say {
		margin-top: 18px;
		font-size: clamp(24px, 2.7vw, 32px);
		font-weight: 550;
		line-height: 1.25;
	}
	.do {
		padding: 0;
		margin-top: 22px;
		color: var(--quiet);
		list-style: none;
	}
	.way {
		display: flex;
		gap: 12px;
		margin-top: 28px;
	}
	.way button {
		min-width: 120px;
		min-height: 72px;
		padding: 0 28px;
		border-radius: 24px;
		background: var(--lifted);
		font-size: 22px;
		font-weight: 650;
	}
	.way .main {
		flex: 1;
		max-width: 420px;
		background: var(--ink);
		color: var(--page);
	}
	.truth {
		max-width: 46em;
		margin-top: 28px;
		color: var(--quiet);
		font-size: 15px;
	}
	@media (max-width: 760px) {
		.part {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>
