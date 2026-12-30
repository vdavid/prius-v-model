<script lang="ts">
	import manifest from '../generated/manifest.json';
	import { LAYERS, type LayerId } from '../car/layers';
	import { RESTING, type CarScene, type Moves } from '../car/scene';
	import { seasonOn } from '../car/season';
	import type { Manifest, PartFacts } from '../facts';
	import Icon from '../ui/Icon.svelte';
	import Switch from '../ui/Switch.svelte';
	import { search } from '../words';
	import PartCard from './PartCard.svelte';

	let { visible }: { visible: boolean } = $props();

	let scene = $state.raw<CarScene>();
	let parts = $state.raw<PartFacts[]>([]);
	let load = $state.raw({ loaded: 0, all: 1, ready: new Set<LayerId>() as ReadonlySet<LayerId> });
	let failed = $state('');
	let attempt = $state(0);

	let hidden = $state.raw<ReadonlySet<LayerId>>(new Set());
	let through = $state(false);
	/** The wheels that this car wears now, until somebody changes them. */
	const now = seasonOn(new Date()) === 'winter';
	let winter = $state(now);
	let apart = $state(0);
	let picked = $state.raw<PartFacts>();
	let alone = $state(false);
	let moves = $state<Moves>(structuredClone(RESTING));
	let turning = $state(true);
	let tab = $state<'layers' | 'move'>('layers');
	let query = $state('');
	/** The sheet on a phone. */
	let open = $state(false);
	let panel = $state<HTMLElement>();
	// Closed, it shows its top.
	$effect(() => {
		if (!open) panel?.scrollTo(0, 0);
	});
	let box = $state({ width: 0, height: 0 });

	const only = $derived(
		hidden.size === LAYERS.length - 1 ? LAYERS.find(({ id }) => !hidden.has(id))!.id : undefined
	);
	const found = $derived(search(parts, query).slice(0, 40));
	const done = $derived(load.loaded >= load.all);
	const mb = (bytes: number) => (bytes / 1e6).toFixed(1);
	const DRIVES = [
		{ name: 'Electric, 50 km/h', kmh: 50, rpm: 0 },
		{ name: 'Engine helps, 50 km/h', kmh: 50, rpm: 1300 },
		{ name: 'Engine on, standing', kmh: 0, rpm: 1000 },
		{ name: '110 km/h', kmh: 110, rpm: 2200 }
	];

	const drives = (kmh: number, rpm: number) => moves.drive?.kmh === kmh && moves.drive.rpm === rpm;

	function stage(canvas: HTMLCanvasElement) {
		let gone = false;
		let made: CarScene | undefined;
		import('../car/scene')
			.then(({ CarScene }) => {
				if (gone) return;
				made = new CarScene(canvas, manifest as unknown as Manifest, {
					onload: (loaded, all, ready) => (load = { loaded, all, ready: new Set(ready) }),
					onparts: (all) => (parts = all),
					onpick: (part) => pick(part),
					onfail: (why) => (failed = why),
					ongrab: () => (turning = false)
				});
				scene = made;
				// For `pnpm smoke`, and for a look from the console.
				Object.assign(window, { car: made });
			})
			.catch((error: unknown) => (failed = String(error)));
		return () => {
			gone = true;
			made?.dispose();
			scene = undefined;
		};
	}
	$effect(() => {
		if (visible && box.width && box.height) scene?.setSize(box.width, box.height);
	});
	$effect(() =>
		scene?.setHidden(
			hidden,
			LAYERS.map(({ id }) => id).filter((id) => hidden.size && !hidden.has(id))
		)
	);
	// The card of a part covers the left, and on a phone the lower half.
	$effect(() =>
		scene?.setAside(
			picked && box.width > 760 ? 170 : 0,
			picked && box.width <= 760 ? -0.17 * box.height : 0
		)
	);
	$effect(() => scene?.setThrough(through));
	$effect(() => scene?.setSeason(winter ? 'winter' : 'summer'));
	$effect(() => scene?.setApart(apart));
	$effect(() => scene?.setMoves($state.snapshot(moves)));
	$effect(() => scene?.setTurning(turning && visible));
	$effect(() => scene?.mark(alone ? undefined : picked?.id));
	$effect(() => scene?.setAlone(alone ? picked?.id : undefined));

	function pick(part: PartFacts | undefined) {
		picked = part;
		if (!part) alone = false;
	}
	/** From the search: the part may be hidden, or behind the body. */
	function find(part: PartFacts) {
		pick(part);
		query = '';
		open = false;
		turning = false;
		if (hidden.has(part.layer)) hidden = new Set([...hidden].filter((id) => id !== part.layer));
		if (!['body', 'doors', 'glass'].includes(part.layer)) through = true;
		const season = scene?.seasonOf(part.id);
		if (season) winter = season === 'winter';
		scene?.goTo(part.id);
	}
	function toggle(id: LayerId) {
		const next = new Set(hidden);
		if (!next.delete(id)) next.add(id);
		hidden = next;
	}
	function show(id: LayerId) {
		if (only === id) return reset();
		hidden = new Set(LAYERS.map((one) => one.id).filter((one) => one !== id));
		turning = false;
		scene?.goToLayer(id);
	}
	function reset() {
		hidden = new Set();
		scene?.goHome();
	}
	function everything() {
		pick(undefined);
		[through, apart, winter, moves] = [false, 0, now, structuredClone(RESTING)];
		reset();
	}
	function key(event: KeyboardEvent) {
		if (!visible || event.metaKey || event.ctrlKey || event.altKey) return;
		const target = event.target as HTMLElement;
		if (event.key === 'Escape') {
			if (query) query = '';
			else pick(undefined);
			return;
		}
		if (target.closest('input, select, textarea')) return;
		if (event.key === '/') {
			event.preventDefault();
			open = true;
			document.querySelector<HTMLInputElement>('#find')?.focus();
			return;
		}
		const step: Record<string, [number, number, number]> = {
			ArrowLeft: [-8, 0, 1],
			ArrowRight: [8, 0, 1],
			ArrowUp: [0, 6, 1],
			ArrowDown: [0, -6, 1],
			'+': [0, 0, 0.88],
			'=': [0, 0, 0.88],
			'-': [0, 0, 1.14]
		};
		if (step[event.key]) {
			event.preventDefault();
			turning = false;
			scene?.nudge(...step[event.key]);
		} else if (event.key === 'x') through = !through;
		else if (event.key === 'h') scene?.goHome();
	}
