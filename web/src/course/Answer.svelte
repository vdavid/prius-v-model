<script lang="ts">
	/** A question with its answer behind a button. */
	import Rich from './Rich.svelte';
	import type { Lang } from './types';
	import { WORDS } from './words';

	let { ask, answer, lang }: { ask?: string; answer: string; lang: Lang } = $props();
	let open = $state(false);
</script>

<div>
	{#if ask}<p><Rich text={ask} /></p>{/if}
	<button aria-expanded={open} onclick={() => (open = !open)}>
		{open ? WORDS[lang].hide : WORDS[lang].show}
	</button>
	{#if open}<p><Rich text={answer} /></p>{/if}
</div>

<style>
	button {
		min-height: 44px;
		padding: 0;
		color: var(--use);
		text-decoration: underline;
		text-decoration-color: #46617f;
		text-underline-offset: 0.2em;
	}
</style>
