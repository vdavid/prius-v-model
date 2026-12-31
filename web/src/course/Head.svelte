<script lang="ts">
	/** The top of a lesson: the way back. The switch to the other language is in the site's header. */
	import { pathOf, type Address } from './lessons';
	import { inLang } from '../texts';
	import { WORDS } from './words';

	let { address }: { address: Address } = $props();
	const lesson = $derived(address.lesson);
	const lang = $derived(address.lang);
</script>

<div>
	<p>
		<a href={inLang(lang, '/course')}>{WORDS[lang].course}</a><span>
			{lesson.unit === 'kids' ? WORDS[lang].kids : WORDS[lang].unit(+lesson.unit.slice(1))}
		</span>
		{#if lesson.of}<span><a href={pathOf(lesson.of, lang)}>{WORDS[lang].home}</a></span>{/if}
	</p>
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