</script>

<svelte:window onkeydown={key} />

<main class={{ open }}>
	<h1 class="unseen">The car</h1>
	<div class="stage" bind:clientWidth={box.width} bind:clientHeight={box.height}>
		{#key attempt}
			<canvas
				{@attach stage}
				tabindex="0"
				aria-label="The car in 3D. Arrow keys turn it, plus and minus zoom, slash searches."
			></canvas>
		{/key}
	</div>

	{#if failed}
		<div class="failed" role="alert">
			<p><b>The car didn’t load.</b> Your login may have run out, or the connection broke.</p>
			<button class="pill main" onclick={() => ((failed = ''), attempt++)}>Try again</button>
			<button class="pill" onclick={() => location.reload()}>Reload the page</button>
		</div>
	{:else if !done}
		<div
			class="load"
			role="progressbar"
			aria-label="Loading the car"
			aria-valuemin="0"
			aria-valuemax="100"
			aria-valuenow={Math.round((100 * load.loaded) / load.all)}
		>
			<i style:width={`${(100 * load.loaded) / load.all}%`}></i>
			<span>{mb(load.loaded)} of {mb(load.all)} MB</span>
		</div>
	{/if}

	{#if picked}
		<PartCard
			part={picked}
			{alone}
			here={scene?.has(picked.id) ?? false}
			onalone={(on) => (alone = on)}
			onclose={() => pick(undefined)}
			ongo={() => scene?.goTo(picked!.id)}
		/>
	{/if}

	<div class="view" role="group" aria-label="View">
		<button
			aria-pressed={turning}
			title={turning ? 'Stop turning' : 'Turn the car'}
			aria-label={turning ? 'Stop turning' : 'Turn the car'}
			onclick={() => (turning = !turning)}
		>
			<Icon name="rotate-360" />
		</button>
		<button
			aria-pressed={through}
			title="See-through body (x)"
			aria-label="See-through body"
			onclick={() => (through = !through)}
		>
			<Icon name="ghost-2" />
		</button>
		<button title="Put it all back" aria-label="Put it all back" onclick={everything}>
			<Icon name="home" />
		</button>
	</div>

	<aside aria-label="What to show" bind:this={panel}>
		<button
			class="handle"
			aria-expanded={open}
			aria-label={open ? 'Close the panel' : 'Open the panel'}
			onclick={() => (open = !open)}
		>
			<i></i>
		</button>
		<div class="apart">
			<label for="apart">Take it apart</label>
			<input
				id="apart"
				type="range"
				min="0"
				max="1"
				step="0.01"
				bind:value={apart}
				oninput={() => (turning = false)}
			/>
		</div>
		<div class="find">
			<Icon name="search" size={18} />
			<input
				id="find"
				type="search"
				placeholder="Find a part"
				autocomplete="off"
				aria-label="Find a part"
				bind:value={query}
				onfocus={() => (open = true)}
				onkeydown={(event) => event.key === 'Enter' && found[0] && find(found[0])}
			/>
		</div>
		{#if query.trim()}
			<ul class="found" aria-label="Parts found">
				{#each found as part (part.id)}
					<li>
						<button onclick={() => find(part)}>
							<b>{part.name}</b><small>{LAYERS.find(({ id }) => id === part.layer)!.name}</small>
						</button>
					</li>
				{:else}
					<li class="none">
						{parts.length ? 'No part is called that.' : 'The list is still loading.'}
					</li>
				{/each}
			</ul>
		{:else}
			<div class="tabs" role="tablist">
				<button
					role="tab"
					aria-selected={tab === 'layers'}
					onclick={() => ((tab = 'layers'), (open = true))}
				>
					Layers
				</button>
				<button
					role="tab"
					aria-selected={tab === 'move'}
					onclick={() => ((tab = 'move'), (open = true))}
				>
					Move
				</button>
			</div>
			{#if tab === 'layers'}
				<ul class="layers">
					{#each LAYERS as { id, name, icon } (id)}
						<li class={{ off: hidden.has(id) }}>
							<button
								class="toggle"
								role="switch"
								aria-checked={!hidden.has(id)}
								onclick={() => toggle(id)}
							>
								<Icon name={icon} size={20} /><span>{name}</span>
								{#if !load.ready.has(id)}<i class="wait" title="Still loading"></i>{/if}
								<Icon name={hidden.has(id) ? 'eye-off' : 'eye'} size={19} />
							</button>
							<button
								class="only"
								aria-pressed={only === id}
								aria-label={only === id ? 'Show everything' : `Only ${name}`}
								onclick={() => show(id)}
							>
								{only === id ? 'All' : 'Only'}
							</button>
						</li>
					{/each}
				</ul>
			{:else}
				<div class="move">
					<Switch on={moves.doors.fl} onchange={(on) => (moves.doors.fl = on)}>
						Driver’s door
					</Switch>
					<Switch on={moves.doors.fr} onchange={(on) => (moves.doors.fr = on)}>
						Passenger’s door
					</Switch>
					<Switch on={moves.doors.rl} onchange={(on) => (moves.doors.rl = on)}>
						Rear left door
					</Switch>
					<Switch on={moves.doors.rr} onchange={(on) => (moves.doors.rr = on)}>
						Rear right door
					</Switch>
					<Switch on={moves.hood} onchange={(on) => (moves.hood = on)}>Hood</Switch>
					<Switch on={moves.tailgate} onchange={(on) => (moves.tailgate = on)}>Tailgate</Switch>
					<Switch on={moves.wipers} onchange={(on) => (moves.wipers = on)}>Wipers</Switch>
					<Switch on={winter} onchange={(on) => (winter = on)}>Winter wheels</Switch>
					<label class="steer" for="steer">
						Steering wheel <output>
							{moves.steering
								? `${Math.abs(moves.steering)}° ${moves.steering > 0 ? 'left' : 'right'}`
								: 'straight'}
						</output>
					</label>
					<!-- Left on the slider is left on the car, and the joint counts that as more. -->
					<input
						id="steer"
						type="range"
						min="-590"
						max="590"
						step="10"
						value={-moves.steering}
						oninput={(event) => (moves.steering = -event.currentTarget.valueAsNumber || 0)}
					/>
					<h2>Let it run</h2>
					<div class="drives">
						{#each DRIVES as { name, kmh, rpm } (name)}
							<button
								aria-pressed={drives(kmh, rpm)}
								onclick={() => (moves.drive = drives(kmh, rpm) ? undefined : { kmh, rpm })}
							>
								<Icon name={drives(kmh, rpm) ? 'player-pause' : 'player-play'} size={18} />{name}
							</button>
						{/each}
					</div>
					<p>
						Wheels, gears, pistons, and valves turn by their real ratios, 60 times slower. Look at
						“Only Hybrid drive”.
					</p>
				</div>
			{/if}
		{/if}
		<p class="foot"><a href="/credits">Credits</a></p>
	</aside>
</main>

<style>
	main {
		position: relative;
		height: 100dvh;
		overflow: hidden;
	}
	.unseen {
		position: absolute;
		clip-path: inset(50%);
	}
	.stage {
		position: absolute;
		inset: 0 300px 0 0;
	}
	canvas {
		display: block;
		width: 100%;
		height: 100%;
		outline: none;
		touch-action: none;
		cursor: grab;
	}
	canvas:active {
		cursor: grabbing;
	}
	canvas:focus-visible {
		box-shadow: inset 0 0 0 2px var(--use);
	}
	.load {
		position: absolute;
		left: 28px;
		bottom: 30px;
		width: 200px;
		color: var(--quiet);
		font-size: 14px;
	}
	.load::before {
		content: '';
		display: block;
		height: 2px;
		background: var(--line);
	}
	.load i {
		position: absolute;
		top: 0;
		left: 0;
		height: 2px;
		background: var(--ink);
	}
	.load span {
		display: block;
		margin-top: 8px;
	}
	.failed {
		position: absolute;
		inset: 40% 300px auto 0;
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: 12px;
		padding: 0 24px;
		text-align: center;
	}
	.failed p {
		width: 100%;
	}
	.view {
		position: absolute;
		right: 324px;
		bottom: 24px;
		display: flex;
		gap: 4px;
		padding: 4px;
		border-radius: 14px;
		background: var(--glass);
	}
	.view button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
		border-radius: 10px;
		color: var(--quiet);
		transition: color 0.15s;
	}
	.view button:hover {
		color: var(--ink);
	}
	.view [aria-pressed='true'] {
		background: var(--lifted);
		color: var(--ink);
	}

	aside {
		position: absolute;
		inset: 0 0 0 auto;
		display: flex;
		flex-direction: column;
		gap: 14px;
		width: 300px;
		padding: 20px 20px 14px;
		overflow-y: auto;
		background: var(--raised);
	}
	.handle {
		display: none;
	}
	.apart label,
	.steer {
		display: flex;
		justify-content: space-between;
		font-weight: 550;
	}
	.find {
		position: relative;
		color: var(--quiet);
	}
	.find :global(svg) {
		position: absolute;
		top: 13px;
		left: 13px;
		pointer-events: none;
	}
	.find input {
		width: 100%;
		height: 44px;
		padding: 0 12px 0 40px;
		border: 0;
		border-radius: 10px;
		background: var(--lifted);
		color: var(--ink);
		font: inherit;
	}
	.find input::placeholder {
		color: var(--quiet);
		opacity: 1;
	}
	.tabs {
		display: grid;
		grid-template-columns: 1fr 1fr;
		border-bottom: 1px solid var(--line);
	}
	.tabs button {
		min-height: 44px;
		color: var(--quiet);
		font-weight: 600;
	}
	.tabs [aria-selected='true'] {
		color: var(--ink);
		box-shadow: inset 0 -2px var(--ink);
	}
	.layers li {
		display: flex;
		align-items: center;
	}
	.toggle {
		display: flex;
		flex: 1;
		align-items: center;
		gap: 12px;
		min-width: 0;
		min-height: 40px;
		padding: 0 4px;
		text-align: left;
	}
	.toggle span {
		flex: 1;
		line-height: 1.2;
	}
	.toggle :global(svg) {
		color: var(--quiet);
	}
	.off .toggle {
		color: #808a93;
	}
	.wait {
		width: 7px;
		height: 7px;
		border-radius: 50%;
		background: var(--use);
		animation: breathe 1.4s infinite alternate;
	}
	@keyframes breathe {
		to {
			opacity: 0.2;
		}
	}
	.only {
		width: 48px;
		min-height: 40px;
		padding: 0;
		border-radius: 8px;
		color: var(--quiet);
		font-size: 14px;
		text-align: right;
	}
	.only:hover,
	.only[aria-pressed='true'] {
		color: var(--ink);
	}
	.found button {
		display: block;
		width: 100%;
		padding: 9px 4px;
		text-align: left;
	}
	.found button:hover b {
		text-decoration: underline;
	}
	.found b {
		display: block;
		font-weight: 550;
		line-height: 1.25;
	}
	.found small,
	.none,
	.move p,
	.foot {
		color: var(--quiet);
		font-size: 14px;
	}
	.steer {
		margin: 12px 4px 0;
	}
	.steer output {
		color: var(--quiet);
		font-weight: 400;
	}
	.move h2 {
		margin: 18px 4px 6px;
		font-size: 16px;
		font-weight: 550;
	}
	.drives button {
		display: flex;
		align-items: center;
		gap: 12px;
		width: 100%;
		min-height: 44px;
		padding: 0 10px;
		border-radius: 10px;
		text-align: left;
	}
	.drives button:hover {
		background: #1a1f25;
	}
	.drives [aria-pressed='true'] {
		background: var(--lifted);
	}
	.move p {
		margin: 10px 4px 0;
	}
	.foot {
		margin-top: auto;
		padding-top: 8px;
	}

	@media (max-width: 860px) {
		.stage {
			inset: 0 0 118px;
		}
		aside {
			inset: auto 0 0;
			width: auto;
			height: 118px;
			gap: 10px;
			padding: 0 20px calc(12px + env(safe-area-inset-bottom));
			overflow: hidden;
			border-radius: 18px 18px 0 0;
			transition: height 0.25s cubic-bezier(0.2, 0.8, 0.2, 1);
		}
		.open aside {
			height: min(62dvh, 560px);
			overflow-y: auto;
		}
		.handle {
			position: sticky;
			z-index: 1;
			top: 0;
			display: grid;
			flex: none;
			place-items: center;
			height: 28px;
			margin: 0 -20px;
			background: var(--raised);
		}
		.handle i {
			width: 40px;
			height: 4px;
			border-radius: 2px;
			background: #46505a;
		}
		.toggle,
		.only {
			min-height: 46px;
		}
		.view {
			right: 14px;
			bottom: 132px;
			flex-direction: column;
		}
		.open .view {
			display: none;
		}
		.load {
			left: 20px;
			bottom: 138px;
		}
		.failed {
			right: 0;
		}
	}
</style>
