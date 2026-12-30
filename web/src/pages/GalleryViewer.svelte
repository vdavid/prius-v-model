<script lang="ts">
	import { clockOf, FILES, keyOf, mine, note, see, stampOf, type Shot } from '../gallery.svelte';
	import Icon from '../ui/Icon.svelte';

	interface Props {
		shots: Shot[];
		at: number;
		areas: Record<string, string>;
		onclose: () => void;
	}
	let { shots, at, areas, onclose }: Props = $props();

	// svelte-ignore state_referenced_locally: it only says where to begin.
	let now = $state(at);
	/** Another version of this picture than the one that was opened. */
	let other = $state<number>();
	/** “Before and now”: where the line between both is, in percent. */
	let split = $state<number>();
	let big = $state(false);
	let stage = $state<HTMLElement>();
	let words = $state<HTMLTextAreaElement>();

	const opened = $derived(shots[now]);
	const { item } = $derived(opened);
	const nth = $derived(other ?? opened.nth);
	const version = $derived(item.versions[nth]);
	const shot = $derived<Shot>({ item, version, nth });
	const newest = $derived(item.versions.at(-1)!);
	/** What the newest one is held against. */
	const before = $derived(nth === item.versions.length - 1 ? item.versions[0] : version);
	const seen = $derived(mine.seen[keyOf(shot)] ?? false);
	const film = $derived(item.kind === 'video');

	function go(by: number) {
		const next = now + by;
		if (next < 0 || next >= shots.length) return;
		now = next;
		[other, split, big] = [undefined, undefined, false];
	}
	function mark() {
		see(shot, !seen);
		// It was just marked, so on to the next one.
		if (seen) go(1);
	}
	/** Its own pixels, around the point that was clicked. */
	function zoom(event?: MouseEvent) {
		if (film || split !== undefined) return;
		const box = event && (event.currentTarget as Element).getBoundingClientRect();
		const [x, y] = box
			? [(event.clientX - box.left) / box.width, (event.clientY - box.top) / box.height]
			: [0.5, 0.5];
		big = !big;
		if (big)
			requestAnimationFrame(() =>
				stage?.scrollTo(
					x * stage.scrollWidth - stage.clientWidth / 2,
					y * stage.scrollHeight - stage.clientHeight / 2
				)
			);
	}
	let grab: { x: number; y: number; left: number; top: number; far: boolean } | undefined;
	function down(event: PointerEvent) {
		if (!big || event.pointerType !== 'mouse' || !stage) return;
		event.preventDefault();
		grab = {
			x: event.clientX,
			y: event.clientY,
			left: stage.scrollLeft,
			top: stage.scrollTop,
			far: false
		};
	}
	function move(event: PointerEvent) {
		if (!grab || !stage) return;
		const [x, y] = [event.clientX - grab.x, event.clientY - grab.y];
		if (Math.hypot(x, y) > 5) grab.far = true;
		stage.scrollTo(grab.left - x, grab.top - y);
	}
	function click(event: MouseEvent) {
		const dragged = grab?.far;
		grab = undefined;
		if (!dragged) zoom(event);
	}
	function key(event: KeyboardEvent) {
		if (event.metaKey || event.ctrlKey || event.altKey) return;
		const target = event.target as HTMLElement;
		if (target.closest('textarea')) {
			if (event.key !== 'Escape') return;
			event.preventDefault();
			target.blur();
			return;
		}
		if (target.closest('input, video') && event.key.startsWith('Arrow')) return;
		const does: Record<string, () => void> = {
			ArrowRight: () => go(1),
			ArrowLeft: () => go(-1),
			s: mark,
			z: () => zoom(),
			n: () => words?.focus(),
			b: () => compare()
		};
		if (!does[event.key]) return;
		event.preventDefault();
		does[event.key]();
	}
	function compare() {
		if (item.versions.length < 2 || film) return;
		big = false;
		split = split === undefined ? 50 : undefined;
	}
	/** Opens it over the page, and gives the page back as it was. */
	function modal(dialog: HTMLDialogElement) {
		dialog.showModal();
		document.documentElement.style.overflow = 'hidden';
		return () => (document.documentElement.style.overflow = '');
	}
	// The next one is there before one asks for it.
	$effect(() => {
		const next = shots[now + 1];
		if (next) new Image().src = FILES + next.version.large;
	});
