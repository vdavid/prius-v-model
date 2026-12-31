<script lang="ts">
	/** How far along the trip is, when one gets there by one's own clock, and what comes next. One line and a thin bar. */
	import { untrack } from 'svelte';
	import { lang, num, T } from '../texts';
	import Icon from '../ui/Icon.svelte';
	import type { TripState } from './view/scene';

	const t = T.drive.way;
	let { trip, still }: { trip: TripState; still: boolean } = $props();
	/** Seconds between two new times, so that they don't flicker. */
	const CALM = 5;
	/** At first it says when the preschool closes, and again once that gets close. In seconds. */
	const [FIRST, CLOSE] = [25, 150];
	const format = new Intl.DateTimeFormat(lang === 'hu' ? 'hu' : undefined, {
		hour: 'numeric',
		minute: '2-digit'
	});
	/** In as many seconds of driving, on the player's clock, in their format. */
	const clock = (seconds: number) => format.format(Date.now() + seconds * 1000);

	const read = () => ({
		at: clock(trip.left),
		closes: clock(trip.closes - trip.seconds),
		spare: trip.closes - trip.seconds - trip.left
	});
	let times = $state.raw(untrack(read));
	$effect(() => {
		if (still) return;
		// Another leg, or going on after a pause: at once. Then every few seconds.
		void trip.leg;
		untrack(() => (times = read()));
		const timer = setInterval(() => (times = read()), CALM * 1000);
		return () => clearInterval(timer);
	});
	const there = $derived(trip.leg === 'there');
	const far = (meters: number) =>
		meters < 950 ? `${Math.max(Math.round(meters / 50), 1) * 50} m` : `${num(meters / 1000, 1)} km`;
	/** The preschool's time comes at first, and again once it gets close. */
	const closes = $derived(
		there && trip.stage !== 'waits' && (trip.seconds < FIRST || times.spare < CLOSE)
	);
	const says = $derived.by(() => {
		if (trip.stage === 'waits') return '';
		if (closes)
			return times.spare < 0 && trip.seconds > trip.closes
				? t.closed(times.closes)
				: t.closes(times.closes);
		return trip.next ? t.next(trip.next.name, far(trip.next.meters)) : t.mark;
	});
</script>

<div class="way" role="group" aria-label={t.label}>
	<p>
		<b>
			{#if trip.stage === 'waits'}{t.waits}{:else}
				<span class="where">
					{there ? t.there : t.back}<span class="at">{t.at}</span>{' '}
				</span>{times.at}
			{/if}
		</b>
		<span class={['next', { whole: closes }]}>{says}</span>
		<span class="score" title={t.score}>
			{trip.score}<small>/100</small>
		</span>
	</p>
	<div class="line">
		<Icon name="home" size={15} />
		<div role="progressbar" aria-label={t.progress} aria-valuenow={Math.round(trip.progress * 100)}>
			<i style:width="{trip.progress * 100}%"></i><span><Icon name="school" size={15} /></span>
		</div>
		<Icon name="home" size={15} />
	</div>
</div>

<style>
	.way {
		position: absolute;
		top: calc(var(--head) + 6px);
		left: clamp(12px, 2.4vw, 28px);
		/* While one drives, there are five buttons beside it. */
		width: min(400px, calc(100% - 268px));
		pointer-events: none;
		text-shadow: 0 1px 8px rgb(11 13 16 / 0.8);
	}
	p {
		display: flex;
		align-items: baseline;
		gap: 10px;
		font-size: 15px;
		line-height: 1.3;
		white-space: nowrap;
	}
	b {
		font-size: 17px;
		font-weight: 600;
	}
	.next {
		overflow: hidden;
		color: #c6ced5;
		text-overflow: ellipsis;
	}
	/* A time never gets cut. */
	b,
	.whole {
		flex: none;
	}
	.score {
		margin-left: auto;
		font-weight: 600;
	}
	small {
		color: #c6ced5;
		font-size: 12px;
		font-weight: 400;
	}
	.line {
		display: flex;
		align-items: center;
		gap: 6px;
		margin-top: 2px;
		color: #c6ced5;
	}
	[role='progressbar'] {
		position: relative;
		flex: 1;
		height: 4px;
		border-radius: 2px;
		background: rgb(243 245 246 / 0.28);
	}
	i {
		display: block;
		height: 100%;
		border-radius: 2px;
		background: var(--ink);
	}
	/* The preschool is halfway. */
	.line span {
		position: absolute;
		top: -6px;
		left: calc(50% - 7px);
		filter: drop-shadow(0 0 3px #0b0d10) drop-shadow(0 0 2px #0b0d10);
	}
	@media (max-width: 760px) and (min-height: 521px) {
		.way {
			width: calc(100% - 250px);
		}
		p {
			gap: 6px;
		}
		b {
			font-size: 15px;
		}
		.at,
		small {
			display: none;
		}
		.next {
			position: absolute;
			top: 42px;
			left: 0;
			font-size: 14px;
		}
		:global(.inside) .next {
			display: none;
		}
	}
	/* The bar takes most of the width there. */
	@media (max-height: 520px) {
		:global(.inside) .way {
			left: 12px;
			width: 72px;
		}
		:global(.inside) :is(.next, .where, .score, .line :global(svg)) {
			display: none;
		}
		:global(.inside) .way b {
			font-size: 15px;
		}
	}
</style>
