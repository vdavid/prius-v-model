<script lang="ts">
	/** The keys of the car's page, in one small list. */
	import { T } from '../texts';
	import Icon from '../ui/Icon.svelte';

	let { onclose }: { onclose: () => void } = $props();
	const t = T.car;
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
			<h2 id="keys">{t.keysTitle}</h2>
			<button aria-label={t.close} onclick={() => dialog?.close()}><Icon name="x" /></button>
		</header>
		<p>{t.keysHow}</p>
		<dl>
			{#each t.keys as [key, what] (key)}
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
