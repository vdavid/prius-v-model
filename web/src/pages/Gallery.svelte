<script lang="ts">
	import {
		byHour,
		clockOf,
		FILES,
		keyOf,
		loadIndex,
		mine,
		notesAsText,
		remember,
		type Index,
		type Kind,
		type Shot
	} from '../gallery.svelte';
	import Icon from '../ui/Icon.svelte';
	import Viewer from './GalleryViewer.svelte';

	const KINDS: { id: Kind | 'all'; name: string }[] = [
		{ id: 'all', name: 'All' },
		{ id: 'video', name: 'Films' },
		{ id: 'photo', name: 'Beside photos' },
		{ id: 'render', name: 'Renders' }
	];
	let index = $state.raw<Index>();
	let failed = $state(false);
	let kind = $state<Kind | 'all'>('all');
	let area = $state('');
	let unseen = $state(false);
	let older = $state(false);
	/** What the full view goes through. It stays as it was when it was opened, while marks change the page behind it. */
	let open = $state.raw<{ shots: Shot[]; at: number }>();
	let copied = $state(false);

	loadIndex().then(
		(all) => ((index = all), remember()),
		() => (failed = true)
	);

	const all = $derived<Shot[]>(
		(index?.items ?? [])
			.flatMap((item) =>
				item.versions
					.map((version, nth) => ({ item, version, nth }))
					.filter(({ nth }) => older || nth === item.versions.length - 1)
			)
			.sort((a, b) => Date.parse(b.version.time) - Date.parse(a.version.time))
	);
	const inArea = $derived(
		all.filter((shot) => (!area || shot.item.area === area) && (!unseen || !mine.seen[keyOf(shot)]))
	);
	const shots = $derived(inArea.filter(({ item }) => kind === 'all' || item.kind === kind));
	const days = $derived(byHour(shots));
	const seen = $derived(all.filter((shot) => mine.seen[keyOf(shot)]).length);
	const notes = $derived(Object.keys(mine.notes).length);
	const count = (id: Kind | 'all') =>
		inArea.filter(({ item }) => id === 'all' || item.kind === id).length;
	/** Very long and very tall ones are cut in their tile, and whole in the full view. */
	const shape = ({ version: { w, h } }: Shot) => Math.min(Math.max(w / h, 0.62), 3);

	async function copy() {
		const text = notesAsText(mine.notes);
		try {
			await navigator.clipboard.writeText(text);
		} catch {
			prompt('Copy your notes from here:', text);
		}
		copied = true;
		setTimeout(() => (copied = false), 2500);
	}
</script>

