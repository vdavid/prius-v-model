<script lang="ts">
	/** A text with `**bold**` and `[links](/lab)`. */
	import { tidy } from './words';

	let { text }: { text: string } = $props();
	const bits = $derived(
		tidy(text)
			.split(/(\*\*.+?\*\*|\[.+?\]\(.+?\))/)
			.map((bit) => {
				const [, name, to] = bit.match(/^\[(.+)\]\((.+)\)$/) ?? [];
				return bit.startsWith('**') ? { bold: bit.slice(2, -2) } : to ? { name, to } : { bit };
			})
	);
</script>

{#each bits as { bold, name, to, bit }, k (k)}{#if bold}<b>{bold}</b>{:else if to}<a href={to}>
			{name}
		</a>{:else}{bit}{/if}{/each}
