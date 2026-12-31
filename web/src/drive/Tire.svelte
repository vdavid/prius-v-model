<script lang="ts">
	/** What happened to a tire, and what to do about it, in a line above the road. */
	import { T } from '../texts';
	import Icon from '../ui/Icon.svelte';
	import type { Tire } from './punctures';
	import { REAL } from './real';

	let { tire, kmh, change }: { tire: Tire & { ready: boolean }; kmh: number; change: () => void } =
		$props();
	/** For so many seconds, it tells what happened. */
	const TELLS = 10;
	const t = T.drive.tire;
	const wheel = $derived(T.drive.wheels[tire.wheel]);
	const fast = $derived(kmh > REAL.spare.kmh + 2);
</script>

{#if tire.doing === 'flat'}
	<div class="tire note" role="status">
		<p>
			{#if tire.since > TELLS}
				<b>{t.flat(wheel)}</b>
			{:else if tire.by === 'hedgehog'}
				<b>{t.hedgehog(wheel)}</b>
				<span class="more">{t.hedgehogMore}</span>
			{:else}
				<b>{tire.by === 'nails' ? t.nails(wheel) : t.plank(wheel)}</b>
			{/if}
			<span class={{ short: tire.since < TELLS }}>{t.todo}</span>
		</p>
		<button class="pill" disabled={!tire.ready} onclick={change}>
			<Icon name="tool" size={18} />
			{tire.ready ? t.put : t.stop} <kbd>F</kbd>
		</button>
	</div>
{:else if tire.doing === 'spare' && (tire.since < TELLS || fast)}
	<div class="tire note" role="status">
		<p>
			<b>{fast ? t.fast : t.spare}</b>
			{fast ? t.fastMore(REAL.spare.kmh) : t.spareMore(REAL.spare.kmh)}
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
