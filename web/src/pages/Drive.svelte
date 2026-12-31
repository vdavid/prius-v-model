<script lang="ts">
	import manifest from '../generated/manifest.json';
	import { TONES } from '../drive/energy';
	import PowerFlow from '../drive/PowerFlow.svelte';
	import type { DriveScene, State } from '../drive/view/scene';
	import type { Quality } from '../car/pace';
	import type { Manifest } from '../facts';
	import Machinery from '../drive/Machinery.svelte';
	import { num, T } from '../texts';
	import { thousands } from '../words';
	import Icon from '../ui/Icon.svelte';
	import Police from '../drive/Police.svelte';
	import Tire from '../drive/Tire.svelte';
	import Help from '../drive/Help.svelte';
	import Home from '../drive/Home.svelte';
	import Way from '../drive/Way.svelte';
	import { fade } from 'svelte/transition';

	const t = T.drive;

	/** The longest free drive, in meters, and the trip on the least petrol, in l/100 km. */
	const BEST = 'drive-best';
	const LEAST = 'drive-trip-best';
	const QUALITY = 'drive-picture';
	/** Set once one has turned around at the preschool. */
	const TURNED = 'drive-turned';
	/** Browsers may forbid keeping things, and then there's no best run. */
	function kept(name = BEST) {
		try {
			return Number(localStorage.getItem(name)) || 0;
		} catch {
			return 0;
		}
	}
	function keep(name: string, value: number | Quality) {
		try {
			localStorage.setItem(name, String(value));
		} catch {
			// Then it's only kept until the page closes.
		}
	}
	/** The picture's quality, as chosen on an earlier visit. */
	function chosen(): Quality {
		try {
			const quality = localStorage.getItem(QUALITY);
			return quality === 'high' || quality === 'low' ? quality : 'auto';
		} catch {
			return 'auto';
		}
	}
	let scene = $state.raw<DriveScene>();
	let ready = $state(false);
	let failed = $state(false);
	let load = $state.raw({ loaded: 0, all: 1 });
	let now = $state.raw<State>();
	let paused = $state(false);
	/** The “?” is open. The drive stands still meanwhile. */
	let help = $state(false);
	/** The start's card is gone, and the first press on the gas starts the drive. */
	let went = $state(false);
	let loud = $state(false);
	let inside = $state(false);
	/** The car's color display, large in a corner. */
	let large = $state(false);
	/** What turns inside, in the same corner. */
	let machine = $state(false);
	function enlarge() {
		large = !large;
		machine = false;
	}
	function open() {
		machine = !machine;
		large = false;
	}
	let best = $state(kept());
	/** The best one before this run. */
	let before = $state(kept());
	/** The trip on the least petrol before this one, and whether this one was compared with it. */
	let least = $state(0);
	let counted = false;
	/** Whoever has turned around there before only hears how when it takes long: after that many seconds. */
	let turned = $state(!!kept(TURNED));
	const LONG = 8;
	/** Dark for a moment, while the kids get in. */
	let turns = $state(false);
	/** What the kids said last. At the preschool it stays on the card. */
	let said = $state('');
	const trip = $derived(now?.trip);
	const parked = $derived(!!trip && trip.stage !== 'driving');
	/** How to get out of the lot, while one should hear it. */
	const leaves = $derived(
		!turned || (now?.phase === 'driving' && now.driven > LONG) ? trip?.leaves : undefined
	);
	let box = $state({ width: 0, height: 0 });

	const phase = $derived(now?.phase ?? 'ready');
	/** A wreck is shown from outside, whatever the view was. */
	const seated = $derived(inside && !now?.tours);
	/** What the end's card says besides its title. On a low screen, it waits for a tap, so that the car has the room. */
	let more = $state(true);
	let low = $state(0);
	$effect(() => {
		if (phase === 'over') more = innerHeight >= 700;
	});
	$effect(() => scene?.setCovered(phase === 'over' || (paused && now?.free) ? low + 14 : 0));
	const km = (meters: number) =>
		meters < 9950 ? num(meters / 1000, 1) : String(Math.round(meters / 1000));
	/** The engine's temperature, by its coolant. */
	const water = $derived(now ? `${Math.round(now.water)} °C` : '–');
	const per100 = (liters: number | undefined) =>
		liters === undefined ? '–' : liters > 30 ? '30+' : num(liters, 1);
	const tone = $derived(TONES[now?.state ?? 'standing']);
	const battery = $derived(now?.battery ?? 0);
	const kilowatts = $derived(num(Math.abs(battery), Math.abs(battery) < 9.95 ? 1 : 0));
	/** For that many seconds, the pedals and the wheel say what they do. */
	const HINTS = 7;
	const hints = $derived(
		(phase === 'ready' && went) ||
			(phase === 'driving' && (trip?.seconds ?? now?.driven ?? 0) < HINTS && !parked)
	);
	/** Tells the scene where the hedgehog's picture goes. */
	function glimpse(element: HTMLElement) {
		scene?.setFrame(element);
		return () => scene?.setFrame();
	}
	/** Tells it where the reversing camera's picture goes. */
	function behind(element: HTMLElement) {
		scene?.setReverse(element);
		return () => scene?.setReverse();
	}
	/** Lets the scene draw the car's display once more, on this canvas. */
	function mirror(canvas: HTMLCanvasElement) {
		scene?.mirror(canvas);
		return () => scene?.mirror();
	}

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
						if (now?.trip?.leaves === 'turn' && state.phase === 'driving' && !state.trip?.leaves) {
							turned = true;
							keep(TURNED, 1);
						}
						now = state;
						const { all } = state.trip ?? {};
						if (all && !counted) {
							counted = true;
							least = kept(LEAST);
							if (!least || all.per100 < least) keep(LEAST, all.per100);
						}
						if (state.trip || state.phase !== 'over' || state.distance <= best) return;
						best = state.distance;
						keep(BEST, Math.round(best));
					},
					onpress(what) {
						if (what === 'sound') sound();
						else if (what === 'view') look();
						else if (what === 'large') enlarge();
						else if (what === 'machine') open();
						else if (what === 'kids') scene?.glance();
						else if (what === 'road') toRoad();
						else if (what === 'help') help = !help;
						else if (what === 'pause') {
							if (help) help = false;
							else paused = phase === 'driving' && !parked && !paused;
						} else if (what === 'again') again();
					},
					onfail: () => (failed = true)
				});
				made.setQuality(chosen());
				scene = made;
				// For `pnpm smoke`, and for a look from the console.
				Object.assign(window, { drive: made });
			})
			.catch((error: unknown) => {
				console.error(error);
				failed = true;
			});
		return () => {
			gone = true;
			made?.dispose();
			scene = undefined;
		};
	}
	$effect(() => {
		if (box.width && box.height) scene?.setSize(box.width, box.height);
	});
	$effect(() => {
		if (trip?.stage === 'waits') scene?.pickUp();
		if (trip?.line) said = trip.line.text;
	});
	$effect(() => scene?.setPaused(paused || help));

	function again() {
		if (help) return;
		if (paused) return void (paused = false);
		if (phase === 'ready') return void (went = true);
		if (trip?.stage === 'waits') return home();
		if (trip?.stage === 'home') return begin(true);
		if (phase !== 'over') return;
		if (trip) {
			went = true;
			return scene?.goOn();
		}
		begin(false);
	}
	/** The trip, or the endless road. */
	function begin(toSchool: boolean) {
		before = best;
		[went, counted, paused, help, said] = [false, false, false, false, ''];
		scene?.begin(toSchool);
	}
	function home() {
		if (turns) return;
		turns = true;
		setTimeout(() => {
			went = true;
			scene?.goHome();
			setTimeout(() => (turns = false), 350);
		}, 450);
	}
	/** Back onto the road: from beside it, or from another one. */
	function toRoad() {
		if (!parked && !help && (now?.lost || trip?.astray)) scene?.back();
	}
	function sound() {
		loud = !loud;
		scene?.setLoud(loud);
	}
	function look() {
		inside = scene?.look() ?? false;
	}
	/** The window that needs a wash: once it's really dirty, and until it's clean. The front one goes first. */
	let washes = $state<'front' | 'rear'>();
	$effect(() => {
		const { dirt, pumps } = now?.wash ?? {};
		if (!dirt || phase !== 'driving' || parked || paused) washes = undefined;
		else if (pumps) washes = pumps;
		else if (dirt.front > 0.35) washes = 'front';
		else if (washes && dirt[washes] > 0.12) return;
		else washes = dirt.rear > 0.45 ? 'rear' : undefined;
	});
	const hose = (button: HTMLButtonElement) => {
		const stop = () => scene?.spray();
		button.addEventListener('pointerdown', (event) => {
			button.setPointerCapture(event.pointerId);
			scene?.spray(washes);
		});
		button.addEventListener('pointerup', stop);
		button.addEventListener('pointercancel', stop);
		// By a key or a screen reader, it's a short one.
		button.addEventListener('click', ({ detail }) => {
			if (detail) return;
			scene?.spray(washes);
			stop();
		});
	};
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