<main class="page">
	<h1>Gallery</h1>
	{#if failed}
		<p class="lead">This page is private. If it’s yours, log in and it opens.</p>
		<p class="login"><a class="pill main" href="/gallery" target="_self">Log in</a></p>
	{:else if index}
		<p class="lead">
			All pictures and films made for this car, the newest first, at Stockholm’s time.
			{seen} of {all.length} seen.
		</p>

		<div class="bar">
			<div class="kinds" role="group" aria-label="Kind">
				{#each KINDS as { id, name } (id)}
					<button aria-pressed={kind === id} onclick={() => (kind = id)}>
						{name} <small>{count(id)}</small>
					</button>
				{/each}
			</div>
			<select aria-label="Part of the car" bind:value={area}>
				<option value="">The whole car</option>
				{#each Object.entries(index.areas) as [id, name] (id)}
					<option value={id}>{name}</option>
				{/each}
			</select>
			<label><input type="checkbox" bind:checked={unseen} /> Not seen yet</label>
			<label><input type="checkbox" bind:checked={older} /> Older versions too</label>
			<button class="pill copy" disabled={!notes} onclick={copy}>
				<Icon name={copied ? 'check' : 'copy'} size={18} />
				{copied
					? 'Copied'
					: notes
						? `Copy ${notes} ${notes === 1 ? 'note' : 'notes'}`
						: 'No notes yet'}
			</button>
		</div>

		{#each days as { day, count, hours } (day)}
			<h2>{day} <small>{count}</small></h2>
			{#each hours as { hour, shots: some } (hour)}
				<h3>{hour}</h3>
				<ul>
					{#each some as shot (keyOf(shot))}
						<li style:--shape={shape(shot)}>
							<button
								class={{ seen: mine.seen[keyOf(shot)] }}
								onclick={() => (open = { shots, at: shots.indexOf(shot) })}
							>
								<span class="frame">
									<img src={FILES + shot.version.small} alt="" loading="lazy" decoding="async" />
									{#if shot.item.kind === 'video'}
										<i class="play">
											<Icon name="player-play" size={18} />{Math.round(shot.version.seconds ?? 0)} s
										</i>
									{/if}
								</span>
								<b>{shot.item.title}</b>
								<small>
									{shot.version.first ? 'about ' : ''}{clockOf(shot.version.time)}
									{#if older && shot.item.versions.length > 1}
										· {shot.nth + 1} of {shot.item.versions.length}
									{:else if shot.item.versions.length > 1}
										· {shot.item.versions.length} versions
									{/if}
									{#if mine.notes[keyOf(shot)]}· note{/if}
									{#if mine.seen[keyOf(shot)]}· seen{/if}
								</small>
							</button>
						</li>
					{/each}
				</ul>
			{/each}
		{:else}
			<p class="none">Nothing left here. Change the filters to see the rest.</p>
		{/each}
		<p class="left">
			Left out: {index.left.map(({ why, count }) => `${count} ${why}`).join(', ')}. “About” means
			that the file was written more than once, and the last time counts.
		</p>
	{/if}
</main>

{#if open}
	<Viewer shots={open.shots} at={open.at} areas={index!.areas} onclose={() => (open = undefined)} />
{/if}

<style>
	main {
		max-width: 1720px;
	}
	.login {
		margin-top: 24px;
	}
	.bar {
		position: sticky;
		z-index: 2;
		top: var(--head);
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 8px 20px;
		margin: 28px -12px 0;
		padding: 10px 12px;
		background: var(--page);
	}
	.kinds {
		display: flex;
		gap: 2px;
		padding: 3px;
		border-radius: 12px;
		background: var(--raised);
	}
	.kinds button {
		min-height: 40px;
		padding: 0 12px;
		border-radius: 9px;
		color: var(--quiet);
		font-weight: 600;
		white-space: nowrap;
	}
	.kinds [aria-pressed='true'] {
		background: var(--lifted);
		color: var(--ink);
	}
	small {
		color: var(--quiet);
		font-weight: 400;
	}
	select {
		min-height: 44px;
		padding: 0 12px;
		border: 0;
		border-radius: 10px;
		background: var(--raised);
		color: var(--ink);
		font: inherit;
	}
	label {
		display: flex;
		align-items: center;
		gap: 8px;
		min-height: 44px;
		cursor: pointer;
	}
	input {
		width: 18px;
		height: 18px;
		margin: 0;
		accent-color: var(--ink);
	}
	.copy {
		margin-left: auto;
	}
	.copy:disabled {
		background: none;
		color: var(--quiet);
		cursor: default;
	}
	h2 {
		margin-top: 36px;
		font-size: 24px;
	}
	h2 small {
		margin-left: 6px;
		font-size: 16px;
	}
	h3 {
		margin: 28px 0 12px;
		color: var(--quiet);
		font-weight: 550;
	}
	ul {
		display: flex;
		flex-wrap: wrap;
		gap: 22px 14px;
	}
	/* Each row fills the width, and the last one stops at its natural size. */
	ul::after {
		content: '';
		flex: 1000 1 0;
	}
	li {
		flex: var(--shape) 1 calc(var(--shape) * 210px);
		min-width: 0;
		max-width: calc(var(--shape) * 330px);
	}
	li button {
		display: block;
		width: 100%;
		padding: 0;
		text-align: left;
	}
	.frame {
		position: relative;
		display: block;
		overflow: hidden;
		aspect-ratio: var(--shape);
		margin-bottom: 8px;
		border-radius: 8px;
		background: var(--raised);
	}
	img {
		display: block;
		width: 100%;
		height: 100%;
		object-fit: cover;
		transition: opacity 0.15s;
	}
	.seen img {
		opacity: 0.45;
	}
	li button:hover img {
		opacity: 0.82;
	}
	.play {
		position: absolute;
		left: 8px;
		bottom: 8px;
		display: flex;
		align-items: center;
		gap: 6px;
		padding: 4px 10px 4px 7px;
		border-radius: 8px;
		background: var(--glass);
		font-size: 14px;
		font-style: normal;
	}
	li b {
		display: block;
		font-weight: 550;
		line-height: 1.3;
	}
	li small {
		font-size: 14px;
	}
	.none,
	.left {
		margin-top: 48px;
		color: var(--quiet);
	}
	.left {
		max-width: 50em;
		font-size: 14px;
	}
	@media (max-width: 640px) {
		.bar {
			position: static;
		}
		.kinds {
			width: 100%;
			overflow-x: auto;
		}
		li {
			flex-basis: calc(var(--shape) * 120px);
		}
	}
</style>
