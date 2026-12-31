<script lang="ts">
	/** The trip's end: what it took, where that went, what would have saved something, and the points. */
	import { num, T } from '../texts';
	import type { Share } from './ledger';
	import { REALLY, WAY } from './outing';
	import type { TripState } from './view/scene';

	interface Props {
		trip: TripState;
		/** The least so far, in l/100 km, before this one. */
		least: number;
		/** What one of the kids said on arriving. */
		said: string;
		again: () => void;
		free: () => void;
	}
	let { trip, least, said, again, free }: Props = $props();
	const t = T.drive.home;
	const all = $derived(trip.all!);
	const liters = (one: number) => `${num(one, 2)} l`;
	const minutes = (seconds: number) => t.minutes(Math.round(seconds / 60));
	const shares = $derived(
		(Object.entries(all.shares) as [Share, number][])
			.filter(([name, one]) => one > 0.004 || name === 'heat')
			.map(([name, one]) => [name, Math.max(one, 0)] as const)
			.toSorted((a, b) => b[1] - a[1])
	);
	const most = $derived(shares[0]?.[1] || 1);
	const ways = $derived([
		{ name: t.there, one: trip.there },
		{ name: t.back, one: trip.back }
	]);
	const focus = (button: HTMLButtonElement) => button.focus({ preventScroll: true });
</script>

<div class="home" role="status">
	<h2>{t.title}</h2>
	{#if said}<p>{T.drive.quote(said)}</p>{/if}
	{#if trip.late}<p class="quiet">{t.late}</p>{/if}
	<div class="main">
		<p><b>{num(all.per100, 1)}</b> l/100 km</p>
		<p><b>{num(all.liters, 2)}</b> {t.liters}</p>
		<p class="points"><b>{trip.score}</b> {t.points}</p>
	</div>
	<ul class="beside">
		<li>{t.usual} <span>{t.usualValue(num(REALLY.usual, 1))}</span></li>
		<li>
			{least && all.per100 < least ? t.bestBefore : t.best}
			<span>{least ? num(least, 1) : t.thisOne}</span>
		</li>
	</ul>
	<table>
		<tbody>
			{#each ways as { name, one } (name)}
				{#if one}
					<tr>
						<th>{name}</th>
						<td>{minutes(one.seconds)}</td>
						<td>{liters(one.liters)}</td>
						<td>{num(one.per100, 1)}</td>
					</tr>
				{/if}
			{/each}
		</tbody>
	</table>
	<h3>{t.where}</h3>
	<dl>
		{#each shares as [name, one] (name)}
			<dt>{t.shares[name]}</dt>
			<dd><i style:width="{(one / most) * 100}%"></i></dd>
			<dd>{liters(one)}</dd>
		{/each}
	</dl>
	{#if trip.tips.length}
		<h3>{t.next}</h3>
		<ul class="tips">
			{#each trip.tips as { text } (text)}<li>{text}</li>{/each}
		</ul>
	{/if}
	<div class="ends">
		<button class="pill go" onclick={again} {@attach focus}>{t.again}</button>
		<button class="pill" onclick={free}>{t.free}</button>
	</div>
	<p class="quiet small">
		{t.how(WAY, trip.points, 100 - WAY, num(REALLY.all, 1), num(REALLY.usual, 1))}
		{trip.points < 1 || !trip.held ? '' : t.held}
		{t.estimates}
	</p>
</div>

<style>
	.home {
		position: absolute;
		top: calc(var(--head) + 14px);
		right: 50%;
		z-index: 2;
		width: min(470px, calc(100% - 24px));
		max-height: calc(100% - var(--head) - 28px);
		padding: 20px 26px;
		overflow-y: auto;
		transform: translateX(50%);
		border-radius: 20px;
		background: rgb(16 19 23 / 0.94);
	}
	h2 {
		font-size: 24px;
	}
	h3 {
		margin: 16px 0 6px;
		font-size: 16px;
	}
	.quiet {
		color: var(--quiet);
	}
	.main {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 22px;
		margin: 8px 0 10px;
	}
	.main p {
		color: var(--quiet);
		white-space: nowrap;
	}
	.main b {
		color: var(--ink);
		font-size: 38px;
		font-weight: 600;
		letter-spacing: -0.02em;
		line-height: 1.15;
	}
	.main .points b {
		font-size: 24px;
	}
	.beside li {
		display: flex;
		justify-content: space-between;
		gap: 12px;
	}
	.beside span {
		white-space: nowrap;
	}
	table {
		width: 100%;
		margin-top: 8px;
		border-top: 1px solid var(--line);
		border-collapse: collapse;
	}
	th,
	td {
		padding: 5px 0 5px 10px;
		text-align: right;
		white-space: nowrap;
	}
	th {
		padding-left: 0;
		font-weight: 400;
		text-align: left;
	}
	dl {
		display: grid;
		grid-template-columns: auto 1fr auto;
		align-items: center;
		gap: 3px 12px;
	}
	i {
		display: block;
		height: 8px;
		min-width: 2px;
		border-radius: 2px;
		background: var(--fuel);
	}
	.tips li + li {
		margin-top: 8px;
	}
	.ends {
		display: flex;
		gap: 10px;
		margin: 16px 0 12px;
	}
	.go {
		background: var(--ink);
		color: var(--page);
	}
	.small {
		font-size: 14px;
	}
	@media (max-width: 480px) {
		.home {
			padding: 14px 18px;
		}
	}
	@media (max-height: 520px) and (min-width: 600px) {
		.home {
			width: min(620px, calc(100% - 24px));
		}
	}
</style>
