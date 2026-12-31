<script lang="ts">
	import { tick, untrack } from 'svelte';
	import manifest from '../generated/manifest.json';
	import { read, write } from '../car/address';
	import { LAYERS, SKIN, type LayerId } from '../car/layers';
	import { Looking } from '../car/looking.svelte';
	import { RESTING, type CarScene, type Moves, type Which } from '../car/scene';
	import { seasonOn } from '../car/season';
	import { Things, type Found, type Ref, type Thing } from '../car/things';
	import type { Manifest, PartFacts } from '../facts';
	import { route } from '../route.svelte';
	import Icon from '../ui/Icon.svelte';
	import Switch from '../ui/Switch.svelte';
	import { num, T, to } from '../texts';
	import { search } from '../words';
	import Card from './Card.svelte';
	import Keys from './Keys.svelte';
	import PartDetails from './PartDetails.svelte';
	import ThingDetails from './ThingDetails.svelte';

	let { visible }: { visible: boolean } = $props();
	const t = T.car;
	/** This page's own address: `/`, or `/hu/`. */
	const HERE = to('/');
	const here = () => location.pathname === HERE || `${location.pathname}/` === HERE;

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
	const look = new Looking();
	const { picked, only, things } = $derived(look);
	/** An address asked for something that we don't know. */
	let unknown = $state('');
	let help = $state(false);
	/** The list of all things is open. */
	let listed = $state(false);
	let moves = $state<Moves>(structuredClone(RESTING));
	let turning = $state(true);
	let tab = $state<'layers' | 'move'>('layers');
	let query = $state('');
	/** The sheet on a phone. */
	let open = $state(false);
	let panel = $state<HTMLElement>();
	/** How tall somebody pulled the sheet, and how tall it is while they pull, in pixels. */
	let tall = $state<number>();
	let pulled = $state<number>();
	/** The sheet's height when it only shows its top, and what it needs at least to count as open. */
	const LOW = 170;
	const OPEN = 230;
	/** The handle's last press was a pull, so the click that comes after it says nothing. */
	let pulls = false;
	/** Takes the sheet's upper edge along. A tap still opens and closes it. */
	function pull(event: PointerEvent & { currentTarget: HTMLElement }) {
		if (!panel || !event.isPrimary || event.button) return;
		const { currentTarget: handle, clientY: from, pointerId } = event;
		const before = panel.offsetHeight;
		pulls = false;
		handle.setPointerCapture(pointerId);
		const move = ({ clientY }: PointerEvent) => {
			if (!pulls && Math.abs(clientY - from) < 5) return;
			pulls = true;
			pulled = Math.max(LOW / 2, Math.min(before + from - clientY, innerHeight * 0.88));
		};
		const end = () => {
			handle.removeEventListener('pointermove', move);
			if (pulled === undefined) return;
			open = pulled > OPEN;
			if (open) tall = pulled;
			pulled = undefined;
		};
		handle.addEventListener('pointermove', move);
		handle.addEventListener('lostpointercapture', end, { once: true });
	}
	// Closed, it shows its top.
	$effect(() => {
		if (!open) panel?.scrollTo(0, 0);
	});
	let box = $state({ width: 0, height: 0 });

	const single = $derived(
		!only && hidden.size === LAYERS.length - 1
			? LAYERS.find(({ id }) => !hidden.has(id))!.id
			: undefined
	);
	const partOf = $derived(new Map(parts.map((part) => [part.id, part])));
	const part = $derived(picked?.part === undefined ? undefined : partOf.get(picked.part));
	const nameOf = (one: Found | undefined) =>
		one?.thing?.name ?? (one?.part === undefined ? '' : (partOf.get(one.part)?.name ?? ''));
	/** Things first, since that's what people look for. Only a part that's called just that goes before a thing with another name. */
	const found = $derived.by(() => {
		if (!things) return [];
		const { named, other } = things.search(query);
		const rows = (all: Thing[]) =>
			all.map(({ id, name, pieces }) => ({ ref: id, name, note: t.pieces(pieces.length) }));
		const start = query.trim().toLowerCase();
		const some = search(parts, query)
			.filter(({ id }) => things.has(id))
			.slice(0, 40)
			.map(({ id, name, layer }) => ({
				ref: things.refOf(id),
				name,
				note: t.layers[layer],
				first: name.toLowerCase().startsWith(start)
			}));
		return [
			...rows(named),
			...some.filter(({ first }) => first),
			...rows(other),
			...some.filter(({ first }) => !first)
		];
	});
	const done = $derived(load.loaded >= load.all);
	const mb = (bytes: number) => num(bytes / 1e6, 1);
	const DRIVES = [
		{ name: t.runs[0], kmh: 50, rpm: 0 },
		{ name: t.runs[1], kmh: 50, rpm: 1300 },
		{ name: t.runs[2], kmh: 0, rpm: 1000 },
		{ name: t.runs[3], kmh: 110, rpm: 2200 }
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
					onparts: (all, data) => {
						parts = all;
						look.things = new Things(data);
						// `scene` is set a moment after this, or long before.
						void tick().then(() => apply());
					},
					onpick: (node) => look.tap(node),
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
	const which = ({ pieces }: Found): Which => ({
		nodes: things!.nodesOf(pieces),
		files: things!.filesOf(pieces)
	});
	$effect(() => scene?.setOnly(only && which(only), only?.thing));
	$effect(() => scene?.setGone(look.goneNodes));
	$effect(() => scene?.mark(picked && picked.ref !== only?.ref ? which(picked) : undefined));

	// ---------------------------------------------------------------- The address

	/** Off until what the address asks for is on. */
	let live = $state(false);
	/** What shows alone, as the address has it. */
	let shown: Ref | undefined;
	let timer = 0;
	const address = $derived(
		write({
			show: only?.ref,
			pick: picked?.ref,
			hide: [...look.gone],
			off: [...hidden],
			apart,
			through
		})
	);
	/** Going to a thing and back is a step in the browser's history. All else only changes the address, a moment later. */
	function save(search = address) {
		clearTimeout(timer);
		if (!live || !visible || !here() || location.search === search) return;
		const step = only?.ref !== shown;
		shown = only?.ref;
		history[step ? 'pushState' : 'replaceState'](null, '', HERE + search);
	}
	$effect(() => {
		const search = address;
		if (!live || !visible) return;
		if (untrack(() => only?.ref !== shown)) return save(search);
		// Browsers refuse too many changes in a row, as a slider would make.
		timer = window.setTimeout(() => save(search), 300);
		return () => clearTimeout(timer);
	});
	$effect(() => {
		route.about = nameOf(only) || nameOf(picked);
	});
	/** Shows what the address says: at the start, and after going back. */
	function apply() {
		if (!things || !here()) return;
		clearTimeout(timer);
		const asked = read(location.search);
		const know = (ref?: Ref) => {
			const one = ref ? things.find(ref) : undefined;
			if (ref && !one) unknown = ref;
			return one;
		};
		unknown = '';
		hidden = new Set(asked.off);
		[through, apart] = [asked.through, asked.apart];
		look.gone = asked.hide.flatMap((ref) => things.find(ref)?.ref ?? []);
		look.only = know(asked.show);
		look.picked = know(asked.pick) ?? (box.width > 760 ? look.only : undefined);
		if (unknown) [look.only, look.picked] = [undefined, undefined];
		shown = look.only?.ref;
		const goal = look.only ?? look.picked;
		if (goal) {
			turning = false;
			wear(goal);
			void go(goal, !!look.only);
		} else if (live) scene?.goHome();
		live = true;
	}
	async function copy() {
		save();
		await navigator.clipboard.writeText(location.origin + HERE + address);
	}

	// ---------------------------------------------------------------- Picking, showing alone, hiding

	/** Puts the wheels on that a part belongs to. */
	function wear({ pieces }: Found) {
		const season = things?.seasonOf(pieces);
		if (season) winter = season === 'winter';
	}
	/** Goes there once the card is in its place, since that decides what's free of the picture. */
	async function go(one: Found, alone = false) {
		await tick();
		scene?.goTo(which(one), alone);
	}
	/** Shows only this. On a phone the card goes, since it would cover half of it. */
	function isolate(one: Found) {
		look.unhide(one);
		look.only = one;
		look.picked = box.width > 760 ? one : undefined;
		[query, open, listed, turning, apart, through] = ['', false, false, false, 0, false];
		wear(one);
		void go(one, true);
	}
	function together() {
		look.only = undefined;
		apart = 0;
		if (picked) reveal(picked);
		else scene?.goHome();
	}
	const turnOnly = () =>
		only && only.ref === picked?.ref ? together() : picked && isolate(picked);
	/** It may be hidden, or behind the body. */
	function reveal(one: Found) {
		turning = false;
		look.unhide(one);
		const layers = new Set(
			things!.partsOf(one.pieces).flatMap((id) => partOf.get(id)?.layer ?? [])
		);
		if ([...layers].some((id) => hidden.has(id)))
			hidden = new Set([...hidden].filter((id) => !layers.has(id)));
		if (![...layers].some((id) => SKIN.has(id))) through = true;
		wear(one);
		void go(one);
	}
	/** From the search, a list, or a path. */
	function find(ref: Ref) {
		const one = things?.find(ref);
		if (!one) return;
		look.picked = one;
		[query, open, listed] = ['', false, false];
		document.querySelector<HTMLInputElement>('#find')?.blur();
		if (only && [...one.pieces].every((k) => only.pieces.has(k))) {
			look.unhide(one);
			wear(one);
			return void go(one);
		}
		look.only = undefined;
		reveal(one);
	}
	/** A step of the path: picks it, and stays where one is. */
	function up(thing: Thing | undefined) {
		if (!thing) return everything();
		look.picked = things!.find(thing.id);
		if (only && ![...look.picked!.pieces].every((k) => only.pieces.has(k))) together();
		else void go(look.picked!, only?.ref === thing.id);
	}
	/** Shows only this, or the car again. */
	function chip(ref: Ref) {
		if (only?.ref === ref) return together();
		const one = things?.find(ref);
		if (one) isolate(one);
	}
	function layers() {
		look.only = undefined;
		hidden = new Set(hidden.size ? [] : LAYERS.map(({ id }) => id));
	}

	function toggle(id: LayerId) {
		look.only = undefined;
		const next = new Set(hidden);
		if (!next.delete(id)) next.add(id);
		hidden = next;
	}
	function show(id: LayerId) {
		if (single === id) return reset();
		look.only = undefined;
		hidden = new Set(LAYERS.map((one) => one.id).filter((one) => one !== id));
		turning = false;
		scene?.goToLayer(id);
	}
	function reset() {
		hidden = new Set();
		scene?.goHome();
	}
	function everything() {
		look.reset();
		unknown = '';
		[through, apart, winter, moves] = [false, 0, now, structuredClone(RESTING)];
		reset();
	}
	function key(event: KeyboardEvent) {
		if (!visible || help || event.altKey) return;
		const target = event.target as HTMLInputElement;
		const typing = target.closest('input:not([type=range]), select, textarea');
		if (event.metaKey || event.ctrlKey) {
			if (event.key === 'z' && !event.shiftKey && !typing) {
				event.preventDefault();
				look.undo();
			}
			return;
		}
		if (event.key === 'Escape') {
			if (query) query = '';
			else if (picked) look.picked = undefined;
			else if (only) together();
			return;
		}
		if (typing) return;
		if (event.key === '/') {
			event.preventDefault();
			open = true;
			document.querySelector<HTMLInputElement>('#find')?.focus();
			return;
		}
		const act: Record<string, () => unknown> = {
			Backspace: () => picked && look.hide(picked),
			Delete: () => picked && look.hide(picked),
			o: () => (picked ? turnOnly() : only && together()),
			z: () => look.undo(),
			a: () => look.showAll(),
			l: layers,
			b: () => look.bigger(),
			g: () => picked && go(picked, picked.ref === only?.ref),
			c: () => copy().catch(() => {}),
			x: () => (through = !through),
			h: () => (only ? go(only, true) : scene?.goHome()),
			'?': () => (help = true)
		};
		const name = event.key.length === 1 ? event.key.toLowerCase() : event.key;
		if (act[name] && !event.repeat) {
			event.preventDefault();
			act[name]();
			return;
		}
		if (target.closest('input')) return;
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
		}
	}
