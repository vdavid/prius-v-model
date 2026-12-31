<script lang="ts">
	import CarPage from './pages/Car.svelte';
	import { known } from './gallery.svelte';
	import { follow, route } from './route.svelte';
	import { HOME, isIn, isInBoth, sectionAt, SECTIONS } from './sections';
	import { inLang, lang, plain, T, to } from './texts';
	import Icon from './ui/Icon.svelte';
	import Language from './ui/Language.svelte';
	import Offer from './ui/Offer.svelte';

	/** The car stays, once it was open, so coming back to it takes no time. */
	let opened = $state(false);
	const path = $derived(plain(route.path));
	const section = $derived(sectionAt(path));
	const menu = $derived([
		HOME,
		...SECTIONS.flatMap(({ path, name, icon, locked }) =>
			icon && (!locked || known.yes) ? [{ path, name, icon }] : []
		)
	]);
	const both = $derived((path === '/' || !!section) && isInBoth(path));
	$effect(() => {
		if (path === '/') opened = true;
		const name = section?.name ?? (path === '/' ? route.about : T.site.nothing);
		document.title = name ? `${name} · Prius Plus` : 'Prius Plus';
		document.documentElement.lang = section?.locked ? 'en' : lang;
		// The page's own file has them for the first address (prepare/pages.ts), and these follow where one goes from there.
		for (const one of document.querySelectorAll('link[hreflang]')) one.remove();
		if (!both) return;
		for (const [code, which] of [
			['en', 'en'],
			['hu', 'hu'],
			['x-default', 'en']
		] as const)
			document.head.append(
				Object.assign(document.createElement('link'), {
					rel: 'alternate',
					hreflang: code,
					href: location.origin + inLang(which, path)
				})
			);
	});
</script>

<svelte:window onclick={follow} />

<header class={{ over: path === '/' }}>
	<a class="name" href={to('/')}>Prius Plus</a>
	<nav aria-label={T.site.sections}>
		{#each menu as { path: at, name, icon } (at)}
			<a href={to(at)} aria-current={isIn(at, path) ? 'page' : undefined}>
				<Icon name={icon} size={20} /><span>{name}</span>
			</a>
		{/each}
	</nav>
	{#if both}<Language path={route.path} />{/if}
</header>
<!-- Not in the header, whose blur would make it the frame for what's fixed in it. -->
{#if both && path !== '/drive'}
	<Offer path={route.path} low={path !== '/' && !path.startsWith('/lab/')} />
{/if}

{#if opened || path === '/'}
	<div hidden={path !== '/'}><CarPage visible={path === '/'} /></div>
{/if}
{#if section}
	{#key section}
		{#await section.load() then { default: Page }}
			<Page />
		{:catch}
			<main class="page">
				<h1>{T.site.broken}</h1>
				<p class="lead">{T.site.brokenWhy}</p>
				<p><a href={to(section.path)} target="_self">{T.site.reload}</a></p>
			</main>
		{/await}
	{/key}
{:else if path !== '/'}
	<main class="page">
		<h1>{T.site.nothing}</h1>
		<p class="lead">{T.site.nothingWhy} <a href={to('/')}>{T.site.toCar}</a></p>
	</main>
{/if}

<style>
	header {
		container-type: inline-size;
		position: fixed;
		z-index: 5;
		inset: 0 0 auto;
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 16px;
		height: var(--head);
		padding: 0 clamp(16px, 2.4vw, 28px);
		background: rgb(11 13 16 / 0.86);
		backdrop-filter: blur(14px);
	}
	/* Over the car, it ends where the car's panel begins. */
	@media (min-width: 861px) {
		header.over {
			right: 300px;
		}
	}
	header.over {
		background: linear-gradient(rgb(11 13 16 / 0.85), transparent);
		backdrop-filter: none;
		pointer-events: none;
	}
	header.over > * {
		pointer-events: auto;
	}
	.name {
		font-size: 18px;
		font-weight: 700;
		letter-spacing: -0.01em;
		text-decoration: none;
		white-space: nowrap;
	}
	nav {
		display: flex;
		gap: 2px;
		min-width: 0;
		overflow-x: auto;
		scrollbar-width: none;
	}
	nav a {
		display: flex;
		align-items: center;
		gap: 8px;
		min-height: 44px;
		padding: 0 14px;
		border-radius: 10px;
		color: var(--quiet);
		font-weight: 550;
		text-decoration: none;
		transition: color 0.15s;
	}
	nav a:hover,
	nav a[aria-current] {
		color: var(--ink);
	}
	@container (max-width: 860px) {
		nav a {
			flex-direction: column;
			gap: 2px;
			justify-content: center;
			padding: 0 9px;
			font-size: 11.5px;
		}
	}
	/* A phone has room for all entries once the name is gone. The car is the first of them. */
	@container (max-width: 520px) {
		.name {
			display: none;
		}
		nav {
			flex: 1;
			justify-content: space-between;
		}
		nav a {
			padding: 0 5px;
		}
	}
</style>
