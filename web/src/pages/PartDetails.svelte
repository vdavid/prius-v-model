<script lang="ts">
	/** What we know about a part. */
	import { tidy } from '../course/words';
	import type { PartFacts } from '../facts';
	import { T } from '../texts';
	import { kilos, upper } from '../words';

	let { part }: { part: PartFacts } = $props();
	const t = T.car;
	const shape = $derived(t.shapes[part.shape]);
	const place = $derived(t.places[part.place]);
</script>

{#if part.purpose}
	<p class="why">
		{tidy(part.purpose.text)}
		{#if part.purpose.sure !== 'known'}<em>({t.sure[part.purpose.sure]})</em>{/if}
	</p>
{:else}
	<p class="why quiet">{t.noPurpose}</p>
{/if}
{#if part.compared}
	<p class="compared">
		<b>{t.compared[part.compared.kind]}.</b>
		{tidy(part.compared.text)}
		{#if part.compared.sure !== 'known'}<em>({t.sure[part.compared.sure]})</em>{/if}
	</p>
{/if}
<h3>{t.howSure}</h3>
<dl>
	{#if shape}<div>
			<dt>{t.shape}</dt>
			<dd><b>{shape.short}.</b> {shape.long}</dd>
		</div>{/if}
	{#if place}
		<div>
			<dt>{t.place}</dt>
			<dd>
				<b>{place.short}.</b>
				{part.place === 'neighbor' && part.beside ? t.beside(part.beside) : place.long}
			</dd>
		</div>
	{/if}
	<div>
		<dt>{t.weight}</dt>
		<dd>
			{#if part.weight}<b>
					{kilos(part.weight)}{(part.quantity ?? 1) > 1 ? t.each : ''}
				</b>{t.published(part.weight.from.join('; '))}{:else}<span class="quiet">
					{t.noWeight}
				</span>{/if}
		</dd>
	</div>
	{#if part.material}<div>
			<dt>{t.material}</dt>
			<dd>{upper(part.material)}</dd>
		</div>{/if}
	{#if part.number}<div>
			<dt>{t.number}</dt>
			<dd>{part.number}</dd>
		</div>{/if}
</dl>
{#if part.features.length}
	<h3>{t.why}</h3>
	<ul>
		{#each part.features as one (one.name)}
			<li>
				<b>{one.name}</b>: {tidy(one.text)}
				<em>
					({t.sure[one.sure]}{one.model === 'missing'
						? `, ${t.missing}`
						: one.model.startsWith('partly')
							? `, ${t.partly}`
							: ''})
				</em>
			</li>
		{/each}
	</ul>
{/if}

<style>
	em,
	.quiet {
		color: var(--quiet);
		font-style: normal;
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
		grid-template-columns: 82px 1fr;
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
