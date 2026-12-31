<script lang="ts">
	/** Says over a picture that it's on its way, or didn't come. */
	import type { Lang } from './types';
	import { WORDS } from './words';

	let { phase, lang }: { phase: 'loading' | 'failed' | 'here'; lang: Lang } = $props();
	const words = $derived(WORDS[lang]);
</script>

{#if phase !== 'here'}
	<p data-waiting={phase}>
		{#if phase === 'failed'}{words.failed}
			<button class="pill" onclick={() => location.reload()}>{words.reload}</button>
		{:else}{words.loading}{/if}
	</p>
{/if}

<style>
	p {
		position: absolute;
		inset: 45% 0 auto;
		color: var(--quiet);
		text-align: center;
	}
</style>
