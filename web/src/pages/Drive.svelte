<script lang="ts">
	import manifest from '../generated/manifest.json';
	import type { DriveScene, State } from '../drive/view/scene';
	import type { Manifest } from '../facts';
	import Icon from '../ui/Icon.svelte';
	import Police from '../drive/Police.svelte';

	const BEST = 'drive-best';
	/** Browsers may forbid keeping things, and then there's no best run. */
	function kept() {
		try {
			return Number(localStorage.getItem(BEST)) || 0;
		} catch {
			return 0;
		}
	}
	let scene = $state.raw<DriveScene>();
	let ready = $state(false);
	let failed = $state(false);
	let load = $state.raw({ loaded: 0, all: 1 });
	let now = $state.raw<State>();
	let paused = $state(false);
	let loud = $state(false);
	let inside = $state(false);
	let best = $state(kept());
	/** The best one before this run. */
	let before = $state(kept());
	let box = $state({ width: 0, height: 0 });

	const phase = $derived(now?.phase ?? 'ready');
	const km = (meters: number) =>
		meters < 9950 ? (meters / 1000).toFixed(1) : String(Math.round(meters / 1000));
	const DOES: Record<State['mode'], string> = {
		rest: 'Standing, all is quiet',
		electric: 'Electric, the engine is off',
		engine: 'The engine drives',
		both: 'Engine and battery together',
		charging: 'The engine charges the battery',
		braking: 'Braking charges the battery',
		rolling: 'Rolling'
	};
	const ENDS: Record<NonNullable<State['end']>, string> = {
		car: 'That was another car',
		lorry: 'That was a truck',
		tractor: 'That was a slow one ahead',
		truck: 'That was a parked truck',
		board: 'That was the roadworks',
		digger: 'That was a digger',
		elk: 'That was an elk',
		police: 'That was the police, of all cars',
		tree: 'That was a tree',
		rock: 'That was a boulder, left by the ice age',
		house: 'That was somebody’s house',
		bales: 'That was hay, so at least it was soft',
		roll: 'That was the wrong way up',
		stuck: 'That was a lot of snow'
	};
	const LIGHTS: Record<State['lights'], string> = {
		off: 'Lights off',
		position: 'Position lights',
		low: 'Low beams',
		high: 'High beams'
	};
	const HELPS = { abs: 'ABS works', stability: 'Stability control works' };
	// The bar goes to 100 kW on the right, and to 25 on the left.
	const battery = $derived(Math.max(now?.battery ?? 0, 0));
	const engine = $derived(Math.max(now?.engine ?? 0, 0));
	const back = $derived(Math.max(-(now?.battery ?? 0), 0));

	function stage(canvas: HTMLCanvasElement) {
		let gone = false;
		let made: DriveScene | undefined;
		import('../drive/view/scene')
			.then(({ DriveScene }) => {
				if (gone) return;
				made = new DriveScene(canvas, manifest as unknown as Manifest, {
					onload: (loaded, all) => (load = { loaded, all }),
					onready: () => (ready = true),
					onstate(state) {
						now = state;
						if (state.phase !== 'over' || state.distance <= best) return;
						best = state.distance;
						try {
							localStorage.setItem(BEST, String(Math.round(best)));
						} catch {
							// Then it's only kept until the page closes.
						}
					},
					onpress(what) {
						if (what === 'sound') sound();
						else if (what === 'view') look();
						else if (what === 'pause') paused = phase === 'driving' && !paused;
						else if (what === 'again') again();
					},
					onfail: () => (failed = true)
				});
				scene = made;
				// For `pnpm smoke`, and for a look from the console.
				Object.assign(window, { drive: made });
			})
			.catch(() => (failed = true));
		return () => {
			gone = true;
			made?.dispose();
			scene = undefined;
		};
	}
	$effect(() => {
		if (box.width && box.height) scene?.setSize(box.width, box.height);
	});
	$effect(() => scene?.setPaused(paused));

	function again() {
		if (paused) return void (paused = false);
		if (phase !== 'over') return;
		before = best;
		scene?.again();
	}
	function sound() {
		loud = !loud;
		scene?.setLoud(loud);
	}
	function look() {
		inside = scene?.look() ?? false;
	}
	const pedal = (which: 'gas' | 'brake') => (button: HTMLButtonElement) => {
		const set = (down: boolean) => (event: PointerEvent) => {
			if (down) button.setPointerCapture(event.pointerId);
			scene?.setPedal(which, down);
		};
		button.addEventListener('pointerdown', set(true));
		button.addEventListener('pointerup', set(false));
		button.addEventListener('pointercancel', set(false));
	};
