<script lang="ts">
	/** What a step is made of, one below the other. */
	import { FILMS } from '../films';
	import Answer from './Answer.svelte';
	import Figure from './Figure.svelte';
	import Journey from './journey/Journey.svelte';
	import Model from './Model.svelte';
	import Rich from './Rich.svelte';
	import type { Block, Lang } from './types';
	import { WORDS } from './words';

	interface Props {
		blocks: Block[];
		lang: Lang;
		guess: number | undefined;
		onguess: (which: number) => void;
	}
	let { blocks, lang, guess, onguess }: Props = $props();
</script>

{#each blocks as block, k (k)}
	{#if 'text' in block}
		<p class={{ narrow: true, quiet: block.quiet }}><Rich text={block.text} /></p>
	{:else if 'list' in block}
		<ul class="narrow">
			{#each block.list as text (text)}<li><Rich {text} /></li>{/each}
		</ul>
	{:else if 'equation' in block}
		<p class="equation">{block.equation}</p>
	{:else if 'answer' in block}
		<div class="narrow"><Answer {...block} {lang} /></div>
	{:else if 'guess' in block}
		<p class="narrow"><Rich text={block.guess.question} /></p>
		<div class="opts" data-guess>
			{#each block.guess.options as text, k (text)}
				<button class="pill" aria-pressed={guess === k} onclick={() => onguess(k)}>{text}</button>
			{/each}
		</div>
		<p class={{ narrow: true, quiet: guess === undefined }} aria-live="polite">
			{guess === undefined ? WORDS[lang].first : block.guess.replies[guess]}
		</p>
	{:else if 'figure' in block}
		<div class="wide"><Figure figure={block.figure} {lang} /></div>
	{:else if 'model' in block}
		<div class="wide"><Model model={block.model} {lang} /></div>
	{:else if 'journey' in block}
		<div class="journey"><Journey journey={block.journey} {lang} /></div>
	{:else if 'film' in block}
		<figure class="film">
			<!-- svelte-ignore a11y_media_has_caption: they have no sound, and the words are in the picture. -->
			<video
				src={`/films/${block.film}.mp4`}
				poster={`/films/${block.film}.webp`}
				width="1280"
				height="720"
				controls
				loop
				muted
				playsinline
				preload="none"
				aria-label={block.caption ?? FILMS.find(({ id }) => id === block.film)?.name}
			></video>
			{#if block.caption}<figcaption><Rich text={block.caption} /></figcaption>{/if}
		</figure>
	{:else if 'aside' in block}
		<aside>
			<div>
				<h3>{block.aside.name}</h3>
				<ul class="narrow">
					{#each block.aside.list as text (text)}<li><Rich {text} /></li>{/each}
				</ul>
			</div>
			{#if block.aside.draw}
				{#await block.aside.draw() then { default: Picture }}<Picture {lang} />{/await}
			{/if}
		</aside>
	{:else if 'careful' in block}
		<p class="narrow careful"><Rich text={block.careful} /></p>
	{:else if 'choices' in block}
		<ul class="choices">
			{#each block.choices as { when, then } (when)}
				<li>
					<p><Rich text={when} /></p>
					<p><Rich text={then} /></p>
				</li>
			{/each}
		</ul>
	{:else if 'rows' in block}
		<div class="rows">
			<table>
				<thead>
					<tr>
						{#each block.head as name (name)}<th scope="col">{name}</th>{/each}
					</tr>
				</thead>
				<tbody>
					{#each block.rows as [name, ...rest] (name)}
						<tr>
							<th scope="row"><Rich text={name} /></th>
							{#each rest as text, k (k)}<td><Rich {text} /></td>{/each}
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	{:else}
		<p class="narrow">{WORDS[lang].later}</p>
		<ul class="cards">
			{#each block.cards as card (card.ask)}<li><Answer {...card} {lang} /></li>{/each}
		</ul>
	{/if}
{/each}

<style>
	.narrow {
		max-width: 40em;
		margin-top: 12px;
	}
	.quiet,
	figcaption {
		color: var(--quiet);
	}
	ul.narrow {
		display: grid;
		gap: 6px;
		padding-left: 1.1em;
		list-style: disc;
	}
	.opts {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		margin-top: 16px;
	}
	.pill {
		padding-block: 8px;
		text-align: left;
	}
	.pill[aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
	.wide,
	.film,
	.journey {
		margin-top: 20px;
	}
	.film {
		max-width: 760px;
	}
	video {
		display: block;
		width: 100%;
		height: auto;
		border-radius: 12px;
		background: #0b1015;
	}
	figcaption {
		max-width: 40em;
		margin-top: 10px;
	}
	.equation {
		margin-top: 12px;
		font-size: clamp(20px, 3vw, 30px);
		font-weight: 600;
		letter-spacing: -0.01em;
	}
	.careful {
		padding: 14px 18px;
		border-left: 4px solid var(--warn);
		border-radius: 4px 14px 14px 4px;
		background: var(--raised);
	}
	aside {
		display: grid;
		grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
		gap: 18px 28px;
		align-items: center;
		max-width: 860px;
		margin-top: 20px;
		padding: 18px 20px;
		border: 1px solid var(--line);
		border-radius: 14px;
		font-size: 15px;
	}
	h3 {
		font-size: 17px;
	}
	.choices {
		display: grid;
		gap: 10px;
		max-width: 760px;
		margin-top: 18px;
	}
	.choices li {
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1.25fr);
		gap: 6px 22px;
		padding: 14px 18px;
		border-radius: 14px;
		background: var(--raised);
	}
	.choices p:first-child {
		color: var(--quiet);
	}
	.rows {
		max-width: 760px;
		margin-top: 18px;
		overflow-x: auto;
	}
	table {
		width: 100%;
		border-collapse: collapse;
		font-size: 15px;
	}
	th,
	td {
		padding: 9px 14px 9px 0;
		border-bottom: 1px solid var(--line);
		text-align: left;
		vertical-align: top;
	}
	thead th {
		color: var(--quiet);
		font-weight: 500;
	}
	tbody th {
		font-weight: 600;
	}
	.cards {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 230px), 1fr));
		gap: 14px;
		margin-top: 14px;
	}
	.cards li {
		padding: 18px 20px 12px;
		border-radius: 14px;
		background: var(--raised);
	}
	@media (max-width: 760px) {
		.choices li,
		aside {
			grid-template-columns: minmax(0, 1fr);
		}
		.wide,
		.film {
			margin-left: calc(-1 * var(--indent, 0px));
		}
	}
</style>
