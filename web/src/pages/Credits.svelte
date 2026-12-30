<script lang="ts">
	import { CREDITS } from '../credits';
</script>

<main class="page">
	<h1>Credits</h1>
	<p class="lead">The model is David’s, made part by part. It stands on the work of others.</p>

	<section>
		<h2>The car’s outer skin</h2>
		<p>
			The surface of doors, fenders, side panels, roof, windshield, and tailgate, and the shape of
			handles, mirrors, and spoiler come from
			<a
				href="https://sketchfab.com/3d-models/2012-toyota-prius-v-5fe40140c80a44c2a14a2c7d2028cc22"
				rel="noreferrer"
				target="_blank"
			>
				“2012 Toyota Prius V”
			</a>
			by
			<a href="https://sketchfab.com/niev" rel="noreferrer" target="_blank">Nieve5677</a> (also
			credited as iori308408),
			<a href="https://creativecommons.org/licenses/by/4.0/" rel="noreferrer" target="_blank">
				CC BY 4.0
			</a>. Changed: turned into smooth skins, fitted to photos of the Prius Plus, given a new nose,
			hood, lamps, and rear bumper, and cut into panels that open. Everything inside is ours.
		</p>
	</section>
	<section>
		<h2>Names and labels</h2>
		<p>
			Toyota, Prius, and Hybrid Synergy Drive, the emblem, the badges, and the labels’ texts belong
			to Toyota Motor Corporation. They’re redrawn here so that the model says what the real car
			says. Denso, JTEKT, Koito, Tokico, and other makers own their names on the parts’ labels. None
			of them has anything to do with this site.
		</p>
	</section>
	<section>
		<h2>What the site is made with</h2>
		<ul>
			{#each CREDITS as { name, by, what, license, text, url } (name)}
				<li>
					<details>
						<summary><b>{name}</b> by {by}. {what} <small>{license}</small></summary>
						<p><a href={url} rel="noreferrer" target="_blank">{url.replace('https://', '')}</a></p>
						<pre>{text}</pre>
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