</script>

<svelte:document
	onvisibilitychange={() => document.hidden && phase === 'driving' && (paused = true)}
/>

<main class={{ inside }} bind:clientWidth={box.width} bind:clientHeight={box.height}>
	<h1 class="unseen">Drive</h1>
	<canvas {@attach stage} aria-label="The car on a winding road at dusk"></canvas>

	{#if failed}
		<div class="card">
			<h2>The drive didn’t load</h2>
			<p>Your login may have run out, or the site was just updated.</p>
			<button class="pill main" onclick={() => location.reload()}>Reload the page</button>
		</div>
	{:else if !ready}
		<div class="card load">
			<p>Getting the car, {Math.round((load.loaded / load.all) * 100)}%</p>
			<progress max={load.all} value={load.loaded}></progress>
		</div>
	{:else}
		<div class="top">
			<p>
				<b>{km(now?.distance ?? 0)}</b> km
				{#if now?.uses !== undefined}<span>{now.uses.toFixed(1)} l per 100 km</span>{/if}
				{#if best}<span>Best {km(best)} km</span>{/if}
			</p>
		</div>
		<div class="tools">
			<button aria-label={loud ? 'Sound off' : 'Sound on'} title="Sound (M)" onclick={sound}>
				<Icon name={loud ? 'volume' : 'volume-off'} />
			</button>
			<button
				aria-label={inside ? 'Look from behind' : 'Look from the driver’s seat'}
				title="View (C)"
				onclick={look}
			>
				<Icon name={inside ? 'car' : 'steering-wheel'} />
			</button>
			<button
				class={{ dim: now?.lights === 'off' }}
				aria-label="{LIGHTS[now?.lights ?? 'low']}, switch"
				title="{LIGHTS[now?.lights ?? 'low']} (L)"
				onclick={() => scene?.turnLights()}
			>
				<Icon
					name={now?.lights === 'off'
						? 'bulb-off'
						: now?.lights === 'high'
							? 'sun-high'
							: now?.lights === 'position'
								? 'sun-low'
								: 'bulb'}
				/>
			</button>
			<button
				aria-label={now?.stability ? 'Stability control off' : 'Stability control on'}
				title="Stability control (T)"
				onclick={() => scene?.setStability()}
			>
				<Icon name={now?.stability ? 'shield-check' : 'shield-off'} />
			</button>
			{#if phase === 'driving'}
				<button
					aria-label={paused ? 'Go on' : 'Pause'}
					title="Pause (P)"
					onclick={() => (paused = !paused)}
				>
					<Icon name={paused ? 'player-play' : 'player-pause'} />
				</button>
			{/if}
		</div>

		{#if phase === 'driving' && !paused && (now?.works || !now?.stability)}
			<p class="helps">
				<Icon name={now?.works ? 'car-crash' : 'shield-off'} size={18} />
				{now?.works ? HELPS[now.works] : 'Stability control is off'}
			</p>
		{/if}

		<section class="dash" aria-label="Speed and power">
			<p class="speed">
				{Math.round(now?.kmh ?? 0)}<small>km/h{now?.backward ? ', backward' : ''}</small>
			</p>
			<div class="flow">
				<div class="bar" aria-hidden="true">
					<i class="back" style:width="{back}%"></i>
					<i class="battery" style:width="{battery * 0.75}%"></i>
					<i class="engine" style:width="{engine * 0.75}%" style:left="{25 + battery * 0.75}%"></i>
				</div>
				<p>{DOES[now?.mode ?? 'rest']}</p>
			</div>
			<p class="charge">
				<Icon name="battery-3" size={20} />{Math.round((now?.charge ?? 0) * 100)}%
			</p>
		</section>

		{#if phase === 'driving' && !paused && now?.police}<Police word={now.police} />{/if}
		{#if phase === 'ready'}
			<div class="card">
				<h2>Out into the evening</h2>
				<p>
					Stay on the road, and mind snow, ice, trucks, roadworks, and elk. Without stability
					control the car slides more.
				</p>
				<p class="keys">
					<kbd>↑</kbd> <kbd>↓</kbd> <kbd>←</kbd> <kbd>→</kbd> or <kbd>W</kbd> <kbd>A</kbd>
					<kbd>S</kbd> <kbd>D</kbd> to drive, <kbd>Q</kbd> and <kbd>E</kbd> to signal, <kbd>C</kbd> to
					change seats.
				</p>
				<p class="keys">
					<kbd>L</kbd> for the lights, <kbd>T</kbd> for stability control, <kbd>M</kbd> for sound,
					<kbd>P</kbd> to pause.
				</p>
				<p class="touch">Slide a finger over the picture to steer. The pedals are on the right.</p>
			</div>
		{:else if phase === 'over' && now}
			<div class="card" role="status">
				<h2>{ENDS[now.end ?? 'car']}</h2>
				<p>
					Everyone’s fine. You drove {km(now.distance)} km{now.uses === undefined
						? ''
						: ` on ${now.uses.toFixed(1)} l per 100 km`}.
					{#if now.distance > before && before}That’s your longest so far.{/if}
				</p>
				<button class="pill main" onclick={again}>Drive again <kbd>Enter</kbd></button>
			</div>
		{:else if paused}
			<div class="card">
				<h2>Paused</h2>
				<button class="pill main" onclick={() => (paused = false)}>Drive on <kbd>P</kbd></button>
			</div>
		{/if}
		<div class="pedals">
			<button aria-label="Brake" {@attach pedal('brake')}>
				<Icon name="arrow-big-down" size={34} />
			</button>
			<button aria-label="Gas" {@attach pedal('gas')}>
				<Icon name="arrow-big-up" size={34} />
			</button>
		</div>
	{/if}
</main>

<style>
	main {
		position: relative;
		height: 100dvh;
		overflow: hidden;
		background: #1a222d;
		user-select: none;
		-webkit-user-select: none;
	}
	canvas {
		display: block;
		width: 100%;
		height: 100%;
		touch-action: none;
	}
	.unseen {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip-path: inset(50%);
	}
	.card {
		position: absolute;
		top: 24%;
		left: 50%;
		width: min(460px, calc(100% - 32px));
		padding: 24px 28px 26px;
		transform: translateX(-50%);
		border-radius: 20px;
		background: var(--glass);
		backdrop-filter: blur(14px);
		text-align: center;
	}
	.card h2 {
		margin-bottom: 8px;
		font-size: 26px;
		letter-spacing: -0.012em;
	}
	.card p {
		color: var(--quiet);
	}
	.card p + p {
		margin-top: 12px;
	}
	.card .pill {
		margin-top: 18px;
	}
	kbd {
		display: inline-block;
		min-width: 1.7em;
		padding: 0 0.4em;
		border-radius: 6px;
		background: var(--lifted);
		color: var(--ink);
		font: inherit;
		font-size: 0.88em;
		text-align: center;
	}
	.main kbd {
		background: rgb(11 13 16 / 0.12);
		color: inherit;
	}
	.touch,
	.pedals {
		display: none;
	}
	progress {
		width: 100%;
		height: 4px;
		margin-top: 14px;
		overflow: hidden;
		border: 0;
		border-radius: 2px;
		background: var(--lifted);
	}
	progress::-webkit-progress-bar {
		background: var(--lifted);
	}
	progress::-webkit-progress-value {
		background: var(--ink);
	}
	.top {
		position: absolute;
		top: calc(var(--head) + 10px);
		left: clamp(16px, 2.4vw, 28px);
		pointer-events: none;
		text-shadow: 0 1px 8px rgb(11 13 16 / 0.7);
	}
	.top b {
		font-size: 24px;
		font-weight: 600;
	}
	.top span {
		margin-left: 16px;
		color: #c6ced5;
	}
	.tools {
		position: absolute;
		top: calc(var(--head) + 4px);
		right: clamp(8px, 1.8vw, 20px);
		display: flex;
	}
	.tools button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		filter: drop-shadow(0 1px 4px rgb(11 13 16 / 0.7));
	}
	.tools .dim {
		opacity: 0.6;
	}
	/* What the car's own warning lamp would say. */
	.helps {
		position: absolute;
		bottom: calc(clamp(14px, 3vh, 28px) + 98px);
		left: 50%;
		display: flex;
		align-items: center;
		gap: 8px;
		padding: 5px 14px;
		transform: translateX(-50%);
		border-radius: 14px;
		background: var(--glass);
		color: var(--fuel);
		font-size: 14px;
		white-space: nowrap;
		pointer-events: none;
	}
	.inside .helps {
		bottom: 24px;
	}
	.dash {
		position: absolute;
		bottom: clamp(14px, 3vh, 28px);
		left: 50%;
		display: grid;
		grid-template-columns: 150px minmax(0, 1fr) 74px;
		align-items: center;
		gap: 20px;
		width: min(620px, calc(100% - 32px));
		padding: 12px 22px;
		transform: translateX(-50%);
		border-radius: 18px;
		background: var(--glass);
		pointer-events: none;
	}
	.speed {
		font-size: 46px;
		font-weight: 600;
		letter-spacing: -0.03em;
		line-height: 1;
		white-space: nowrap;
	}
	.speed small {
		margin-left: 6px;
		color: var(--quiet);
		font-size: 14px;
		font-weight: 400;
		letter-spacing: 0;
	}
	.bar {
		position: relative;
		height: 8px;
		overflow: hidden;
		border-radius: 4px;
		background: var(--lifted);
	}
	.bar::after {
		content: '';
		position: absolute;
		inset: 0 auto 0 calc(25% - 1px);
		width: 2px;
		background: var(--quiet);
	}
	.bar i {
		position: absolute;
		top: 0;
		bottom: 0;
		left: 25%;
		transition:
			width 0.12s linear,
			left 0.12s linear;
	}
	.bar .back {
		right: 75%;
		left: auto;
		background: var(--charge);
	}
	.bar .battery {
		background: var(--use);
	}
	.bar .engine {
		background: var(--fuel);
	}
	.flow p {
		margin-top: 7px;
		color: var(--quiet);
		font-size: 14px;
		line-height: 1.2;
	}
	.charge {
		display: flex;
		align-items: center;
		gap: 6px;
	}
	@media (pointer: coarse) {
		.keys,
		.main kbd {
			display: none;
		}
		.touch {
			display: block;
		}
		.pedals {
			position: absolute;
			right: 16px;
			bottom: 142px;
			display: flex;
			align-items: end;
			gap: 14px;
		}
		.pedals button {
			display: grid;
			place-items: center;
			width: 74px;
			height: 74px;
			border-radius: 22px;
			background: var(--glass);
			touch-action: none;
		}
		.pedals button:last-child {
			height: 108px;
		}
		.pedals button:active {
			background: var(--lifted);
		}
	}
	@media (max-width: 640px) {
		.dash {
			grid-template-columns: 1fr auto;
			gap: 8px 16px;
			padding: 12px 18px;
		}
		.flow {
			grid-row: 2;
			grid-column: 1 / -1;
		}
		.speed {
			font-size: 38px;
		}
	}
	/* From the driver's seat, the bar is up at the sun visor, off the wheel and the road. */
	.inside .dash {
		top: calc(var(--head) + 8px);
		bottom: auto;
	}
	.inside .pedals {
		bottom: 24px;
	}
	/* Below the distance and the buttons, where there's no room between them. */
	@media (max-width: 1340px) {
		.inside .dash {
			top: calc(var(--head) + 52px);
		}
		.inside .card {
			top: max(24%, calc(var(--head) + 168px));
		}
	}
	@media (max-height: 520px) and (min-width: 641px) {
		.inside .dash {
			top: calc(var(--head) + 4px);
			grid-template-columns: auto minmax(0, 1fr) auto;
			right: 164px;
			left: auto;
			gap: 14px;
			width: min(440px, calc(100% - 412px));
			padding: 5px 16px;
			transform: none;
		}
		.inside .top span + span {
			display: none;
		}
		.inside .speed {
			font-size: 28px;
		}
		.inside .flow p {
			display: none;
		}
		.inside .card {
			top: calc(var(--head) + 56px);
		}
	}
</style>
