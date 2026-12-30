<script lang="ts">
	import { LAYERS } from '../car/layers';
	import type { PartFacts } from '../facts';
	import Icon from '../ui/Icon.svelte';
	import { kilos, PLACE, SHAPE, SURE, upper } from '../words';

	interface Props {
		part: PartFacts;
		alone: boolean;
		/** Its shape has arrived. */
		here: boolean;
		onalone: (on: boolean) => void;
		onclose: () => void;
		ongo: () => void;
	}
	let { part, alone, here, onalone, onclose, ongo }: Props = $props();
	const shape = $derived(SHAPE[part.shape]);
	const place = $derived(PLACE[part.place]);
</script>

<section aria-label={part.name}>
	<header>
		<div>
			<small>{LAYERS.find(({ id }) => id === part.layer)!.name}</small>
			<h2>
				{part.name}{#if part.quantity && part.quantity > 1}{' '}<span>× {part.quantity}</span>{/if}
			</h2>
		</div>
		<button class="close" aria-label="Close" onclick={onclose}><Icon name="x" /></button>
	</header>
	<div class="in">
		{#if part.purpose}
			<p class="why">
				{part.purpose.text}
				{#if part.purpose.sure !== 'known'}<em>({SURE[part.purpose.sure]})</em>{/if}
			</p>
		{:else}
			<p class="why quiet">Nobody has written down what it’s for.</p>
		{/if}
		<div class="do">
			<button class="pill" disabled={!here} onclick={ongo}>
				<Icon name="focus-2" size={18} />Go there
			</button>
			<button class="pill" disabled={!here} aria-pressed={alone} onclick={() => onalone(!alone)}>
				<Icon name={alone ? 'stack-2' : 'eye'} size={18} />{alone ? 'With the car' : 'Alone'}
			</button>
		</div>
		{#if part.compared}
			<p class="compared">
				<b>{upper(part.compared.kind)}.</b>
				{part.compared.text}
				{#if part.compared.sure !== 'known'}<em>({SURE[part.compared.sure]})</em>{/if}
			</p>
		{/if}
		<h3>How sure is this?</h3>
		<dl>
			{#if shape}<div>
					<dt>Shape</dt>
					<dd><b>{shape.short}.</b> {shape.long}</dd>
				</div>{/if}
			{#if place}
				<div>
					<dt>Place</dt>
					<dd>
						<b>{place.short}.</b>
						{#if part.place === 'neighbor' && part.beside}It follows from this one: {part.beside
								.charAt(0)
								.toLowerCase() + part.beside.slice(1)}.{:else}{place.long}{/if}
					</dd>
				</div>
			{/if}
			<div>
				<dt>Weight</dt>
				<dd>
					{#if part.weight}<b>{kilos(part.weight)}{(part.quantity ?? 1) > 1 ? ' each' : ''}</b>,
						published{#if part.weight.from.length}<small>
								by {part.weight.from.join('; ')}
							</small>{/if}{:else}<span class="quiet">
							Nobody we know of has published it.
						</span>{/if}
				</dd>
			</div>
			{#if part.material}<div>
					<dt>Material</dt>
					<dd>{upper(part.material)}</dd>
				</div>{/if}
			{#if part.number}<div>
					<dt>Number</dt>
					<dd>{part.number}</dd>
				</div>{/if}
		</dl>
		{#if part.features.length}
			<h3>Why it’s shaped like this</h3>
			<ul>
				{#each part.features as one (one.name)}
					<li>
						<b>{one.name}</b>: {one.text}
						<em>
							({SURE[one.sure]}{one.model === 'missing'
								? ', not in our model yet'
								: one.model.startsWith('partly')
									? ', partly in our model'
									: ''})
						</em>
					</li>
				{/each}
			</ul>
		{/if}
	</div>
</section>

<style>
	section {
		position: absolute;
		z-index: 2;
		top: calc(var(--head) + 12px);
		left: 24px;
		display: flex;
		flex-direction: column;
		width: 340px;
		max-height: calc(100dvh - var(--head) - 110px);
		border-radius: 16px;
		background: var(--glass);
		backdrop-filter: blur(18px);
	}
	header {
		display: flex;
		justify-content: space-between;
		gap: 12px;
		padding: 16px 8px 10px 20px;
	}
	small,
	em,
	.quiet {
		color: var(--quiet);
		font-style: normal;
	}
	small {
		font-size: 14px;
	}
	h2 {
		margin-top: 2px;
		color: var(--point);
		font-size: 22px;
		letter-spacing: -0.01em;
	}
	h2 span {
		color: var(--quiet);
		font-weight: 450;
	}
	.close {
		display: grid;
		flex: none;
		place-items: center;
		width: 44px;
		height: 44px;
		margin-top: -6px;
		color: var(--quiet);
	}
	.in {
		padding: 0 20px 20px;
		overflow-y: auto;
	}
	.do {
		display: flex;
		gap: 8px;
		margin: 16px 0;
	}
	.do button {
		min-height: 40px;
		padding: 0 14px;
		font-size: 15px;
	}
	.do button:disabled {
		opacity: 0.45;
	}
	.do [aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
	h3 {
		margin: 20px 0 8px;
		font-size: 16px;
	}
	dl {
		display: grid;
		gap: 8px;
		font-size: 15px;
	}
	dl div {
		display: grid;
		grid-template-columns: 74px 1fr;
	}
	dt {
		color: var(--quiet);
	}
	dd {
		overflow-wrap: anywhere;
	}
	b {
		font-weight: 600;
	}
	li {
		font-size: 15px;
	}
	li + li {
		margin-top: 8px;
	}
	@media (max-width: 860px) {
		section {
			z-index: 4;
			inset: auto 0 0;
			width: auto;
			max-height: 52dvh;
			border-radius: 18px 18px 0 0;
			background: var(--raised);
		}
	}
</style>
