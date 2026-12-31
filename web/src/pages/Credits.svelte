<script lang="ts">
	import Rich from '../course/Rich.svelte';
	import { CREDITS } from '../credits';
	import { T } from '../texts';

	const t = T.credits;
</script>

<main class="page">
	<h1>{t.title}</h1>
	<p class="lead">{t.lead}</p>

	<section id="use">
		<h2>{t.use}</h2>
		<p>{t.useText}</p>
		<p><Rich text={t.useAsk} /></p>
	</section>
	<section>
		<h2>{t.skin}</h2>
		<p><Rich text={t.skinText} /></p>
	</section>
	<section>
		<h2>{t.names}</h2>
		<p>{t.namesText}</p>
	</section>
	<section>
		<h2>{t.made}</h2>
		<ul>
			{#each CREDITS as { name, by, license, text, url } (name)}
				<li>
					<details>
						<summary>
							<Rich text={t.by(name, t.who[by] ?? by)} />. {t.what[name]}
							<small>{license}</small>
						</summary>
						<p><a href={url} rel="noreferrer" target="_blank">{url.replace('https://', '')}</a></p>
						<pre lang="en">{text}</pre>
					</details>
				</li>
			{/each}
		</ul>
	</section>
</main>

<style>
	section {
		max-width: 46em;
		margin-top: clamp(36px, 5vw, 56px);
	}
	h2 {
		margin-bottom: 10px;
		font-size: 22px;
	}
	#use p + p {
		margin-top: 10px;
	}
	li {
		border-top: 1px solid var(--line);
	}
	summary {
		padding: 14px 0;
		cursor: pointer;
	}
	small {
		color: var(--quiet);
		font-size: 14px;
	}
	pre {
		overflow-x: auto;
		padding: 12px 0 20px;
		color: var(--quiet);
		font:
			13px/1.5 ui-monospace,
			monospace;
		white-space: pre-wrap;
	}
</style>
