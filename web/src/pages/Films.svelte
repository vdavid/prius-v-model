<script lang="ts">
	import { FILMS } from '../films';

	/** Only one plays at a time. */
	function played(event: Event) {
		for (const one of document.querySelectorAll('video')) if (one !== event.target) one.pause();
	}
</script>

<main class="page">
	<h1>Films</h1>
	<p class="lead">
		Made from the model itself. The fluid ones show what’s connected and in which order it fills,
		and not how fast the real one flows.
	</p>
	<ul>
		{#each FILMS as { id, name, text, language } (id)}
			<li>
				<!-- svelte-ignore a11y_media_has_caption: they have no sound, and the words are in the picture. -->
				<video
					src={`/films/${id}.mp4`}
					poster={`/films/${id}.webp`}
					width="1280"
					height="720"
					controls
					loop
					muted
					playsinline
					preload="none"
					aria-label={name}
					onplay={played}
				></video>
				<h2>{name}</h2>
				<p>
					{text}{#if language}<small> {language}.</small>{/if}
				</p>
			</li>
		{/each}
	</ul>
</main>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		gap: clamp(36px, 5vw, 60px) clamp(20px, 3vw, 36px);
		margin-top: clamp(36px, 6vw, 64px);
	}
	li:first-child {
		grid-column: 1 / -1;
	}
	video {
		display: block;
		width: 100%;
		height: auto;
		border-radius: 12px;
		background: #0b1015;
	}
	h2 {
		margin-top: 16px;
		font-size: 21px;
	}
	p {
		max-width: 38em;
		margin-top: 4px;
	}
	li p {
		color: var(--quiet);
	}
	small {
		font-size: inherit;
	}
	@media (max-width: 700px) {
		ul {
			grid-template-columns: 1fr;
		}
	}
</style>
