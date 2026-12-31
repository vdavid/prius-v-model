<script lang="ts">
	/** The keys of the car's page, in one small list. */
	import Icon from '../ui/Icon.svelte';

	let { onclose }: { onclose: () => void } = $props();
	const KEYS: [string, string][] = [
		['/', 'Find a thing or a part'],
		['O', 'Only what’s picked, or the whole car again'],
		['⌫', 'Hide what’s picked'],
		['Z', 'Undo the last hiding'],
		['A', 'Show all hidden parts again'],
		['L', 'Hide or show all layers'],
		['B', 'Pick the next bigger thing'],
		['G', 'Go to what’s picked'],
		['C', 'Copy a link to what you see'],
		['X', 'See-through body'],
		['H', 'Back to the first view'],
		['← ↑ ↓ →', 'Turn the car'],
		['+ −', 'Closer, or farther away'],
		['Esc', 'Close the card, then show the whole car'],
		['?', 'This list']
	];
	let dialog = $state<HTMLDialogElement>();
	$effect(() => dialog?.showModal());
</script>

<dialog
	bind:this={dialog}
	aria-labelledby="keys"
	{onclose}
	onclick={(event) => event.target === event.currentTarget && event.currentTarget.close()}
>
	<div>
		<header>
			<h2 id="keys">Keys and taps</h2>
			<button aria-label="Close" onclick={() => dialog?.close()}><Icon name="x" /></button>
		</header>
		<p>
			Tap a part to pick it. Tap it again for the thing that it’s in, such as the mirror, then the
			door.
		</p>
		<dl>
			{#each KEYS as [key, what] (key)}
				<div>
					<dt><kbd>{key}</kbd></dt>
					<dd>{what}</dd>
				</div>
			{/each}
		</dl>
	</div>
</dialog>

<style>
	dialog {
		width: min(400px, calc(100vw - 32px));
		max-height: calc(100dvh - 32px);
		padding: 0;
		border: 0;
		border-radius: 18px;
		background: var(--raised);
		color: var(--ink);
	}
	dialog::backdrop {
		background: rgb(5 6 8 / 0.6);
	}
	div:has(> header) {
		padding: 14px 20px 22px;
	}
	header {
		display: flex;
		align-items: center;
		justify-content: space-between;
	}
	h2 {
		font-size: 20px;
	}
	header button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		margin-right: -12px;
		color: var(--quiet);
	}
	p {
		margin-top: 4px;
		margin-bottom: 14px;
		color: var(--quiet);
		font-size: 15px;
	}
	dl {
		display: grid;
		gap: 7px;
		font-size: 15px;
	}
	dl div {
		display: grid;
		grid-template-columns: 88px 1fr;
		align-items: baseline;
	}
	kbd {
		padding: 1px 8px;
		border-radius: 6px;
		background: var(--lifted);
		font: inherit;
		font-weight: 600;
	}
</style>
