<script lang="ts">
	/** The top of a lesson: the way back, and the quiet switch between its languages. */
	import { pathOf, type Address } from './lessons';
	import type { Lang } from './types';
	import { LANGS, WORDS } from './words';

	let { address }: { address: Address } = $props();
	const lesson = $derived(address.lesson);
	const lang = $derived(address.lang);
	const others = $derived((Object.keys(lesson.in) as Lang[]).filter((one) => one !== lang));
</script>

<div>
	<p>
		<a href="/course">{WORDS[lang].course}</a><span>
			{lesson.unit === 'kids' ? WORDS[lang].kids : WORDS[lang].unit(+lesson.unit.slice(1))}
		</span>
		{#if lesson.of}<span><a href={pathOf(lesson.of, lang)}>{WORDS[lang].home}</a></span>{/if}
	</p>
	{#each others as one (one)}
		<a href={pathOf(lesson.slug, one)} hreflang={one} lang={one} title={WORDS[one].other}>
			{LANGS[one]}
		</a>
	{/each}
</div>

<style>
	div {
		display: flex;
		justify-content: space-between;
		gap: 16px;
		margin-bottom: 10px;
		color: var(--quiet);
	}
	span::before {
		content: '· ';
	}
	span {
		margin-left: 6px;
		white-space: nowrap;
	}
</style>
