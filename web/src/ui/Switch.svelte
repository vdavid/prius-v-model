<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		on: boolean;
		onchange: (on: boolean) => void;
		children: Snippet;
	}
	let { on, onchange, children }: Props = $props();
</script>

<button role="switch" aria-checked={on} onclick={() => onchange(!on)}>
	<span class="words">{@render children()}</span>
	<span class="track"><span class="knob"></span></span>
</button>

<style>
	button {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
		width: 100%;
		min-height: 44px;
		padding: 0 4px;
		text-align: left;
	}
	.words {
		display: flex;
		align-items: center;
		gap: 12px;
	}
	.track {
		flex: none;
		width: 38px;
		height: 22px;
		padding: 3px;
		border-radius: 11px;
		background: #353d45;
		transition: background 0.15s;
	}
	.knob {
		display: block;
		width: 16px;
		height: 16px;
		border-radius: 50%;
		background: #aab2b9;
		transition:
			transform 0.15s,
			background 0.15s;
	}
	[aria-checked='true'] .track {
		background: var(--ink);
	}
	[aria-checked='true'] .knob {
		background: var(--page);
		transform: translateX(16px);
	}
</style>
