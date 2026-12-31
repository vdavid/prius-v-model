<script lang="ts">
	/** Plays a lesson: `src/course/`. Which one, and in which language, comes from the address. */
	import Blocks from '../course/Blocks.svelte';
	import Head from '../course/Head.svelte';
	import { addressAt } from '../course/lessons';
	import Rich from '../course/Rich.svelte';
	import type { Step } from '../course/types';
	import { STEP, WORDS } from '../course/words';
	import { route } from '../route.svelte';

	const address = addressAt(route.path)!;
	const { lang, lesson, told } = address;
	const words = WORDS[lang];
	const loading = told.load!();
	let guess = $state<number>();
	/** Up to the guess, and all of them once there is one. */
	function open(steps: Step[]) {
		const gate = steps.findIndex(({ blocks }) => blocks.some((one) => 'guess' in one));
		return guess === undefined && gate >= 0 ? steps.slice(0, gate + 1) : steps;
	}
</script>

<main class="page">
	<Head {address} />
	<h1>{told.name}</h1>
	{#await loading}
		<p class="lead">{words.minutes(lesson.minutes)}</p>
	{:then { default: { goal, steps } }}
		<p class="lead">{words.minutes(lesson.minutes)} <Rich text={goal} /></p>
		<ol>
			{#each open(steps) as step (step.id)}
				<li>
					<h2>{step.name ?? STEP[lang][step.id]}</h2>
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
	ol {
		--indent: clamp(44px, 7vw, 76px);
		counter-reset: step;
		margin-top: clamp(40px, 6vw, 72px);
	}
	ol > li {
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
