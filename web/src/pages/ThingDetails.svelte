<script lang="ts">
	/** What's in a thing, to go on to. */
	import type { Found, Ref, Things } from '../car/things';
	import type { PartFacts } from '../facts';

	interface Props {
		found: Found;
		things: Things;
		partOf: ReadonlyMap<string, PartFacts>;
		onpick: (ref: Ref) => void;
	}
	let { found, things, partOf, onpick }: Props = $props();
	const inside = $derived(things.inside(found));
	const count = $derived(things.partsOf(found.pieces).length);
	const FEW = 40;
	let all = $state(false);
	const names = $derived(
		inside.parts.flatMap((id) => partOf.get(id) ?? []).sort((a, b) => a.name.localeCompare(b.name))
	);
</script>

<p>{count === 1 ? 'One part' : `${count} different parts`}, {found.pieces.size} pieces in all.</p>
{#if inside.things.length}
	<h3>In it</h3>
	<ul>
		{#each inside.things as { id, name } (id)}
			<li><button onclick={() => onpick(id)}><b>{name}</b></button></li>
		{/each}
	</ul>
{/if}
{#if names.length}
	<h3>{inside.things.length ? 'And these parts' : 'Its parts'}</h3>
	<ul>
		{#each all ? names : names.slice(0, FEW) as { id, name } (id)}
			<li>
				<button onclick={() => onpick(`${things.refOf(id)}@${found.ref}`)}>{name}</button>
			</li>
		{/each}
	</ul>
	{#if !all && names.length > FEW}
		<button class="more" onclick={() => (all = true)}>Show {names.length - FEW} more</button>
	{/if}
{/if}

<style>
	p {
		color: var(--quiet);
		font-size: 15px;
	}
	h3 {
		margin: 16px 0 4px;
		font-size: 16px;
	}
	li button,
	.more {
		width: 100%;
		min-height: 34px;
		padding: 5px 0;
		font-size: 15px;
		line-height: 1.25;
		text-align: left;
	}
	li button:hover {
		text-decoration: underline;
		text-underline-offset: 0.2em;
	}
	b {
		font-weight: 600;
	}
	.more {
		color: var(--quiet);
	}
	@media (max-width: 860px) {
		li button,
		.more {
			min-height: 44px;
		}
	}
</style>
