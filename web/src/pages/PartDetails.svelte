<script lang="ts">
	/** What we know about a part. */
	import type { PartFacts } from '../facts';
	import { kilos, PLACE, SHAPE, SURE, upper } from '../words';

	let { part }: { part: PartFacts } = $props();
	const shape = $derived(SHAPE[part.shape]);
	const place = $derived(PLACE[part.place]);
</script>

{#if part.purpose}
	<p class="why">
		{part.purpose.text}
		{#if part.purpose.sure !== 'known'}<em>({SURE[part.purpose.sure]})</em>{/if}
	</p>
{:else}
	<p class="why quiet">Nobody has written down what it’s for.</p>
{/if}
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
					</small>{/if}{:else}<span class="quiet"> Nobody we know of has published it. </span>{/if}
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

<style>
	small,
	em,
	.quiet {
		color: var(--quiet);
		font-style: normal;
	}
	small {
		font-size: 14px;
	}
	.compared {
		margin-top: 14px;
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
</style>
