<script lang="ts">
	/**
	 * One narrow way with soot on its walls, and the valve behind it. The cooler has many such ways side by side. By eye, and how far the valve
	 * lifts is drawn far too big: from three quarters to fully open is what this is about, and to scale nobody would see it.
	 */
	import type { Drawn } from '../types';
	import { clogged } from './figures';

	let { values, run, says, lang }: Drawn = $props();
	const words = $derived(
		lang === 'hu'
			? {
					way: 'Szűk járat',
					soot: 'korom',
					valve: 'Szelep',
					most: 'jobban már nem nyílik',
					to: 'a hengerekhez'
				}
			: {
					way: 'Narrow way',
					soot: 'soot',
					valve: 'Valve',
					most: 'it can’t open farther',
					to: 'to the cylinders'
				}
	);
	const now = $derived(clogged(values.soot));
	/** How thick the soot is, of the 24 to the middle. */
	const thick = $derived(1 + 0.206 * values.soot);
	const top = $derived(bumps(70, thick, 1));
	const bottom = $derived(bumps(118, thick, -1));
	function bumps(wall: number, by: number, way: 1 | -1) {
		const at = Array.from({ length: 13 }, (_, k) => {
			const more = 1 + 0.16 * Math.sin(k * 2.3 + (way > 0 ? 0 : 1.4));
			return `${8 + k * 10.5} ${(wall + way * Math.min(by * more, 23)).toFixed(1)}`;
		});
		return `M8 ${wall}L${at.join('L')}L134 ${wall}Z`;
	}
	const MANY = 26;
	const count = $derived(Math.round((MANY * now.share) / 15));
	/** Clean, it's three quarters open. */
	const START = clogged(0).open;
	const [LOW, HIGH, SEAT] = [12, 56, 118];
	const lift = $derived(LOW + ((HIGH - LOW) * (now.open - START)) / (1 - START));
	const gap = $derived(SEAT - lift / 2);
	const spread = (k: number) => 94 + (((k * 7) % 5) - 2) * 0.22 * (25 - thick);
</script>

<svg viewBox="0 0 270 176" role="img" aria-label={says}>
	<path class="wall" d="M8 70H140V44H222V118M8 118H158M202 118H222M158 118V156M202 118V156" />
	<path class="soot" d={top} />
	<path class="soot" d={bottom} />
	<path class="most" d={`M146 ${SEAT - HIGH - 4}H214`} />
	{#each { length: count } as _, k (k)}
		<circle
			r="3"
			class={{ gas: true, run }}
			cx={run ? 0 : 14 + ((k * 0.618) % 1) * 120}
			cy={run ? 0 : spread(k)}
			style:--late={`${(-k * 3.2) / Math.max(count, 1)}s`}
			style:offset-path={run
				? `path("M6 ${spread(k)} H132 Q146 ${spread(k)} 156 ${gap} Q180 ${gap + 4} 180 132 V164")`
				: null}
		/>
	{/each}
	<g class="valve" transform={`translate(0 ${-lift})`}>
		<path class="stem" d={`M180 ${SEAT - 4}V60`} />
		<path class="disc" d={`M154 ${SEAT - 4}H206`} />
	</g>
	<path class="arrow" d={`M240 ${SEAT - 4}V${SEAT - lift + 2}m-6 8l6 -8l6 8`} />
	<text x="70" y="137">{words.way}</text>
	{#if values.soot >= 45}<text class="inside" x="70" y="85">{words.soot}</text>{/if}
	<text class="name" x="132" y="38">{words.valve}</text>
	{#if now.open > 0.99}<text class="limit" x="132" y="55">{words.most}</text>{/if}
	<text x="180" y="172">{words.to}</text>
</svg>

<style>
	svg {
		width: 100%;
	}
	.wall,
	.stem,
	.disc,
	.arrow,
	.most {
		fill: none;
		stroke: var(--quiet);
		stroke-width: 3;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
	.most {
		stroke-width: 1.5;
		stroke-dasharray: 3 5;
	}
	.stem,
	.disc,
	.arrow {
		stroke: var(--point);
	}
	.disc {
		stroke-width: 8;
	}
	.soot {
		fill: #8a6146;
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
		font-size: 11.5px;
		text-anchor: middle;
	}
	.name,
	.limit {
		fill: var(--point);
		text-anchor: end;
	}
	.name {
		font-weight: 650;
	}
	.inside {
		font-size: 10.5px;
	}
</style>
