<script lang="ts">
	/** One narrow way with soot on its walls, and the valve behind it. The cooler has many such ways side by side. By eye. */
	import type { Drawn } from '../types';
	import { clogged } from './figures';

	let { values, run, says, lang }: Drawn = $props();
	const words = $derived(
		lang === 'hu'
			? { way: 'Szűk járat', valve: 'Szelep', to: 'a hengerekhez' }
			: { way: 'Narrow way', valve: 'Valve', to: 'to the cylinders' }
	);
	const now = $derived(clogged(values.soot));
	/** How thick the soot is, of the 20 to the middle. */
	const thick = $derived(1 + 0.172 * values.soot);
	const top = $derived(bumps(40, thick, 1));
	const bottom = $derived(bumps(80, thick, -1));
	function bumps(wall: number, by: number, way: 1 | -1) {
		const at = Array.from({ length: 13 }, (_, k) => {
			const more = 1 + 0.16 * Math.sin(k * 2.3 + (way > 0 ? 0 : 1.4));
			return `${8 + k * 10.5} ${(wall + way * Math.min(by * more, 19.2)).toFixed(1)}`;
		});
		return `M8 ${wall}L${at.join('L')}L134 ${wall}Z`;
	}
	const MANY = 26;
	const count = $derived(Math.round((MANY * now.share) / 15));
	const lift = $derived(3 + 19 * now.open);
</script>

<svg viewBox="0 0 250 140" role="img" aria-label={says}>
	<path class="wall" d="M8 40H176M8 80H160M176 40H238M160 80V118M200 80V118M200 80H238" />
	<path class="soot" d={top} />
	<path class="soot" d={bottom} />
	<g transform={`translate(0 ${-lift})`}>
		<path class="stem" d="M180 80V14" />
		<path class="disc" d="M158 80H202" />
	</g>
	{#each { length: count } as _, k (k)}
		<circle
			r="2.7"
			class={{ gas: true, run }}
			cx={run ? 0 : 14 + ((k * 0.618) % 1) * 120}
			cy={run ? 0 : 60 + (((k * 7) % 5) - 2) * 0.1 * (20 - thick)}
			style:--late={`${(-k * 3.2) / Math.max(count, 1)}s`}
			style:offset-path={run
				? `path("M6 ${60 + (((k * 7) % 5) - 2) * 0.22 * (21 - thick)} H140 Q180 58 180 82 V128")`
				: null}
		/>
	{/each}
	<text x="70" y="102">{words.way}</text>
	<text x="214" y="22">{words.valve}</text>
	<text x="180" y="135">{words.to}</text>
</svg>

<style>
	svg {
		width: 100%;
	}
	.wall,
	.stem,
	.disc {
		fill: none;
		stroke: var(--quiet);
		stroke-width: 3;
		stroke-linecap: round;
	}
	.stem,
	.disc {
		stroke: var(--ink);
	}
	.disc {
		stroke-width: 6;
	}
	.soot {
		fill: #6b4a35;
	}
	.gas {
		fill: #ffb27f;
	}
	.run {
		animation: through 3.2s linear infinite;
		animation-delay: var(--late);
	}
	@keyframes through {
		from {
			offset-distance: 0%;
		}
		to {
			offset-distance: 100%;
		}
	}
	text {
		fill: var(--ink);
		font-size: 10.5px;
		text-anchor: middle;
	}
</style>
