<script lang="ts">
	import manifest from '../generated/manifest.json';
	import type { GearScene, Speeds } from '../car/gears';
	import type { Motion } from '../car/motion';
	import type { Manifest } from '../facts';
	import Icon from '../ui/Icon.svelte';
	import { thousands } from '../words';

	let guess = $state<number>();
	let kmh = $state(0);
	let rpm = $state(1000);
	let run = $state(!matchMedia('(prefers-reduced-motion: reduce)').matches);
	let motion = $state.raw<Motion>();
	let gears = $state.raw<GearScene>();
	let speedsOf = $state.raw<typeof GearScene.speeds>();
	let failed = $state(false);
	let size = $state(0);
	let answer = $state(false);

	const GUESSES = ['It stands still', 'It turns forward, slowly', 'It turns backward, fast'];
	const CASES = [
		{ name: '50, engine off', kmh: 50, rpm: 0 },
		{ name: 'Standing, engine on', kmh: 0, rpm: 1000 },
		{ name: '50, engine on', kmh: 50, rpm: 1100 },
		{ name: '90, engine on', kmh: 90, rpm: 1800 }
	];
	const now = $derived<Speeds | undefined>(motion && speedsOf?.(motion, kmh, rpm));
	const says = $derived(
		!now
			? ''
			: Math.abs(now.generator) < 60
				? 'The generator all but stands still.'
				: now.generator < 0
					? 'The generator turns backward, against the ring.'
					: kmh
						? 'The generator turns forward, with the engine.'
						: 'The wheels hold the ring, so all of it goes to the generator.'
	);

	function stage(canvas: HTMLCanvasElement) {
		let made: GearScene | undefined;
		let gone = false;
		import('../car/gears')
			.then(({ GearScene }) => {
				if (gone) return;
				made = new GearScene(
					canvas,
					manifest as unknown as Manifest,
					(one) => (motion = one),
					() => (failed = true)
				);
				speedsOf = GearScene.speeds;
				gears = made;
			})
			.catch(() => (failed = true));
		return () => {
			gone = true;
			made?.dispose();
		};
	}
	$effect(() => gears?.setSize(size));
	$effect(() => gears?.set({ kmh, rpm, run }));
</script>