</script>

<svelte:window onpointermove={move} onkeydown={key} />

<dialog {@attach modal} {onclose} aria-label={item.title}>
	<div class={{ stage: true, big }} bind:this={stage}>
		{#key version.v}
			{#if film}
				<!-- svelte-ignore a11y_media_has_caption: they have no sound, and the words are in the picture. -->
				<video
					src={FILES + version.full}
					poster={FILES + version.large}
					controls
					autoplay
					loop
					muted
					playsinline
				></video>
			{:else if split !== undefined}
				<div class="both" style:--at={`${split}%`}>
					<img src={FILES + newest.large} alt={`${item.title}, now`} />
					<img class="before" src={FILES + before.large} alt={`${item.title}, before`} />
					<i></i>
					<span>{clockOf(before.time)}</span><span class="right">{clockOf(newest.time)}</span>
					<input
						type="range"
						min="0"
						max="100"
						step="0.1"
						aria-label="Before and now"
						bind:value={split}
					/>
				</div>
			{:else}
				<button
					class="picture"
					aria-label={big ? 'Fit it in' : 'See its own pixels'}
					onpointerdown={down}
					onclick={click}
				>
					<img
						src={FILES + (big ? version.full : version.large)}
						alt={item.title}
						draggable="false"
						width={version.w}
						height={version.h}
					/>
				</button>
			{/if}
		{/key}
	</div>

	<aside>
		<div class="top">
			<span>{now + 1} of {shots.length}</span>
			<button
				aria-label="Before this"
				title="Before this (←)"
				disabled={!now}
				onclick={() => go(-1)}
			>
				<Icon name="chevron-left" />
			</button>
			<button
				aria-label="Next"
				title="Next (→)"
				disabled={now === shots.length - 1}
				onclick={() => go(1)}
			>
				<Icon name="chevron-right" />
			</button>
			<!-- svelte-ignore a11y_autofocus: the arrow keys work from here, and Enter closes it again. -->
			<button aria-label="Close" title="Close (Esc)" autofocus onclick={onclose}>
				<Icon name="x" />
			</button>
		</div>
		<h2>{item.title}</h2>
		{#if version.text}<p>{version.text}</p>{/if}
		<p class="quiet">
			{version.first ? 'About ' : ''}{stampOf(version.time)}. {areas[item.area]}.
			{#if version.first}
				First written at {clockOf(version.first)}, and again since, so the time is a guess.
			{/if}
		</p>
		<div class="does">
			<button class="pill main" onclick={mark} title="S">
				<Icon name="check" size={18} />{seen ? 'Seen, take it back' : 'Seen, next'}
			</button>
			{#if !film}
				<button class="pill" onclick={() => zoom()} disabled={split !== undefined} title="Z">
					<Icon name={big ? 'zoom-out' : 'zoom-in'} size={18} />{big ? 'Fit' : 'Zoom'}
				</button>
			{/if}
		</div>
		<label for="note">Note</label>
		<textarea
			id="note"
			rows="3"
			placeholder="What’s wrong, or good"
			bind:this={words}
			value={mine.notes[keyOf(shot)]?.text ?? ''}
			oninput={(event) => note(shot, event.currentTarget.value)}></textarea>
		{#if item.versions.length > 1}
			<div class="versions">
				<h3>Before and now</h3>
				{#if !film}
					<button class="pill" aria-pressed={split !== undefined} onclick={compare} title="B">
						{split === undefined ? 'Lay them over each other' : 'One at a time'}
					</button>
				{/if}
				<ol>
					{#each item.versions as one, k (one.v)}
						<li>
							<button aria-pressed={k === nth} onclick={() => ((other = k), (big = false))}>
								<img src={FILES + one.small} alt="" loading="lazy" />
								<span><b>{clockOf(one.time)}</b>{one.text}</span>
							</button>
						</li>
					{/each}
				</ol>
			</div>
		{/if}
		<p class="quiet path">{version.path ?? item.id}</p>
		<p class="quiet keys">← → other pictures, S seen, N note, Z zoom, B before and now</p>
	</aside>
</dialog>

<style>
	dialog {
		width: 100vw;
		height: 100dvh;
		max-width: none;
		max-height: none;
		margin: 0;
		padding: 0;
		border: 0;
		background: var(--page);
		color: var(--ink);
	}
	dialog[open] {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 340px;
	}
	.stage {
		display: grid;
		place-items: center;
		min-height: 0;
		padding: 16px;
		overflow: hidden;
	}
	.stage.big {
		display: block;
		padding: 0;
		overflow: auto;
	}
	.picture {
		display: contents;
		cursor: zoom-in;
	}
	.stage img,
	video {
		display: block;
		width: auto;
		height: auto;
		max-width: 100%;
		max-height: calc(100dvh - 32px);
		border-radius: 4px;
	}
	.stage .picture img {
		cursor: zoom-in;
	}
	video {
		width: 100%;
	}
	.big .picture img {
		max-width: none;
		max-height: none;
		margin: 0 auto;
		border-radius: 0;
		cursor: grab;
	}
	.both {
		position: relative;
		display: grid;
	}
	.both img {
		grid-area: 1 / 1;
		width: 100%;
		height: 100%;
		object-fit: contain;
	}
	.both .before {
		clip-path: inset(0 calc(100% - var(--at)) 0 0);
		background: var(--page);
	}
	.both i {
		position: absolute;
		inset: 0 auto 0 var(--at);
		width: 2px;
		margin-left: -1px;
		background: var(--ink);
		pointer-events: none;
	}
	.both span {
		position: absolute;
		top: 10px;
		left: 10px;
		padding: 3px 9px;
		border-radius: 7px;
		background: var(--glass);
		pointer-events: none;
	}
	.both .right {
		right: 10px;
		left: auto;
	}
	.both input {
		position: absolute;
		inset: 0;
		height: 100%;
		opacity: 0;
		cursor: ew-resize;
	}
	.both:has(input:focus-visible) {
		outline: 2px solid var(--use);
	}

	aside {
		display: flex;
		flex-direction: column;
		gap: 12px;
		min-height: 0;
		padding: 12px 20px 16px;
		overflow-y: auto;
		background: var(--raised);
	}
	.top {
		display: flex;
		align-items: center;
		margin-right: -10px;
		color: var(--quiet);
	}
	.top span {
		flex: 1;
	}
	.top button {
		display: grid;
		place-items: center;
		width: 44px;
		height: 44px;
	}
	.top button:hover {
		color: var(--ink);
	}
	button:disabled {
		opacity: 0.35;
		cursor: default;
	}
	h2 {
		font-size: 22px;
	}
	h3 {
		font-weight: 600;
	}
	.quiet {
		color: var(--quiet);
		font-size: 14px;
	}
	.does {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
	}
	.pill {
		padding: 0 14px;
	}
	label {
		margin-bottom: -6px;
		font-weight: 600;
	}
	textarea {
		flex: none;
		width: 100%;
		padding: 10px 12px;
		border: 0;
		border-radius: 10px;
		background: var(--lifted);
		color: var(--ink);
		font: inherit;
		resize: vertical;
	}
	textarea::placeholder {
		color: var(--quiet);
		opacity: 1;
	}
	.versions {
		display: grid;
		justify-items: start;
		gap: 10px;
		margin-top: 8px;
	}
	ol {
		width: 100%;
	}
	ol button {
		display: grid;
		grid-template-columns: 92px 1fr;
		gap: 12px;
		width: 100%;
		padding: 8px;
		border-radius: 10px;
		text-align: left;
	}
	ol button:hover,
	ol [aria-pressed='true'] {
		background: var(--lifted);
	}
	ol img {
		width: 92px;
		height: 64px;
		border-radius: 5px;
		object-fit: cover;
	}
	ol span {
		display: -webkit-box;
		overflow: hidden;
		color: var(--quiet);
		font-size: 14px;
		line-height: 1.35;
		-webkit-box-orient: vertical;
		-webkit-line-clamp: 4;
		line-clamp: 4;
	}
	ol b {
		display: block;
		color: var(--ink);
	}
	.path {
		margin-top: auto;
		padding-top: 8px;
		overflow-wrap: anywhere;
	}
	@media (max-width: 860px) {
		dialog[open] {
			grid-template-rows: minmax(0, 1fr) min(46dvh, 380px);
			grid-template-columns: 100%;
		}
		.stage {
			padding: 8px;
		}
		.stage img,
		video {
			max-height: 100%;
		}
		.keys {
			display: none;
		}
	}
</style>
