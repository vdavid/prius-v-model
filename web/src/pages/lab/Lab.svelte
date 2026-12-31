<script lang="ts">
	import { lab } from '../../lab/data';
	import { day, T, to } from '../../texts';

	const t = T.lab;

	/** The day of the oldest result that no longer fits the model. */
	const older = Object.values(lab.packs)
		.flatMap(({ old, day }) => (old ? [day] : []))
		.sort()[0];
	const VIEWS = [
		{ id: 'rain', kind: 'live' },
		{ id: 'fluids', kind: 'live' },
		{ id: 'open', kind: 'recorded' },
		{ id: 'balance', kind: 'live' }
	] as const;
</script>

<main class="page">
	<h1>{t.title}</h1>
	<p class="lead">{t.lead}</p>
	{#if older}
		<p class="older" data-older>{t.older(day(older))}</p>
	{/if}
	<ul class="views">
		{#each VIEWS as { id, kind } (id)}
			<li>
				<a href={to(`/lab/${id}`)}>
					<h2>{T.site.names[`/lab/${id}`]}</h2>
					<p>{t.views[id]}</p>
					<small class={{ live: kind === 'live' }}>{t[kind].replace(/\.$/, '')}</small>
				</a>
			</li>
		{/each}
	</ul>
	<h2 class="more">{t.elsewhere}</h2>
	<ul>
		{#each t.more as { path, name, text } (path)}
			<li><a href={to(path)}>{name}</a> <span>{text}</span></li>
		{/each}
	</ul>
</main>

<style>
	.older {
		margin-top: 18px;
		color: var(--fuel);
	}
	.views {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 380px), 1fr));
		gap: 14px;
		margin-top: 48px;
	}
	.views a {
		display: grid;
		align-content: start;
		gap: 8px;
		height: 100%;
		padding: 24px;
		border-radius: 18px;
		background: var(--raised);
		text-decoration: none;
		transition: background 0.15s;
	}
	.views a:hover {
		background: var(--lifted);
	}
	.views h2 {
		font-size: 26px;
		letter-spacing: -0.012em;
	}
	.views p,
	li span {
		color: var(--quiet);
	}
	small {
		color: var(--fuel);
		font-size: 14px;
		font-weight: 600;
	}
	small.live {
		color: var(--charge);
	}
	.more {
		margin: 48px 0 12px;
		font-size: 20px;
	}
	.more + ul {
		display: grid;
		gap: 10px;
	}
</style>
