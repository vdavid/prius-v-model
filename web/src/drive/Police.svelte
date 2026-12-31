<script lang="ts">
	/** What the police want, in a line above the road. */
	import type { Word } from './patrol';

	let { word }: { word: Word } = $props();
</script>

<div class="note" role="status">
	{#if word.what === 'pass'}
		<p><b>Police behind you.</b> Keep to the right, and they’ll pass.</p>
	{:else if word.what === 'stop'}
		<p><b>The police want a word.</b> Slow down, and stop at the side.</p>
	{:else if word.what === 'talk'}
		<p>
			<b>“Good evening! That was {word.kmh}, and it’s {word.limit} here.</b> There are elk about tonight,
			so take it easy. Have a nice drive!”
		</p>
	{:else}
		<p><b>They got another call, and turned off.</b> Take it easy.</p>
	{/if}
</div>

<style>
	div {
		position: absolute;
		top: calc(var(--head) + 64px);
		left: 50%;
		width: max-content;
		max-width: min(540px, calc(100% - 32px));
		padding: 12px 20px;
		transform: translateX(-50%);
		border-left: 3px solid #3d74ff;
		border-radius: 12px;
		background: var(--glass);
		backdrop-filter: blur(14px);
		pointer-events: none;
	}
	b {
		font-weight: 600;
	}
	@media (max-width: 1340px) {
		div {
			top: calc(var(--head) + 150px);
		}
	}
	/* Below the bar, which is up there in the driver's seat, and above the car's displays. */
	:global(.inside) div {
		top: calc(var(--head) + 186px);
	}
	@media (max-width: 760px) and (min-height: 521px) {
		:global(.inside) div {
			top: calc(var(--head) + 260px);
		}
	}
	@media (max-height: 520px) {
		:global(.inside) div {
			top: calc(var(--head) + 106px);
			padding: 8px 16px;
		}
	}
</style>
