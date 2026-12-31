<script lang="ts">
	/** The throttle at a light foot, by eye. The same air gets in each time. What else fills the room decides how far it's open. */
	import type { Drawn } from '../types';

	let { values, says, lang }: Drawn = $props();
	const words = $derived(
		lang === 'hu'
			? { flap: 'Fojtószelep', room: 'Henger', pull: 'Ekkorát kell szívnia' }
			: { flap: 'Throttle', room: 'Cylinder', pull: 'How hard it has to suck' }
	);
	const DOTS = Array.from({ length: 80 }, (_, k) => ({
		x: 152 + ((0.618034 * k + 0.09 * Math.sin(12.9 * k) + 1) % 1) * 78,
		y: 30 + ((0.754878 * k + 0.09 * Math.sin(78.2 * k) + 1) % 1) * 62
	}));
	const AIR = 26;
	/** More orange dots than the slider's share would give, so that one sees the room fill. */
	const gas = $derived(Math.round(values.gas * 1.6));
	/** Degrees from shut. */
	const open = $derived(14 + 2.3 * values.gas);
	const pull = $derived(0.94 - 0.036 * values.gas);
</script>

<svg viewBox="0 0 250 176" role="img" aria-label={says}>
	<path class="wall" d="M6 42H140M6 80H140" />
	<path
		class="wall"
		d="M146 42V20Q146 12 154 12H230Q238 12 238 20V126M146 80V126M140 42H146M140 80H146"
	/>
	<rect class="piston" x="150" y="100" width="84" height="22" rx="3" />
	{#each [0, 1, 2] as k (k)}
		<path class="flow" d={`M${12 + k * 14} 54l7 7l-7 7`} />
	{/each}
	<g transform={`translate(82 61) rotate(${-90 + open})`}>
		<rect class="flap" x="-18" y="-2.5" width="36" height="5" rx="2.5" />
		<circle r="3.5" class="pin" />
	</g>
	{#each DOTS.slice(0, AIR) as { x, y }, k (k)}<circle cx={x} cy={y} r="2.8" class="air" />{/each}
	{#each DOTS.slice(AIR, AIR + gas) as { x, y }, k (k)}
		<circle cx={x} cy={y} r="3.5" class="gas" />
	{/each}
	<text x="82" y="100">{words.flap}</text>
	<text x="192" y="140">{words.room}</text>
	<text class="left" x="6" y="156">{words.pull}</text>
	<rect class="tube" x="6" y="162" width="232" height="9" rx="4.5" />
	<rect class="pull" x="6" y="162" width={232 * pull} height="9" rx="4.5" />
</svg>

<style>
	svg {
		width: 100%;
	}
	.wall,
	.flow {
		fill: none;
		stroke: var(--quiet);
		stroke-width: 3;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
	.flow {
		stroke: #5aa8ff;
	}
	.flap {
		fill: var(--ink);
	}
	.pin {
		fill: #0b0d10;
	}
	.piston {
		fill: #5d666f;
	}
	.air {
		fill: #5aa8ff;
	}
	.gas {
		fill: #ffb27f;
	}
	.tube {
		fill: var(--lifted);
	}
	.pull {
		fill: var(--ink);
	}
	text {
		fill: var(--ink);
		font-size: 10.5px;
		text-anchor: middle;
	}
	.left {
		text-anchor: start;
	}
</style>