{#snippet out(what: 'back' | 'turn')}
	<p class="pushed parks note" role="status">{t.leaves[what]}</p>
{/snippet}

<main
	class={{
		inside: seated,
		large: large || machine,
		waits: phase === 'ready',
		parked,
		bare: phase === 'over' || (paused && now?.free)
	}}
	bind:clientWidth={box.width}
	bind:clientHeight={box.height}
>
	<h1 class="unseen">{t.title}</h1>
	<canvas {@attach stage} aria-label={t.canvas}></canvas>

	{#if failed}
		<div class="card">
			<h2>{t.failed}</h2>
			<p>{t.failedWhy}</p>
			<button class="pill main" onclick={() => location.reload()}>{t.reload}</button>
		</div>
	{:else if !ready}
		<div class="card load">
			<p>{t.loading(Math.round((load.loaded / load.all) * 100))}</p>
			<progress max={load.all} value={load.loaded}></progress>
		</div>
	{:else}
		{#if now?.tire?.doing === 'changing'}
			<p class="dark" role="status" transition:fade={{ duration: 500 }}>
				<Icon name="tool" size={30} />{t.changing}
			</p>
		{/if}
		{#if turns}
			<p class="dark" transition:fade={{ duration: 350 }}>
				<Icon name="mood-kid" size={30} />{t.turning}
			</p>
		{/if}
		{#if trip}
			{#if trip.stage !== 'home' && phase !== 'ready'}
				<Way {trip} still={paused || help || phase !== 'driving'} />
			{/if}
		{:else}
			<div class="top">
				<p>
					<b>{km(now?.distance ?? 0)}</b> km
					<span>{t.odometer(thousands(Math.floor(now?.odometer ?? 0)))}</span>
					{#if best}<span>{t.best(km(best))}</span>{/if}
				</p>
			</div>
		{/if}
		<div class="tools">
			<button aria-label={loud ? t.soundOff : t.soundOn} title={t.sound} onclick={sound}>
				<Icon name={loud ? 'volume' : 'volume-off'} />
			</button>
			<button
				aria-label={machine ? t.machine.hide : t.machine.show}
				title="Inside (G)"
				aria-pressed={machine}
				onclick={open}
			>
				<Icon name="engine" />
			</button>
			{#if now?.free}
				<button class="back" aria-label={t.usual} title={t.usualTitle} onclick={look}>
					<Icon name="arrow-back-up" />
				</button>
			{:else}
				<button aria-label={seated ? t.fromBehind : t.fromSeat} title={t.view} onclick={look}>
					<Icon name={seated ? 'car' : 'steering-wheel'} />
				</button>
			{/if}
			{#if phase === 'driving' && !parked}
				<button
					aria-label={paused ? t.goOn : t.pause}
					title={t.pauseTitle}
					onclick={() => (paused = !paused)}
				>
					<Icon name={paused ? 'player-play' : 'player-pause'} />
				</button>
			{/if}
			<button
				aria-label={t.help}
				title={t.helpTitle}
				aria-expanded={help}
				onclick={() => (help = !help)}
			>
				<Icon name="help-circle" />
			</button>
		</div>

		{#if washes && !help}
			<button
				class="wash"
				aria-label={t.wash[`${washes}Title`]}
				title={t.wash[`${washes}Title`]}
				aria-pressed={!!now?.wash?.pumps}
				transition:fade={{ duration: 300 }}
				{@attach hose}
			>
				<Icon name="wiper-wash" /><span>{t.wash[washes]}</span>
				<kbd>{washes === 'front' ? 'J' : 'U'}</kbd>
			</button>
		{/if}

		{#if phase === 'driving' && !paused && (now?.works || !now?.stability)}
			<p class="helps">
				<Icon name={now?.works ? 'car-crash' : 'shield-off'} size={18} />
				{now?.works ? t.helps[now.works] : t.noStability}
			</p>
		{/if}

		<section class="dash" aria-label={t.dash}>
			<div class="pace">
				<p class="speed">
					{Math.round(now?.kmh ?? 0)}<small>km/h{now?.backward ? `, ${t.backward}` : ''}</small>
				</p>
				{#if now?.limit}
					<b
						class={['limit', { fast: now.fast }]}
						role="img"
						aria-label={now.fast ? t.limitFast(now.limit) : t.limit(now.limit)}
						title={t.limit(now.limit)}
					>
						{now.limit}
					</b>
				{/if}
			</div>
			<div class="flow">
				<p>
					<b class={tone}>{t.energy[now?.state ?? 'standing']}</b>
					{#if battery}
						<span class={battery > 0 ? 'out' : 'in'}>{kilowatts} kW</span>
					{/if}
					<span class="charge heat" title={t.engineHeat}>
						<Icon name="temperature" size={18} />{water}
					</span>
					<span class="charge">
						<Icon name="battery-3" size={18} />{Math.round((now?.charge ?? 0) * 100)}%
					</span>
				</p>
				<div class="light">
					<PowerFlow
						{battery}
						engine={now?.engine ?? false}
						moving={battery !== 0 && phase === 'driving'}
						time={now?.time ?? 0}
						still={paused || phase !== 'driving'}
					/>
				</div>
			</div>
			<dl title={t.estimates}>
				<div>
					<dt>{t.average}</dt>
					<dd>{per100(now?.average)}<small>l/100 km</small></dd>
				</div>
				<div class="now">
					<dt>{t.now}</dt>
					<dd>{per100(now?.now)}</dd>
				</div>
				<div class="now heat">
					<dt>{t.engine}</dt>
					<dd>{water}</dd>
				</div>
			</dl>
		</section>

		{#if machine}
			<section class="display machine" aria-label={t.machine.label}>
				<Machinery {scene} {now} />
			</section>
		{/if}
		{#if large}
			<section class="display" aria-label={t.display}>
				<canvas {@attach mirror} aria-hidden="true"></canvas>
				<p>
					<button onclick={() => scene?.page()}>{t.nextPage} <kbd>I</kbd></button>
					<button onclick={() => scene?.trip()}>{t.tripPage} <kbd>O</kbd></button>
				</p>
			</section>
		{/if}

		{#if now?.reverses && !seated && !parked}
			<div class="reverse" role="img" aria-label={t.reverse} {@attach behind}></div>
		{/if}
		{#if now?.offended || (now?.kids && trip?.stage !== 'home')}
			<div
				class={['glimpse', { kids: !now?.offended, waits: trip?.stage === 'waits' }]}
				{@attach glimpse}
				aria-hidden="true"
			></div>
		{/if}
		{#if trip?.line && phase !== 'over' && !parked}
			<p class="says" role="status" transition:fade={{ duration: 250 }}>
				{t.quote(trip.line.text)}
			</p>
		{/if}
		{#if phase === 'driving' && !paused}
			{#if now?.police}
				<Police word={now.police} />
			{:else if now?.tire}
				<Tire tire={now.tire} kmh={now.kmh} change={() => scene?.changeWheel()} />
			{:else if trip?.astray}
				<p class="pushed astray note" role="status" transition:fade={{ duration: 400 }}>
					<span>
						{t.astray[trip.leg]}
					</span>
					<button onclick={() => scene?.back()}>{t.takeBack}</button>
				</p>
			{:else if leaves}
				{@render out(leaves)}
			{:else if trip?.parks}
				<p class="pushed parks note" role="status">{t.parks[trip.parks]}</p>
			{:else if trip?.pushed}
				<p class="pushed note" role="status">
					{#if trip.pushed.motorway}
						<b>{t.pushedMotorway}</b> {t.pushedMotorwayDo(trip.pushed.limit)}
					{:else}
						<b>{t.pushed}</b> {t.pushedDo(trip.pushed.limit)}
					{/if}
				</p>
			{:else if now?.wash?.word}
				<p class="pushed parks note" role="status">{t.wash[now.wash.word.what]}</p>
			{/if}
		{/if}
		{#if phase === 'ready' && went && leaves && !help && !turns}
			{@render out(leaves)}
		{/if}
		{#if phase === 'ready' && !went && !help}
			<div class="card">
				{#if trip}
					<h2>{t.trip}</h2>
					<p>{t.tripText}</p>
				{:else}
					<h2>{t.free}</h2>
					<p>{t.freeText}</p>
				{/if}
				<p class="keys">
					<kbd>↑</kbd>
					{t.keyGas}, <kbd>↓</kbd>
					{t.keyBrake}, <kbd>←</kbd> <kbd>→</kbd>
					{t.keySteer}
				</p>
				<button class="pill main" onclick={again}>{t.drive}</button>
				<button class="other" onclick={() => begin(!trip)}>
					{trip ? t.toFree : t.toTrip}
				</button>
			</div>
		{:else if trip?.stage === 'waits' && !help && !turns}
			<div class={['card', 'met', { low: now?.free }]} role="status">
				<h2>{trip.late ? t.late : t.there}</h2>
				<p>
					{trip.late ? t.lateText : t.thereText}
					{#if trip.there}
						{t.thereFuel(num(trip.there.liters, 2), num(trip.there.per100, 1))}
					{/if}
				</p>
				{#if said}<p class="first">{t.quote(said)}</p>{/if}
				<button class="pill main" onclick={again}>{t.driveHome} <kbd>Enter</kbd></button>
			</div>
		{:else if trip?.stage === 'home' && trip.all && !help}
			<Home {trip} {least} {said} again={() => begin(true)} free={() => begin(false)} />
		{:else if phase === 'over' && now}
			<div class="card low end" role="status" bind:offsetHeight={low}>
				<header>
					<h2>{t.ends[now.end ?? 'car']}</h2>
					<button
						class="fold"
						aria-label={more ? t.less : t.more}
						aria-expanded={more}
						onclick={() => (more = !more)}
					>
						<Icon name="chevron-down" />
					</button>
					<button class="pill main" onclick={again}>
						{trip ? t.resume(trip.resumes) : t.again} <kbd>Enter</kbd>
					</button>
				</header>
				{#if more}
					<p>
						{now.end === 'flat' && now.tire?.by === 'hedgehog' ? t.fineHedgehog : t.fine}
						{now.end === 'flat' ? t.oneSpare : ''}
						{#if trip}
							{t.mended}
						{:else}
							{now.average === undefined
								? t.drove(km(now.distance))
								: t.droveOn(km(now.distance), num(now.average, 1))}
							{now.distance > before && before ? t.record : ''}
						{/if}
					</p>
					{#if now.airbags}
						<p>
							{now.airbags.text}
							{now.airbags.opened ? t.airbags.unlocked : ''}
						</p>
						<p>{now.airbags.fact}</p>
					{/if}
					{#if now.tours || now.free}<p>{t.around}</p>{/if}
				{/if}
			</div>
		{:else if paused && !help}
			<div class={['card', { low: now?.free }]} bind:offsetHeight={low}>
				<h2>{t.paused}</h2>
				<button class="pill main" onclick={() => (paused = false)}>{t.driveOn} <kbd>P</kbd></button>
			</div>
		{/if}
		{#if now?.lost && !trip?.astray && !parked && !paused && !help}
			<button class="road" transition:fade={{ duration: 300 }} onclick={toRoad}>
				<Icon name="arrow-back-up" size={18} />{t.toRoad} <kbd>R</kbd>
			</button>
		{/if}
		{#if hints}
			<p class="steer" transition:fade={{ duration: 400 }}>
				<Icon name="chevron-left" /><Icon name="steering-wheel" size={30} /><Icon
					name="chevron-right"
				/>
				<span>{t.steer}</span>
			</p>
		{/if}
		<div class="pedals">
			<button aria-label={t.brake} {@attach pedal('brake')}>
				<Icon name="arrow-big-down" size={34} />
				{#if hints}<span transition:fade={{ duration: 400 }}>{t.brake}</span>{/if}
			</button>
			<button aria-label={t.gas} {@attach pedal('gas')}>
				<Icon name="arrow-big-up" size={34} />
				{#if hints}<span transition:fade={{ duration: 400 }}>{t.hold}</span>{/if}
			</button>
		</div>
		{#if help}
			<Help
				{scene}
				{now}
				{begin}
				{inside}
				{loud}
				{large}
				{look}
				{sound}
				{enlarge}
				{machine}
				{open}
				close={() => (help = false)}
				keepQuality={(quality) => keep(QUALITY, quality)}
			/>
		{/if}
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
	/* While somebody changes a wheel. */
	.dark {
		position: absolute;
		inset: 0;
		z-index: 1;
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 14px;
		background: #06080b;
		color: var(--quiet);
		font-size: 22px;
	}
	/* The scene draws in it. */
	.glimpse {
		position: absolute;
		top: calc(var(--head) + 58px);
		left: clamp(16px, 2.4vw, 28px);
		width: clamp(150px, 22vw, 330px);
		aspect-ratio: 1.5;
		box-shadow: 0 0 0 3px var(--glass);
		pointer-events: none;
	}
	/* Below the buttons. The scene draws the reversing camera's picture in it. */
	.reverse {
		position: absolute;
		top: calc(var(--head) + 56px);
		right: clamp(12px, 1.8vw, 28px);
		width: clamp(186px, 23vw, 340px);
		aspect-ratio: 142 / 67;
		pointer-events: none;
	}
	/* The car's display is there. */
	.large .reverse {
		right: calc(min(430px, 40vw) + 2 * clamp(12px, 1.8vw, 28px));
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
	.other {
		min-height: 44px;
		padding: 0 12px;
		margin: 18px -12px 0 6px;
		color: var(--quiet);
	}
	/* At the preschool and at home, only the words and the kids count. */
	.parked :is(.dash, .pedals, .display) {
		display: none;
	}
	.pushed {
		position: absolute;
		top: calc(var(--head) + 64px);
		left: 50%;
		width: max-content;
		max-width: min(540px, calc(100% - 32px));
		padding: 12px 20px;
		transform: translateX(-50%);
		border-left: 3px solid var(--fuel);
		border-radius: 12px;
		background: var(--glass);
		pointer-events: none;
	}
	.parks {
		border-left: 0;
	}
	.astray {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: center;
		gap: 0 16px;
		padding: 4px 8px 4px 20px;
		border-left: 0;
	}
	.astray button {
		min-height: 44px;
		padding: 0 14px;
		border-radius: 12px;
		background: var(--lifted);
		pointer-events: auto;
	}
	.pushed b {
		font-weight: 600;
	}
	/* What the kids say, below their picture. */
	.says {
		position: absolute;
		top: calc(var(--head) + 66px + clamp(150px, 22vw, 330px) / 1.5);
		left: clamp(16px, 2.4vw, 28px);
		width: max-content;
		max-width: clamp(150px, 22vw, 330px);
		padding: 8px 14px;
		border-radius: 12px;
		background: var(--glass);
		pointer-events: none;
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
	.card .first {
		color: var(--ink);
	}
	.card .pill {
		margin-top: 18px;
	}
	/* In the driver's seat, what they say is on their picture, since the door mirror is below it. The inner one shows the road, and not them. */
	main.inside {
		--kids: clamp(150px, 22vw, 330px);
		--below: calc(var(--head) + 58px);
	}
	.inside .glimpse:not(.waits) {
		top: var(--below);
		width: var(--kids);
	}
	.inside .glimpse.kids:not(.waits) {
		display: block;
	}
	main.inside .says {
		top: calc(var(--below) + var(--kids) / 1.5 - 6px);
		left: calc(clamp(16px, 2.4vw, 28px) + 6px);
		max-width: calc(var(--kids) - 12px);
		padding: 5px 12px;
		transform: translateY(-100%);
		font-size: 15px;
	}
	/* Words about the police, a tire, or who's behind end where the inner mirror begins, at that part of the picture's height. */
	@media (min-aspect-ratio: 1) {
		main.inside :global(.note) {
			right: calc(50% - 32vh);
			left: auto;
			max-width: min(540px, calc(50% + 32vh - 32px));
			transform: none;
		}
	}
	/* While somebody looks at the car, words lie at the lower end, and what one drives with isn't needed. */
	.bare :is(.dash, .pedals, .steer, .road, .helps, .wash) {
		display: none;
	}
	main .card.low {
		top: auto;
		bottom: 14px;
		left: 50%;
		padding: 14px 22px 16px;
		transform: translateX(-50%);
	}
	.card.end {
		width: min(860px, calc(100% - 24px));
		text-align: left;
	}
	.end header {
		display: flex;
		align-items: center;
		gap: 6px;
	}
	.end h2 {
		margin: 0;
		font-size: 22px;
		line-height: 1.2;
	}
	.end .pill {
		flex: none;
		margin: 0 0 0 auto;
		white-space: nowrap;
	}
	.end p {
		margin-top: 8px;
		font-size: 15px;
	}
	.fold {
		display: grid;
		flex: none;
		place-items: center;
		width: 44px;
		height: 44px;
		color: var(--quiet);
	}
	.fold :global(svg) {
		transition: rotate 0.2s;
	}
	.fold[aria-expanded='false'] :global(svg) {
		rotate: 180deg;
	}
	.tools .back {
		border-radius: 50%;
		background: var(--lifted);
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
	.steer,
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
	/* Beside the buttons. On a phone, above the brake, where the thumb is. */
	.wash {
		position: absolute;
		top: calc(var(--head) + 6px);
		right: calc(clamp(8px, 1.8vw, 20px) + 230px);
		display: flex;
		align-items: center;
		gap: 8px;
		height: 40px;
		padding: 0 12px;
		border-radius: 20px;
		background: var(--glass);
		color: #c6ced5;
		font-size: 15px;
		touch-action: none;
	}
	.wash[aria-pressed='true'] {
		background: var(--lifted);
	}
	/* In the middle, below the car: off the road there's nothing to see there. */
	.road {
		position: absolute;
		bottom: calc(clamp(14px, 3vh, 28px) + 140px);
		left: 50%;
		display: flex;
		align-items: center;
		gap: 8px;
		min-height: 44px;
		padding: 0 16px;
		transform: translateX(-50%);
		border-radius: 22px;
		background: var(--glass);
		color: #c6ced5;
		font-size: 15px;
		white-space: nowrap;
	}
	.helps ~ .road {
		bottom: calc(clamp(14px, 3vh, 28px) + 184px);
	}
	/* On the door, off the wheel and the mirror. */
	main.inside .road {
		bottom: clamp(14px, 3vh, 28px);
		left: clamp(12px, 1.8vw, 28px);
		transform: none;
	}
	/* The large display is there. */
	main.inside.large .road {
		top: calc(var(--head) + 186px);
		bottom: auto;
	}
	/* What the car's own warning lamp would say. */
	.helps {
		position: absolute;
		bottom: calc(clamp(14px, 3vh, 28px) + 140px);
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
	/* Below the bar, off the wheel. */
	.inside .helps {
		top: calc(var(--head) + 146px);
		bottom: auto;
	}
	.dash {
		position: absolute;
		bottom: clamp(14px, 3vh, 28px);
		left: 50%;
		display: grid;
		grid-template-columns: 206px minmax(0, 1fr) auto;
		align-items: center;
		gap: 26px;
		width: min(1000px, calc(100% - 32px));
		padding: 14px 24px 10px;
		transform: translateX(-50%);
		border-radius: 18px;
		background: var(--glass);
		pointer-events: none;
		--light: 74px;
	}
	.dash small {
		margin-left: 6px;
		color: var(--quiet);
		font-size: 14px;
		font-weight: 400;
		letter-spacing: 0;
	}
	.speed {
		font-size: 56px;
		font-weight: 600;
		letter-spacing: -0.03em;
		line-height: 1;
		white-space: nowrap;
	}
	.pace {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
	}
	/* The last sign, as Sweden has it. Too fast, it turns over, as on the car's own display. */
	.limit {
		--size: 54px;
		display: grid;
		flex: none;
		place-items: center;
		width: var(--size);
		height: var(--size);
		border: calc(var(--size) * 0.12) solid #c4161c;
		border-radius: 50%;
		background: #f3c112;
		color: #111;
		font-size: calc(var(--size) * 0.42);
		font-weight: 700;
		letter-spacing: -0.03em;
		line-height: 1;
	}
	.limit.fast {
		border-width: calc(var(--size) * 0.05);
		border-color: #f2ece2;
		background: #c8323c;
		color: #f6f1e6;
	}
	.flow p {
		display: flex;
		align-items: baseline;
		gap: 14px;
		margin-bottom: 6px;
		font-size: 18px;
		line-height: 1.2;
		white-space: nowrap;
	}
	.flow b {
		overflow: hidden;
		font-weight: 600;
		text-overflow: ellipsis;
	}
	.light {
		height: var(--light);
	}
	.fuel {
		color: var(--fuel);
	}
	.out {
		color: var(--use);
	}
	.in {
		color: var(--charge);
	}
	.quiet {
		color: var(--quiet);
	}
	.charge {
		display: flex;
		align-items: center;
		gap: 5px;
		align-self: center;
		margin-left: auto;
		color: #c6ced5;
		font-size: 16px;
	}
	.dash dl {
		display: grid;
		grid-template-columns: 158px 62px 84px;
		gap: 14px;
		margin: 0;
		white-space: nowrap;
	}
	/* Held upright, a phone has it beside the battery instead. */
	.flow .heat {
		display: none;
	}
	.dash dt {
		color: var(--quiet);
		font-size: 15px;
	}
	.dash dd {
		margin: 0;
		font-size: 44px;
		font-weight: 600;
		letter-spacing: -0.02em;
		line-height: 1.15;
	}
	/* On the same line as the large one. */
	.dash .now dd {
		font-size: 28px;
		line-height: calc(44px * 1.15);
	}
	.display {
		position: absolute;
		right: clamp(12px, 1.8vw, 28px);
		bottom: clamp(14px, 3vh, 28px);
		width: min(430px, 40vw);
		padding: 10px;
		border-radius: 18px;
		background: #050607;
		box-shadow: 0 6px 30px rgb(0 0 0 / 0.5);
	}
	/* Its picture is drawn below the page, so nothing may lie over it. */
	.display.machine {
		padding: 0;
		border-radius: 0;
		background: none;
		pointer-events: none;
	}
	.display canvas {
		height: auto;
		border-radius: 6px;
	}
	.display p {
		display: flex;
		justify-content: space-between;
		margin-top: 6px;
	}
	.display kbd {
		margin-left: 4px;
	}
	.display button {
		min-height: 36px;
		padding: 0 8px;
		color: var(--quiet);
		font-size: 15px;
	}
	/* From behind the car, the bar has the corner's place. */
	main:not(.inside) .display {
		top: calc(var(--head) + 56px);
		bottom: auto;
	}
	/* In the driver's seat, only the door to the left of the wheel has nothing on it to see. */
	.inside .display {
		right: auto;
		left: clamp(12px, 1.8vw, 28px);
		width: min(430px, calc(50vw - 27vh - 40px), calc(48.5vh - 100px));
	}
	@media (pointer: coarse) {
		.keys,
		.wash kbd,
		.road kbd,
		.display kbd,
		.main kbd {
			display: none;
		}
		/* Before the first meter there's nothing to read there. */
		.waits .dash,
		.waits .top {
			display: none;
		}
		.waits .card {
			top: calc(var(--head) + 56px);
			padding: 18px 20px 20px;
		}
		.waits .card h2 {
			font-size: 23px;
		}
		/* Where the left thumb is. Fingers go through it, onto the picture. */
		.steer {
			position: absolute;
			bottom: 142px;
			left: 16px;
			display: grid;
			grid-template-columns: repeat(3, auto);
			align-items: center;
			justify-content: center;
			gap: 0 4px;
			width: 142px;
			height: 74px;
			border-radius: 22px;
			background: var(--glass);
			pointer-events: none;
		}
		.steer span {
			grid-column: 1 / -1;
			text-align: center;
		}
		.steer span,
		.pedals span {
			font-size: 13px;
			line-height: 1.2;
			white-space: nowrap;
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
			place-content: center;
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
		.wash {
			top: auto;
			right: 104px;
			bottom: 226px;
			flex-direction: column;
			justify-content: center;
			gap: 0;
			width: 74px;
			height: 50px;
			padding: 0;
			border-radius: 18px;
			font-size: 12px;
			line-height: 1.2;
		}
		.pedals button:active {
			background: var(--lifted);
		}
	}
	@media (max-width: 760px) and (min-height: 521px) {
		.dash {
			--light: 56px;
			grid-template-columns: 1fr auto;
			gap: 8px 16px;
			padding: 12px 18px 8px;
		}
		.flow {
			grid-row: 2;
			grid-column: 1 / -1;
		}
		.speed {
			font-size: 46px;
		}
		.pace {
			justify-content: start;
		}
		.limit {
			--size: 44px;
		}
		.dash dl {
			grid-template-columns: auto 52px;
		}
		.dash dl .heat {
			display: none;
		}
		.flow .heat {
			display: flex;
		}
		/* The bar shows it, too, and there's no room for all. */
		.flow p span:not(.charge) {
			display: none;
		}
		.flow .heat + .charge {
			margin-left: 0;
		}
		.dash dd {
			font-size: 36px;
		}
		.display {
			width: min(300px, 72vw);
		}
		.top span {
			display: none;
		}
	}
	/* From the driver's seat, the bar is up at the sun visor, off the wheel, the road, and the car's displays. */
	.inside .dash {
		--light: 40px;
		top: calc(var(--head) + 8px);
		bottom: auto;
		padding: 8px 22px 6px;
	}
	.inside .flow p {
		margin-bottom: 2px;
	}
	.inside .pedals {
		bottom: 24px;
	}
	@media (pointer: coarse) {
		.inside .wash {
			bottom: 108px;
		}
	}
	/* Below the distance and the buttons, where there's no room between them. */
	@media (max-width: 1860px) {
		.inside .dash {
			top: calc(var(--head) + 52px);
		}
		.inside .card {
			top: max(24%, calc(var(--head) + 168px));
		}
		main.inside {
			--below: calc(var(--head) + 150px);
		}
	}
	@media (max-width: 1340px) {
		.pushed {
			top: calc(var(--head) + 150px);
		}
	}
	.inside .pushed {
		top: calc(var(--head) + 186px);
	}
	/* The words about the tire need that room. */
	@media (max-width: 1240px) {
		.glimpse:not(.kids) {
			top: auto;
			bottom: 214px;
		}
		.inside .glimpse {
			display: none;
		}
	}
	/* The kids' picture goes below the trip's bar, and above the card at the preschool. */
	@media (max-width: 760px) {
		.glimpse.kids {
			top: calc(var(--head) + 76px);
		}
		.says {
			top: calc(var(--head) + 84px + 100px);
			max-width: min(300px, calc(100% - 32px));
		}
		.glimpse.waits {
			left: calc(50% - 105px);
			width: 210px;
		}
		main.inside {
			--kids: 120px;
			--below: calc(var(--head) + 222px);
		}
		main.inside .says {
			top: var(--below);
			left: 148px;
			max-width: calc(100% - 164px);
			transform: none;
			line-height: 1.35;
		}
		/* What one should do lies there meanwhile. */
		main:has(:global(.note)) :is(.glimpse.kids:not(.waits), .says) {
			display: none;
		}
		.met {
			top: calc(var(--head) + 232px);
		}
	}
	/* Held upright, the wheel is as wide as the picture, so the display takes the bar's place. */
	@media (max-aspect-ratio: 1) {
		main.inside :global(.note) {
			top: calc(var(--head) + 213px);
			gap: 3px;
			padding: 4px 14px;
			font-size: 14px;
			line-height: 1.35;
		}
		/* Its button says the rest. */
		.inside :global(.note .short) {
			display: none;
		}
		/* There's room for one of them. */
		.inside:has(:global(.note)) :is(.glimpse, .says) {
			display: none;
		}
		/* Above the pedals and the hint on steering. */
		.road {
			bottom: 300px;
			left: 16px;
			transform: none;
		}
		.helps ~ .road {
			bottom: 372px;
		}
		.helps {
			bottom: 330px;
			left: 16px;
			transform: none;
		}
		.inside .helps {
			top: calc(var(--head) + 222px);
		}
		.pedals,
		.steer {
			bottom: 212px;
		}
		.wash {
			bottom: 296px;
		}
		.inside .display {
			top: calc(var(--head) + 52px);
			right: 0;
			bottom: auto;
			left: 0;
			width: min(276px, 76vw);
			margin: 0 auto;
		}
		.inside.large .dash {
			display: none;
		}
	}
	/* A phone on its side. */
	@media (max-height: 520px) {
		.road,
		.helps ~ .road {
			bottom: 96px;
			left: 178px;
			transform: none;
		}
		/* Beside the kids' picture: below it are the car's numbers. */
		.says {
			top: calc(var(--head) + 58px);
			left: calc(clamp(16px, 2.4vw, 28px) + clamp(150px, 22vw, 330px) + 12px);
			max-width: 280px;
		}
		.glimpse.waits {
			right: 16px;
			left: auto;
			width: 190px;
		}
		.met {
			left: 16px;
			width: calc(100% - 238px);
			transform: none;
		}
		.dash {
			--light: 34px;
			grid-template-columns: auto minmax(0, 1fr) auto;
			gap: 16px;
			width: min(620px, calc(100% - 230px));
			padding: 8px 18px 4px;
			left: 16px;
			transform: none;
		}
		.speed {
			font-size: 36px;
		}
		.limit {
			--size: 36px;
		}
		.dash dl {
			grid-template-columns: auto 40px 52px;
			gap: 10px;
		}
		.dash dd,
		.dash .now dd {
			line-height: 34px;
		}
		.dash dd {
			font-size: 30px;
		}
		.dash .now dd {
			font-size: 21px;
		}
		.dash dt {
			font-size: 13px;
		}
		.flow p {
			font-size: 15px;
		}
		.flow p span:not(.charge) {
			display: none;
		}
		.inside .dash {
			--light: 24px;
			top: calc(var(--head) + 4px);
			right: calc(50% - 32vh);
			left: 88px;
			gap: 14px;
			width: auto;
			padding: 3px 16px;
		}
		main.inside {
			--kids: 120px;
			--below: calc(var(--head) + 76px);
		}
		main.inside .says {
			top: var(--below);
			left: 160px;
			max-width: 230px;
			transform: none;
		}
		.inside:has(:global(.note)) :is(.glimpse, .says) {
			display: none;
		}
		main.inside .tools {
			top: var(--head);
		}
		.inside .tools button {
			height: 36px;
		}
		.inside .display button {
			padding: 0 2px;
			font-size: 12px;
		}
		/* In the bar's place, which it stands in for, above the door mirror. */
		main.inside .display {
			top: calc(var(--head) + 4px);
			bottom: auto;
			left: 104px;
			width: calc((56vh - 124px) * 1.9 + 12px);
		}
		main.inside .display.machine {
			width: 192px;
		}
		.inside.large .dash {
			display: none;
		}
		.helps {
			bottom: 92px;
		}
		.inside .helps {
			top: calc(var(--head) + 72px);
		}
		.inside .top span {
			display: none;
		}
		.inside .speed {
			font-size: 28px;
		}
		.inside .limit {
			--size: 30px;
		}
		.inside .flow p {
			display: none;
		}
		.inside .card {
			top: calc(var(--head) + 56px);
		}
		.display {
			width: 236px;
			padding: 6px;
		}
		.display p {
			margin-top: 0;
		}
		/* Off the climate panel. */
		.inside .pedals {
			right: 10px;
			gap: 6px;
		}
		.inside .pedals button {
			width: 60px;
		}
		.inside .wash {
			right: 76px;
			width: 60px;
		}
		.card {
			top: calc(var(--head) + 8px);
			padding: 16px 24px;
		}
		.pedals,
		.steer {
			bottom: 24px;
		}
		.wash {
			bottom: 108px;
		}
		.waits .card {
			left: 16px;
			width: min(460px, calc(100% - 230px));
			transform: none;
		}
		main:not(.waits) .steer {
			bottom: 100px;
		}
		main.inside .steer {
			bottom: 24px;
		}
	}
	/* On a small one, the words need the room more than the engine's temperature. */
	@media (max-height: 520px) and (max-width: 800px) {
		.dash dl {
			grid-template-columns: auto 40px;
		}
		.dash dl .heat {
			display: none;
		}
	}
	/* The smallest phones, held upright or on their side: the number and the sign say enough without the unit. */
	@media (max-width: 400px), (max-height: 520px) and (max-width: 700px) {
		.speed small {
			display: none;
		}
	}
	@media (max-width: 400px) {
		.speed {
			font-size: 40px;
		}
		.limit {
			--size: 38px;
		}
		.flow p {
			gap: 10px;
			font-size: 16px;
		}
	}
	@media (max-height: 520px) and (max-width: 700px) {
		.flow p .charge {
			display: none;
		}
		.inside .dash {
			right: max(calc(50% - 32vh), 232px);
		}
	}
	/* Beside the car's large display, or below it. */
	@media (max-width: 760px) and (min-height: 521px) {
		.large .reverse {
			top: calc(var(--head) + 296px);
			right: clamp(12px, 1.8vw, 28px);
		}
	}
	@media (max-height: 520px) {
		.large .reverse {
			right: calc(236px + 2 * clamp(12px, 1.8vw, 28px));
		}
	}
</style>