</script>

<svelte:window onkeydown={key} onpopstate={apply} />

<main class={{ open }}>
	<h1 class="unseen">{t.title}</h1>
	<div class="stage" bind:clientWidth={box.width} bind:clientHeight={box.height}>
		{#key attempt}
			<canvas {@attach stage} tabindex="0" aria-label={t.canvas}></canvas>
		{/key}
	</div>

	{#if failed}
		<div class="failed" role="alert">
			<p><b>{t.failed}</b> {t.failedWhy}</p>
			<button class="pill main" onclick={() => ((failed = ''), attempt++)}>{t.again}</button>
			<button class="pill" onclick={() => location.reload()}>{t.reload}</button>
		</div>
	{:else if !done}
		<div
			class="load"
			role="progressbar"
			aria-label={t.loading}
			aria-valuemin="0"
			aria-valuemax="100"
			aria-valuenow={Math.round((100 * load.loaded) / load.all)}
		>
			<i style:width={`${(100 * load.loaded) / load.all}%`}></i>
			<span>{t.loaded(mb(load.loaded), mb(load.all))}</span>
		</div>
	{/if}

	{#if picked}
		{#key picked.ref}
			<Card
				name={nameOf(picked)}
				quantity={picked.ref.includes('@') ? picked.pieces.size : part?.quantity}
				path={look.path}
				layer={part && {
					name: t.layers[part.layer],
					go: () => show(part.layer)
				}}
				alone={only?.ref === picked.ref}
				here={load.loaded > 0 && (scene?.has(which(picked)) ?? false)}
				{apart}
				onapart={(by) => (apart = by)}
				onpath={up}
				onalone={turnOnly}
				onhide={() => look.hide(picked)}
				ongo={() => go(picked, only?.ref === picked.ref)}
				oncopy={copy}
				onclose={() => (look.picked = undefined)}
			>
				{#if part}
					<PartDetails {part} />
				{:else if things}
					<ThingDetails found={picked} {things} {partOf} onpick={find} />
				{/if}
			</Card>
		{/key}
	{/if}

	<div class={{ now: true, up: !done }} role="status">
		{#if unknown}
			<p>
				<span>{t.unknown(unknown.slice(0, 40))}</span>
				<button aria-label={t.close} onclick={() => (unknown = '')}>
					<Icon name="x" size={18} />
				</button>
			</p>
		{/if}
		{#if only}
			<p>
				<span>{t.only} <b>{nameOf(only)}</b></span>
				<button onclick={together}>{t.whole}</button>
			</p>
		{/if}
		{#if look.count}
			<p>
				<span>{t.hidden(look.count)}</span>
				<button title={t.undoTitle} onclick={() => look.undo()}>{t.undo}</button>
				<button title={t.showAllTitle} onclick={() => look.showAll()}>{t.showAll}</button>
			</p>
		{/if}
	</div>

	<div class="view" role="group" aria-label={t.view}>
		<button
			aria-pressed={turning}
			title={turning ? t.turnStop : t.turn}
			aria-label={turning ? t.turnStop : t.turn}
			onclick={() => (turning = !turning)}
		>
			<Icon name="rotate-360" />
		</button>
		<button
			aria-pressed={through}
			title={`${t.through} (X)`}
			aria-label={t.through}
			onclick={() => (through = !through)}
		>
			<Icon name="ghost-2" />
		</button>
		<button title={t.reset} aria-label={t.reset} onclick={everything}>
			<Icon name="home" />
		</button>
		<button
			title={`${t.keysTitle} (?)`}
			aria-label={t.keysTitle}
			aria-haspopup="dialog"
			onclick={() => (help = true)}
		>
			<Icon name="help-circle" />
		</button>
	</div>
	{#if help}<Keys onclose={() => (help = false)} />{/if}

	<aside
		aria-label={t.panel}
		bind:this={panel}
		class={{ pulled: pulled !== undefined }}
		style:--tall={tall && `${tall}px`}
		style:height={pulled && `${pulled}px`}
	>
		<button
			class="handle"
			aria-expanded={open}
			aria-label={open ? t.panelClose : t.panelOpen}
			onpointerdown={pull}
			onclick={() => {
				if (!pulls) open = !open;
				pulls = false;
			}}
		>
			<i></i>
		</button>
		<div class="apart">
			<label for="apart">{t.apart}</label>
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
				placeholder={t.search}
				autocomplete="off"
				aria-label={t.searchLabel}
				bind:value={query}
				onfocus={() => (open = true)}
				onkeydown={(event) => event.key === 'Enter' && found[0] && find(found[0].ref)}
			/>
		</div>
		{#if query.trim()}
			{@render list(t.found, found)}
		{:else}
			<div class="chips" role="group" aria-label={t.chips}>
				{#each things?.known ?? [] as { id, name } (id)}
					<button aria-pressed={only?.ref === id} onclick={() => chip(id)}>{name}</button>
				{/each}
				{#if things}
					<button aria-expanded={listed} onclick={() => ((listed = !listed), (open = true))}>
						{t.all(things.all.length)}
					</button>
				{/if}
			</div>
			{#if listed && things}
				{@render list(
					t.allThings,
					things.all.map(({ id, name, pieces }) => ({
						ref: id,
						name,
						note: t.pieces(pieces.length)
					}))
				)}
			{/if}
			<div class="tabs" role="tablist">
				<button
					role="tab"
					aria-selected={tab === 'layers'}
					onclick={() => ((tab = 'layers'), (open = true))}
				>
					{t.tabLayers}
				</button>
				<button
					role="tab"
					aria-selected={tab === 'move'}
					onclick={() => ((tab = 'move'), (open = true))}
				>
					{t.tabMove}
				</button>
			</div>
			{#if tab === 'layers'}
				<div class="all">
					<button title={t.layersTitle} onclick={layers}>
						<Icon name={hidden.size ? 'eye' : 'eye-off'} size={18} />
						{hidden.size ? t.layersShow : t.layersHide}
					</button>
				</div>
				<ul class="layers">
					{#each LAYERS.map( (one) => ({ ...one, name: t.layers[one.id] }) ) as { id, name, icon } (id)}
						<li class={{ off: hidden.has(id) }}>
							<button
								class="toggle"
								role="switch"
								aria-checked={!hidden.has(id)}
								onclick={() => toggle(id)}
							>
								<Icon name={icon} size={20} /><span>{name}</span>
								{#if !load.ready.has(id)}<i class="wait" title={t.stillLoading}></i>{/if}
								<Icon name={hidden.has(id) ? 'eye-off' : 'eye'} size={19} />
							</button>
							<button
								class="only"
								aria-pressed={single === id}
								aria-label={single === id ? t.everything : t.onlyThis(name)}
								onclick={() => show(id)}
							>
								{single === id ? t.allShort : t.onlyShort}
							</button>
						</li>
					{/each}
				</ul>
			{:else}
				<div class="move">
					<Switch on={moves.doors.fl} onchange={(on) => (moves.doors.fl = on)}>
						{t.doors.fl}
					</Switch>
					<Switch on={moves.doors.fr} onchange={(on) => (moves.doors.fr = on)}>
						{t.doors.fr}
					</Switch>
					<Switch on={moves.doors.rl} onchange={(on) => (moves.doors.rl = on)}>
						{t.doors.rl}
					</Switch>
					<Switch on={moves.doors.rr} onchange={(on) => (moves.doors.rr = on)}>
						{t.doors.rr}
					</Switch>
					<Switch on={moves.hood} onchange={(on) => (moves.hood = on)}>{t.hood}</Switch>
					<Switch on={moves.tailgate} onchange={(on) => (moves.tailgate = on)}>{t.tailgate}</Switch>
					<Switch on={moves.wipers} onchange={(on) => (moves.wipers = on)}>{t.wipers}</Switch>
					<Switch on={winter} onchange={(on) => (winter = on)}>{t.winter}</Switch>
					<label class="steer" for="steer">
						{t.steer}
						<output>
							{moves.steering
								? t.steered(Math.abs(moves.steering), moves.steering > 0)
								: t.straight}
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
					<h2>{t.run}</h2>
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
					<p>{t.runNote}</p>
				</div>
			{/if}
		{/if}
		<p class="foot">
			{t.rights} <a href={to('/credits')}>{t.credits}</a>
		</p>
	</aside>
</main>

{#snippet list(label: string, all: { ref: Ref; name: string; note: string }[])}
	<ul class="found" aria-label={label}>
		{#each all as { ref, name, note } (ref)}
			<li>
				<button class="one" onclick={() => find(ref)}><b>{name}</b><small>{note}</small></button>
				<button class="only" aria-label={t.onlyThis(name)} onclick={() => chip(ref)}>
					{t.onlyShort}
				</button>
			</li>
		{:else}
			<li class="none">
				{things ? t.nothing : t.waiting}
			</li>
		{/each}
	</ul>
{/snippet}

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
	/* One line that slides, so that the layers stay in sight. */
	.chips {
		display: flex;
		flex: none;
		gap: 6px;
		margin: 0 -20px;
		padding: 0 20px;
		overflow-x: auto;
		scrollbar-width: none;
	}
	.chips button {
		flex: none;
		min-height: 36px;
		padding: 0 14px;
		border-radius: 999px;
		background: var(--lifted);
		font-size: 14.5px;
		font-weight: 550;
		white-space: nowrap;
	}
	.chips button:hover:not([aria-pressed='true'], [aria-expanded='true']) {
		background: #2a323a;
	}
	.chips [aria-pressed='true'],
	.chips [aria-expanded='true'] {
		background: var(--ink);
		color: var(--page);
	}
	.all {
		display: flex;
		justify-content: flex-end;
		margin: -8px 0 -14px;
	}
	.all button {
		display: flex;
		align-items: center;
		gap: 8px;
		min-height: 40px;
		padding: 0 0 0 12px;
		color: var(--quiet);
		font-size: 14px;
		font-weight: 550;
	}
	.all button:hover {
		color: var(--ink);
	}
	.now {
		position: absolute;
		z-index: 1;
		bottom: 24px;
		left: 24px;
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		gap: 6px;
		max-width: calc(100% - 580px);
	}
	.now.up {
		bottom: 84px;
	}
	.now p {
		display: flex;
		align-items: center;
		min-height: 40px;
		padding: 0 6px 0 16px;
		border-radius: 14px;
		background: var(--glass);
		color: var(--quiet);
		font-size: 15px;
		line-height: 1.25;
	}
	.now b {
		color: var(--ink);
		font-weight: 550;
	}
	.now button {
		min-height: 40px;
		padding: 0 10px;
		font-weight: 600;
		white-space: nowrap;
	}
	.now button:hover {
		text-decoration: underline;
		text-underline-offset: 0.2em;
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
		flex: none;
		min-width: 52px;
		min-height: 40px;
		padding: 0;
		border-radius: 8px;
		color: var(--quiet);
		font-size: 14px;
		text-align: right;
		white-space: nowrap;
	}
	.only:hover,
	.only[aria-pressed='true'] {
		color: var(--ink);
	}
	.found li {
		display: flex;
		align-items: center;
	}
	.one {
		flex: 1;
		min-width: 0;
		padding: 9px 4px;
		text-align: left;
	}
	.one:hover b {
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
			inset: 0 0 170px;
		}
		aside {
			inset: auto 0 0;
			width: auto;
			height: 170px;
			gap: 10px;
			padding: 0 20px calc(12px + env(safe-area-inset-bottom));
			overflow: hidden;
			border-radius: 18px 18px 0 0;
			transition: height 0.25s cubic-bezier(0.2, 0.8, 0.2, 1);
		}
		.open aside {
			height: min(var(--tall, min(62dvh, 560px)), 88dvh);
			overflow-y: auto;
		}
		aside.pulled {
			overflow: hidden;
			transition: none;
		}
		.handle {
			position: sticky;
			z-index: 1;
			top: 0;
			display: grid;
			flex: none;
			place-items: center;
			height: 32px;
			margin: 0 -20px;
			background: var(--raised);
			cursor: ns-resize;
			touch-action: none;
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
		.chips button {
			min-height: 44px;
		}
		.all button {
			min-height: 46px;
		}
		.now,
		.now.up {
			right: 74px;
			bottom: 184px;
			left: 14px;
			max-width: none;
		}
		.now.up {
			bottom: 234px;
		}
		.now button {
			min-height: 44px;
		}
		.open .now {
			display: none;
		}
		.view {
			right: 14px;
			bottom: 184px;
			flex-direction: column;
		}
		.open .view {
			display: none;
		}
		.load {
			left: 20px;
			bottom: 190px;
		}
		.failed {
			right: 0;
		}
	}
</style>
