<script lang="ts" module>
	import type { Lang } from '../course/types';
	import { lang } from '../texts';

	/** What somebody chose last. It never sends anybody to another page: it only decides whether the other language gets offered. */
	const KEY = 'language';
	const chosen = (): string | null => {
		try {
			return localStorage.getItem(KEY);
		} catch {
			return null;
		}
	};
	const choose = (which: Lang) => {
		try {
			localStorage.setItem(KEY, which);
		} catch {
			// Some browsers forbid keeping things.
		}
	};
	const other: Lang = lang === 'hu' ? 'en' : 'hu';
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
	/** The quiet switch between the languages in the header, and the one line that offers the other one. Both keep the place. */
	import Icon from './Icon.svelte';
	import { inLang, plain, T } from '../texts';

	interface Props {
		/** The open path. */
		path: string;
		/** Room for the line that offers it. */
		offers: boolean;
		/** Below, where it lies on no heading. A picture that fills the page has its controls there. */
		low: boolean;
	}
	let { path, offers, low }: Props = $props();
	let offered = $state(wants === other);
	const href = $derived(inLang(other, plain(path)));
	/** What's after the path changes without our knowing, so it's read at the click, or when somebody opens the link's menu. */
	function keep(event: Event) {
		const link = event.currentTarget as HTMLAnchorElement;
		link.href = href + location.search + location.hash;
	}
	function take(event: Event) {
		keep(event);
		choose(other);
	}
</script>

<a
	class="switch"
	{href}
	hreflang={other}
	lang={other}
	title={T.site.otherTitle}
	data-other
	onpointerdown={keep}
	onfocus={keep}
	onclick={take}
>
	<span class="long">{T.site.other}</span><span class="short" aria-hidden="true">
		{other.toUpperCase()}
	</span>
</a>
{#if offered && offers}
	<p class={['offer', { low }]} lang={other}>
		<span>{OFFER[other].text}</span>
		<a {href} data-other onpointerdown={keep} onfocus={keep} onclick={take}>{OFFER[other].take}</a>
		<button aria-label={OFFER[other].stay} onclick={() => (choose(lang), (offered = false))}>
			<Icon name="x" size={18} />
		</button>
	</p>
{/if}

<style>
	.switch {
		display: flex;
		flex: none;
		align-items: center;
		min-height: 44px;
		padding: 0 6px;
		color: var(--quiet);
		font-size: 14px;
		text-decoration: none;
	}
	.switch:hover {
		color: var(--ink);
	}
	.short {
		display: none;
	}
	@container (max-width: 860px) {
		.long {
			position: absolute;
			clip-path: inset(50%);
		}
		.short {
			display: inline;
		}
	}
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
