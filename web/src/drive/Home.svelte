<script lang="ts">
	/** The trip's end: what it took, where that went, what would have saved something, and the points. */
	import type { Share } from './ledger';
	import { REALLY, WAY } from './outing';
	import type { TripState } from './view/scene';

	interface Props {
		trip: TripState;
		/** The least so far, in l/100 km, before this one. */
		least: number;
		again: () => void;
		free: () => void;
	}
	let { trip, least, again, free }: Props = $props();
	const all = $derived(trip.all!);
	const liters = (one: number) => `${one.toFixed(2)} l`;
	const minutes = (seconds: number) => `${Math.round(seconds / 60)} min`;
	const NAMES: Record<Share, string> = {
		air: 'Pushing air aside',
		rolling: 'Rolling on cold tires',
		brakes: 'Braking',
		cold: 'The cold engine',
		heat: 'Heating',
		aside: 'Lights and fans',
		climbs: 'Climbing'
	};
	const shares = $derived(
		(Object.entries(all.shares) as [Share, number][])
			.filter(([name, one]) => one > 0.004 || name === 'heat')
			.map(([name, one]) => [name, Math.max(one, 0)] as const)
			.toSorted((a, b) => b[1] - a[1])
	);
	const most = $derived(shares[0]?.[1] || 1);
	const ways = $derived([
		{ name: 'There', one: trip.there },
		{ name: 'Home, with the kids', one: trip.back }
	]);
	const focus = (button: HTMLButtonElement) => button.focus({ preventScroll: true });
</script>

<div class="home" role="status">
	<h2>Everyone’s home</h2>
	{#if trip.late}<p class="quiet">A bit late, and the preschool forgives you.</p>{/if}
	<div class="main">
		<p><b>{all.per100.toFixed(1)}</b> l/100 km</p>
		<p><b>{all.liters.toFixed(2)}</b> liters</p>
		<p class="points"><b>{trip.score}</b> of 100 points</p>
	</div>
	<ul class="beside">
		<li>A usual Prius Plus on such a winter trip <span>about {REALLY.usual}, estimated</span></li>
		<li>
			{least && all.per100 < least ? 'Your best before this one' : 'Your best'}
			<span>{least ? least.toFixed(1) : 'this one'}</span>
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
						<td>{one.per100.toFixed(1)}</td>
					</tr>
				{/if}
			{/each}
		</tbody>
	</table>
	<h3>Where it went</h3>
	<dl>
		{#each shares as [name, one] (name)}
			<dt>{NAMES[name]}</dt>
			<dd><i style:width="{(one / most) * 100}%"></i></dd>
			<dd>{liters(one)}</dd>
		{/each}
	</dl>
	{#if trip.tips.length}
		<h3>For next time</h3>
		<ul class="tips">
			{#each trip.tips as { text } (text)}<li>{text}</li>{/each}
		</ul>
	{/if}
	<div class="ends">
		<button class="pill go" onclick={again} {@attach focus}>Drive again</button>
		<button class="pill" onclick={free}>Free drive</button>
	</div>
	<p class="quiet small">
		{WAY} points are for getting there and back, and {trip.points} of {100 - WAY} for fuel: {REALLY.all}
		l/100 km gives all, {REALLY.usual} half{trip.points < 1 || !trip.held
			? ''
			: ', and less for holding others up'}. All liters are estimates, and a battery that’s emptier
		than at the start counts as petrol.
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
