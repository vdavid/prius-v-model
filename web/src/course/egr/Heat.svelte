<script lang="ts">
	/** One cylinder, by eye: the same air and petrol each time, and more or less burned gas between them. */
	import type { Drawn } from '../types';

	let { values, says, lang }: Drawn = $props();
	const words = $derived(
		lang === 'hu'
			? { air: 'Levegő és benzin', gas: 'Kipufogógáz', hot: 'Ennyire forró az égés' }
			: { air: 'Air and petrol', gas: 'Exhaust gas', hot: 'How hot the burn gets' }
	);
	/** Fixed places, so that nothing jumps. */
	const DOTS = Array.from({ length: 100 }, (_, k) => ({
		x: 28 + ((0.618034 * k + 0.09 * Math.sin(12.9 * k) + 1) % 1) * 104,
		y: 36 + ((0.754878 * k + 0.09 * Math.sin(78.2 * k) + 1) % 1) * 62
	}));
	const AIR = 85;
	/** So many of all are orange as the slider says. */
	const gas = $derived(Math.round((AIR * values.gas) / (100 - values.gas)));
	const heat = $derived(1 - 0.035 * values.gas);
	const burn = $derived(`hsl(${8 + 40 * (1 - heat)} 100% ${56 + 14 * (1 - heat)}%)`);
</script>

<div>
	<svg viewBox="0 0 230 160" role="img" aria-label={says}>
		<defs>
			<radialGradient id="egr-heat" cx="50%" cy="0%" r="105%">
				<stop offset="0" stop-color={burn} stop-opacity={0.25 + 0.7 * heat} />
				<stop offset="1" stop-color={burn} stop-opacity="0" />
			</radialGradient>
		</defs>
		<path class="wall" d="M14 26v126M146 26v126M14 28Q14 10 34 10h92q20 0 20 18" />
		<rect x="20" y="18" width="120" height="86" rx="8" fill="url(#egr-heat)" />
		{#each DOTS.slice(0, AIR) as { x, y }, k (k)}<circle cx={x} cy={y} r="2.5" class="air" />{/each}
		{#each DOTS.slice(AIR, AIR + gas) as { x, y }, k (k)}
			<circle cx={x} cy={y} r="3.6" class="gas" />
		{/each}
		<path class="wall" d="M80 6v14M75 25h10" />
		<rect class="piston" x="18" y="106" width="124" height="30" rx="4" />
		<path class="ring" d="M18 114h124M18 121h124" />
		<rect class="tube" x="186" y="18" width="16" height="118" rx="8" />
		<rect
			x="186"
			y={18 + 118 * (1 - 0.92 * heat)}
			width="16"
			height={118 * 0.92 * heat}
			rx="8"
			fill={burn}
		/>
	</svg>
	<p><i class="air"></i>{words.air}</p>
	<p><i class="gas"></i>{words.gas}</p>
	<p><i style:background={burn}></i>{words.hot}</p>
</div>

<style>
	div {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 18px;
		font-size: 15px;
	}
	svg {
		width: 100%;
		margin-bottom: 8px;
	}
	.wall {
		fill: none;
		stroke: var(--quiet);
		stroke-width: 3;
		stroke-linecap: round;
	}
	.air {
		fill: #5aa8ff;
		background: #5aa8ff;
	}
	.gas {
		fill: #ffb27f;
		background: #ffb27f;
	}
	.piston {
		fill: #5d666f;
	}
	.ring {
		stroke: #2b3137;
		stroke-width: 2;
	}
	.tube {
		fill: var(--lifted);
	}
	p {
		display: flex;
		gap: 8px;
		align-items: center;
	}
	i {
		width: 11px;
		height: 11px;
		border-radius: 50%;
	}
</style>
