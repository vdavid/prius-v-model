<script lang="ts" module>
	const speaks = navigator.languages.some((one) => one.toLowerCase().startsWith('hu'));
	const wants = chosen() ?? (speaks ? 'hu' : 'en');
	/** In the other language, for those who read that one. Only these three, so that nobody loads all of its texts. */
	const OFFER = {
		en: {
			text: 'This site is in English, too.',
			take: 'Read it in English',
			stay: 'Stay with Hungarian'
		},
		hu: {
			text: 'Ez az oldal magyarul is megvan.',
			take: 'Megnézem magyarul',
			stay: 'Maradok az angolnál'
		}
	};
</script>

<script lang="ts">
	/** One line that offers the other language, to whoever chose it before, or has it in their browser. It never sends anybody there. */
	import { lang } from '../texts';
	import Icon from './Icon.svelte';
	import { choose, chosen, keeps, other } from './language';

	interface Props {
		/** The open path. */
		path: string;
		/** Below, where it lies on no heading. A picture that fills the page has its controls there. */
		low: boolean;
	}
	let { path, low }: Props = $props();
	let offered = $state(wants === other);
</script>

{#if offered}
	<p class={['offer', { low }]} lang={other}>
		<span>{OFFER[other].text}</span>
		<a {...keeps(path)} data-other>{OFFER[other].take}</a>
		<button aria-label={OFFER[other].stay} onclick={() => (choose(lang), (offered = false))}>
			<Icon name="x" size={18} />
		</button>
	</p>
{/if}

<style>
	.offer {
		position: fixed;
		z-index: 6;
		top: calc(var(--head) + 8px);
		right: 12px;
		left: 12px;
		display: flex;
		align-items: center;
		gap: 10px;
		width: fit-content;
		margin: 0 auto;
		padding: 2px 4px 2px 16px;
		border: 1px solid var(--line);
		border-radius: 12px;
		background: rgb(20 24 28 / 0.96);
		font-size: 14px;
	}
	.offer.low {
		top: auto;
		bottom: 14px;
	}
	.offer a {
		white-space: nowrap;
	}
	.offer button {
		display: grid;
		place-items: center;
		min-width: 40px;
		min-height: 40px;
		padding: 0;
		border: 0;
		background: none;
		color: var(--quiet);
	}
</style>
