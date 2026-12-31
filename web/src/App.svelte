<script lang="ts">
	import CarPage from './pages/Car.svelte';
	import { known } from './gallery.svelte';
	import { follow, route } from './route.svelte';
	import { HOME, isIn, sectionAt, SECTIONS } from './sections';
	import Icon from './ui/Icon.svelte';

	/** The car stays, once it was open, so coming back to it takes no time. */
	let opened = $state(false);
	const path = $derived(route.path.replace(/(.)\/$/, '$1'));
	const section = $derived(sectionAt(path));
	const menu = $derived([
		HOME,
		...SECTIONS.flatMap(({ path, name, icon, locked }) =>
			icon && (!locked || known.yes) ? [{ path, name, icon }] : []
		)
	]);
	$effect(() => {
		if (path === '/') opened = true;
		const name = section?.name ?? (path === '/' ? route.about : '');
		document.title = name ? `${name} · Prius Plus` : 'Prius Plus';
		document.documentElement.lang = section?.lang ?? 'en';
	});
</script>

<svelte:window onclick={follow} />

<header class={{ over: path === '/' }}>
	<a class="name" href="/">Prius Plus</a>
	<nav aria-label="Sections">
		{#each menu as { path: to, name, icon } (to)}
			<a href={to} aria-current={isIn(to, path) ? 'page' : undefined}>
				<Icon name={icon} size={20} /><span>{name}</span>
			</a>
		{/each}
	</nav>
</header>

{#if opened || path === '/'}
	<div hidden={path !== '/'}><CarPage visible={path === '/'} /></div>
{/if}
{#if section}
	{#key section}
		{#await section.load() then { default: Page }}
			<Page />
		{:catch}
			<main class="page">
				<h1>This page didn’t load</h1>
				<p class="lead">
					Your login may have run out, or the site was just updated. <a
						href={section.path}
						target="_self"
					>
						Reload it
					</a>.
				</p>
			</main>
		{/await}
	{/key}
{:else if path !== '/'}
	<main class="page">
		<h1>There’s nothing here</h1>
		<p class="lead">This page doesn’t exist, or it moved. The car is <a href="/">over there</a>.</p>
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
