<script lang="ts">
	import data from '../generated/course.json';
	import type { Course, Mark } from '../facts';
	import Icon from '../ui/Icon.svelte';

	const course = data as Course;
	/** The one that's made, by its name in docs/course.md. */
	const MADE = 'The generator that runs backward';
	const MARKS: Record<Mark, string> = {
		ready: 'planned',
		fix: 'planned, the model needs a change first',
		missing: 'planned, the model lacks the main part'
	};
	const units = course.flatMap((group) => group.units);
	const lessons = units.flatMap((unit) => unit.lessons).length;
</script>

<main class="page">
	<h1>Learn this car, down to its notches</h1>
	<p class="lead">
		{units.length} units, from what makes it a Prius to why a part has the shape it has. One of {lessons}
		lessons works today. The rest is a plan, and waits for the model.
	</p>

	<a class="first" href="/course/generator">
		<span>
			<small>Unit 2, lesson 2 · 18 minutes</small>
			<b>{MADE}</b>
			<span class="q">You drive 50 km/h, and the engine is off. What does the generator do?</span>
		</span>
		<span class="pill main"><Icon name="player-play" size={18} />Start</span>
	</a>
	<p class="intro"><a href="/hu/course/generator" lang="hu">Magyarul is megvan</a></p>

	{#each course as { name, intro, units: list } (name)}
		<section>
			<h2>{name}</h2>
			<p class="intro">{intro}</p>
			{#each list as { id, number, name: unit, question, lessons: all, gaps } (id)}
				<details {id}>
					<summary>
						<span class="n">{number}</span>
						<span><b>{unit}</b><span class="q">{question}</span></span>
						<Icon name="chevron-down" />
					</summary>
					<ol>
						{#each all as { name: lesson, mark, goal } (lesson)}
							<li>
								{#if lesson === MADE}<a href="/course/generator">{lesson}</a>
									<em class="on">ready to play</em>{:else}<b>{lesson}</b>
									<em>{MARKS[mark]}</em>{/if}
								<p>{goal}</p>
							</li>
						{/each}
					</ol>
					{#if gaps}<p class="gaps"><b>What the model still lacks for it:</b> {gaps}</p>{/if}
				</details>
			{/each}
		</section>
	{/each}
</main>

<style>
	.first {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 24px;
		margin-top: clamp(32px, 5vw, 56px);
		padding: clamp(22px, 3.4vw, 36px);
		border-radius: 18px;
		background: var(--raised);
		text-decoration: none;
		transition: background 0.15s;
	}
	.first:hover {
		background: var(--lifted);
	}
	.first b,
	.first small,
	.q {
		display: block;
	}
	.first b {
		margin: 6px 0;
		font-size: clamp(22px, 3vw, 30px);
		letter-spacing: -0.012em;
	}
	small,
	.q,
	.intro,
	em,
	ol p,
	.gaps {
		color: var(--quiet);
		font-style: normal;
	}
	section {
		margin-top: clamp(48px, 7vw, 84px);
	}
	h2 {
		font-size: 26px;
		letter-spacing: -0.012em;
	}
	.intro {
		max-width: 40em;
		margin: 8px 0 18px;
	}
	details {
		border-top: 1px solid var(--line);
	}
	summary {
		display: grid;
		grid-template-columns: 32px 1fr auto;
		gap: 12px;
		align-items: center;
		padding: 18px 0;
		cursor: pointer;
		list-style: none;
	}
	summary::-webkit-details-marker {
		display: none;
	}
	summary b {
		font-size: 19px;
		font-weight: 600;
	}
	summary > :global(svg) {
		color: var(--quiet);
		transition: transform 0.2s;
	}
	[open] summary > :global(svg) {
		transform: rotate(180deg);
	}
	.n {
		align-self: start;
		padding-top: 1px;
		color: var(--quiet);
		font-size: 19px;
	}
	ol {
		display: grid;
		gap: 16px;
		padding: 4px 0 20px 44px;
	}
	ol b,
	ol a {
		font-weight: 600;
	}
	em {
		margin-left: 6px;
		font-size: 14px;
	}
	.on {
		color: var(--charge);
	}
	.gaps {
		max-width: 46em;
		padding: 0 0 26px 44px;
		font-size: 15px;
	}
	.gaps b {
		font-weight: 600;
	}
</style>