<main class="page">
	<p class="back"><a href="/course">Course</a> · Unit 2, the power split</p>
	<h1>The generator that runs backward</h1>
	<p class="lead">
		About 18 minutes. By the end, you can work out the generator’s speed for any road speed and
		engine speed.
	</p>

	<ol>
		<li>
			<h2>Remember</h2>
			<p>Two questions, from memory:</p>
			<ul>
				<li>What sits on the sun, the carrier, and the ring?</li>
				<li>If the ring stands still, what does the sun do when the engine turns?</li>
			</ul>
			<details>
				<summary>Show the answers</summary>
				<p>
					The generator sits on the sun in the middle, the engine on the carrier with its four
					planets, and the wheels hang on the ring outside. With the ring held still, the sun turns
					the same way as the engine, and 3.6 times as fast.
				</p>
			</details>
		</li>
		<li>
			<h2>Predict</h2>
			<p>You drive 50 km/h, and the engine is off. What does the generator do?</p>
			<div class="opts">
				{#each GUESSES as text, k (text)}<button
						class="pill"
						aria-pressed={guess === k}
						onclick={() => (guess = k)}
					>
						{text}
					</button>{/each}
			</div>
			<p class="quiet" aria-live="polite">
				{guess === undefined
					? 'Pick one. A guess that you’ve made is what makes the answer stick, so the rest opens after it.'
					: guess === 2
						? 'Noted. How fast, do you think? Now turn it, and see.'
						: 'Noted. Now turn it, and see if it agrees.'}
			</p>
		</li>
		{#if guess !== undefined}
			<li>
				<h2>Turn it</h2>
				<p>
					These are the car’s own gears from the model, cut open in front of the planets and seen
					from the engine.
				</p>
				<div class="try">
					<div class="stage" bind:clientWidth={size}>
						<canvas {@attach stage} aria-label={`The power split. ${says}`}></canvas>
						{#if failed}<p class="wait">
								The gears didn’t load. <button class="pill" onclick={() => location.reload()}>
									Reload the page
								</button>
							</p>{:else if !motion}<p class="wait">Loading the gears</p>{/if}
					</div>
					<div class="ctl">
						<p class="big">
							{now ? thousands(now.generator) : '–'} <small>rpm, the generator</small>
						</p>
						<p class="says" aria-live="polite">{says}</p>
						<label for="kmh">
							<span class="who wheels">Road speed, turns the ring</span><output>{kmh} km/h</output>
						</label>
						<input id="kmh" type="range" min="0" max="120" step="5" bind:value={kmh} />
						<label for="rpm">
							<span class="who engine">Engine, turns the carrier</span><output>
								{thousands(rpm)} rpm
							</output>
						</label>
						<input id="rpm" type="range" min="0" max="3000" step="50" bind:value={rpm} />
						<div class="opts">
							{#each CASES as one (one.name)}<button
									class="pill small"
									aria-pressed={kmh === one.kmh && rpm === one.rpm}
									onclick={() => ([kmh, rpm] = [one.kmh, one.rpm])}
								>
									{one.name}
								</button>{/each}
						</div>
						<p class="quiet slow">
							<button aria-label={run ? 'Pause' : 'Play'} onclick={() => (run = !run)}>
								<Icon name={run ? 'player-pause' : 'player-play'} size={18} />
							</button>200 times slower than real. <span class="who generator">Blue</span> is the generator.
						</p>
					</div>
				</div>
			</li>
			<li>
				<h2>Name the rule</h2>
				<p class="eq">30 × generator + 78 × ring = 108 × engine</p>
				<p>
					30 and 78 are the teeth on sun and ring. At 50 km/h the ring turns at 1,556 rpm. With the
					engine at 0, the generator has to turn at −4,044. Work that out by hand once, and then
					check it above.
				</p>
			</li>
			<li>
				<h2>Break it</h2>
				<p>Stay at 50 km/h. At what engine speed does the generator stand still?</p>
				<button class="pill" aria-expanded={answer} onclick={() => (answer = !answer)}>
					{answer ? 'Hide the answer' : 'Show the answer'}
				</button>
				{#if answer}<p>
						About 1,123 rpm. Below that it runs backward, above it forward. So the car can pick the
						engine speed it likes at any road speed. That’s the gearbox.
					</p>{/if}
			</li>
			<li>
				<h2>Check it on your car</h2>
				<p>
					Open your last drive and find a stretch at 40 to 60 km/h with the engine at 0 rpm. Work
					out what the generator did there.
				</p>
			</li>
			<li>
				<h2>How sure is this?</h2>
				<ul>
					<li><b>Published</b>: 3.703 turns of the ring for one of the wheels.</li>
					<li>
						<b>Counted by a lab</b>: 30, 23, and 78 teeth, on a 2010 Prius with the same type of
						transaxle. Yours is likely the same.
					</li>
					<li><b>Guessed</b>: nothing that this lesson asks about.</li>
				</ul>
			</li>
			<li>
				<h2>Keep it</h2>
				<p>Ask yourself these again in a few weeks:</p>
				<ul>
					<li>50 km/h, engine off: which way does the generator turn, and why?</li>
					<li>Ring at 0, engine at 1,000 rpm: how fast is the generator?</li>
					<li>Which part of the power split do the wheels hang on?</li>
				</ul>
				<p>And a new case, without the gears: 90 km/h, engine at 1,800. Backward or forward?</p>
				<details>
					<summary>Show the answer</summary>
					<p>Backward, at about 800 rpm.</p>
				</details>
			</li>
		{/if}
	</ol>
</main>

<style>
	.back,
	.quiet {
		color: var(--quiet);
	}
	.back {
		margin-bottom: 10px;
	}
	ol {
		counter-reset: step;
		margin-top: clamp(40px, 6vw, 72px);
	}
	ol > li {
		position: relative;
		padding: 0 0 clamp(40px, 6vw, 64px) clamp(44px, 7vw, 76px);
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
	li > p,
	li > ul,
	li > details,
	li > .pill {
		max-width: 40em;
		margin-top: 12px;
	}
	ul {
		display: grid;
		gap: 6px;
		padding-left: 1.1em;
		list-style: disc;
	}
	summary {
		min-height: 44px;
		align-content: center;
		color: var(--use);
		cursor: pointer;
	}
	.opts {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		margin-top: 16px;
	}
	.pill[aria-pressed='true'] {
		background: var(--ink);
		color: var(--page);
	}
	.small {
		padding: 0 14px;
		font-size: 15px;
	}
	.try {
		display: grid;
		grid-template-columns: minmax(0, 1.15fr) minmax(280px, 1fr);
		gap: clamp(20px, 4vw, 48px);
		align-items: center;
		margin-top: 20px;
	}
	.stage {
		position: relative;
		aspect-ratio: 1;
	}
	canvas {
		display: block;
		width: 100%;
		height: 100%;
	}
	.wait {
		position: absolute;
		inset: 45% 0 auto;
		color: var(--quiet);
		text-align: center;
	}
	.big {
		font-size: clamp(44px, 6vw, 66px);
		font-weight: 600;
		letter-spacing: -0.03em;
		line-height: 1;
	}
	.big small {
		color: var(--quiet);
		font-size: 17px;
		font-weight: 400;
		letter-spacing: 0;
	}
	.says {
		min-height: 3em;
		margin: 10px 0 14px;
	}
	label {
		display: flex;
		justify-content: space-between;
		gap: 12px;
		margin-top: 10px;
	}
	.who::before {
		content: '';
		display: inline-block;
		width: 10px;
		height: 10px;
		margin-right: 8px;
		border-radius: 50%;
		background: #3d9bff;
	}
	.engine::before {
		background: #ff8a1f;
	}
	.wheels::before {
		background: #2fce7c;
	}
	.slow {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0 6px;
		margin-top: 12px;
		font-size: 14px;
	}
	.slow button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		margin-left: -13px;
		color: var(--ink);
	}
	.eq {
		font-size: clamp(20px, 3vw, 30px);
		font-weight: 600;
		letter-spacing: -0.01em;
	}
	@media (max-width: 760px) {
		.try {
			grid-template-columns: 1fr;
			margin-left: -44px;
		}
	}
</style>
