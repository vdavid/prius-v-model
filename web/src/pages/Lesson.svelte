<script lang="ts">
	/** Plays a lesson: `src/course/`. Which one, and in which language, comes from the address. */
	import Blocks from '../course/Blocks.svelte';
	import Head from '../course/Head.svelte';
	import { addressAt } from '../course/lessons';
	import Rich from '../course/Rich.svelte';
	import type { Step, StepId } from '../course/types';
	import { STEP, WORDS } from '../course/words';
	import { route } from '../route.svelte';

	const address = addressAt(route.path)!;
	const { lang, lesson, told } = address;
	const words = WORDS[lang];
	const loading = told.load!();
	let guess = $state<number>();
	const nameOf = ({ id, name }: Step) => name ?? STEP[lang][id as StepId];
	/** The page is empty while its content loads, so a link into it has to wait. */
	function arrive() {
		if (location.hash) document.getElementById(decodeURI(location.hash.slice(1)))?.scrollIntoView();
	}
</script>

<main class="page">
	<Head {address} />
	<h1>{told.name}</h1>
	{#await loading}
		<p class="lead">{words.minutes(lesson.minutes)}</p>
	{:then { default: { goal, steps } }}
		<p class="lead">{words.minutes(lesson.minutes)} <Rich text={goal} /></p>
		<nav aria-label={words.parts}>
			{#each steps as step (step.id)}
				<a href={`#${step.at ?? step.id}`}>{nameOf(step)}</a>
			{/each}
		</nav>
		<ol {@attach arrive}>
			{#each steps as step (step.id)}
				<li id={step.at ?? step.id}>
					<h2>{nameOf(step)}</h2>
					<Blocks blocks={step.blocks} {lang} {guess} onguess={(which) => (guess = which)} />
				</li>
			{/each}
		</ol>
	{:catch}
		<p class="lead">
			{words.failed}
			<button class="pill" onclick={() => location.reload()}>{words.reload}</button>
		</p>
	{/await}
</main>

<style>
	/* Less air above than on other pages: the first picture belongs on the first screen. */
	main {
		padding-top: calc(var(--head) + clamp(26px, 3vw, 40px));
	}
	ol {
		--indent: clamp(44px, 7vw, 76px);
		counter-reset: step;
		margin-top: clamp(26px, 3vw, 36px);
	}
	nav {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 18px;
		max-width: 52em;
		margin-top: 14px;
	}
	nav a {
		padding: 6px 0;
		color: var(--quiet);
	}
	/* One line on a phone, so that the first picture is on the first screen. */
	@media (max-width: 760px) {
		nav {
			flex-wrap: nowrap;
			margin: 6px -20px 0;
			padding: 0 20px;
			overflow-x: auto;
			scrollbar-width: none;
			white-space: nowrap;
		}
	}
	ol > li {
		scroll-margin-top: calc(var(--head) + 16px);
		position: relative;
		padding: 0 0 clamp(40px, 6vw, 64px) var(--indent);
		counter-increment: step;
	}
	ol > li::before {
		content: counter(step);
		position: absolute;
		top: -2px;
		left: 0;
		color: var(--quiet);
		font-size: 26px;
		font-weight: 300;
	}
	h2 {
		font-size: 26px;
		letter-spacing: -0.012em;
	}
</style>
