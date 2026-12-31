<script lang="ts">
	/** What happened to a tire, and what to do about it, in a line above the road. */
	import Icon from '../ui/Icon.svelte';
	import type { Tire } from './punctures';
	import { REAL } from './real';

	let { tire, kmh, change }: { tire: Tire & { ready: boolean }; kmh: number; change: () => void } =
		$props();
	/** For so many seconds, it tells what happened. */
	const TELLS = 10;
	const WHEELS = ['front left', 'front right', 'rear left', 'rear right'];
	const wheel = $derived(WHEELS[tire.wheel]);
	const fast = $derived(kmh > REAL.spare.kmh + 2);
</script>

{#if tire.doing === 'flat'}
	<div class="tire note" role="status">
		<p>
			{#if tire.since > TELLS}
				<b>Your {wheel} tire is flat.</b>
			{:else if tire.by === 'hedgehog'}
				<b>A hedgehog got your {wheel} tire.</b>
				<span class="more">
					It’s fine, only offended. It should be asleep in winter, and a real one couldn’t puncture
					a tire.
				</span>
			{:else if tire.by === 'nails'}
				<b>Nails from the roadworks got your {wheel} tire.</b>
			{:else}
				<b>A broken plank from the roadworks got your {wheel} tire.</b>
			{/if}
			<span class={{ short: tire.since < TELLS }}>Drive on slowly, or stop and change it.</span>
		</p>
		<button class="pill" disabled={!tire.ready} onclick={change}>
			<Icon name="tool" size={18} />
			{tire.ready ? 'Put the spare on' : 'Stop first'} <kbd>F</kbd>
		</button>
	</div>
{:else if tire.doing === 'spare' && (tire.since < TELLS || fast)}
	<div class="tire note" role="status">
		<p>
			{#if fast}
				<b>Too fast for the spare.</b> {REAL.spare.kmh} km/h is its limit.
			{:else}
				<b>That’s the spare.</b> It’s narrow, holds less, and is good for {REAL.spare.kmh} km/h at most.
				There’s no second one.
			{/if}
		</p>
	</div>
{/if}

<style>
	div {
		position: absolute;
		top: calc(var(--head) + 64px);
		left: 50%;
		display: flex;
		align-items: center;
		gap: 16px;
		width: max-content;
		max-width: min(640px, calc(100% - 32px));
		padding: 12px 20px;
		transform: translateX(-50%);
		border-left: 3px solid var(--fuel);
		border-radius: 12px;
		background: var(--glass);
		backdrop-filter: blur(14px);
	}
	b {
		font-weight: 600;
	}
	button {
		display: flex;
		flex: none;
		align-items: center;
		gap: 8px;
		min-height: 44px;
		white-space: nowrap;
	}
	button:disabled {
		opacity: 0.55;
	}
	kbd {
		padding: 0 0.5em;
		border-radius: 6px;
		background: var(--lifted);
		font: inherit;
		font-size: 0.88em;
	}
	@media (pointer: coarse) {
		kbd {
			display: none;
		}
	}
	@media (max-width: 1340px) {
		div {
			top: calc(var(--head) + 150px);
		}
	}
	/* The same places as the police's. */
	:global(.inside) div {
		top: calc(var(--head) + 186px);
	}
	/* In the seat of a phone's car, there's only room for what happened. */
	@media (max-aspect-ratio: 1), (max-height: 520px) {
		:global(.inside) .more {
			display: none;
		}
	}
	@media (max-width: 760px) and (min-height: 521px) {
		div {
			flex-direction: column;
			align-items: start;
			gap: 8px;
		}
		:global(.inside) div {
			top: calc(var(--head) + 260px);
		}
	}
	@media (max-height: 520px) {
		/* The button says it too. */
		.short {
			display: none;
		}
		div {
			top: calc(var(--head) + 56px);
			padding: 6px 14px;
			font-size: 14px;
		}
		:global(.inside) div {
			top: calc(var(--head) + 76px);
		}
	}
</style>
