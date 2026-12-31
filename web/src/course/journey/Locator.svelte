<script lang="ts">
	/** The car from above, small, with where one stands and where one looks: so that nobody gets lost at a close look. */
	import type { At } from '../../lab/stage';
	import type { Lang } from '../types';
	import { WORDS } from '../words';

	let { eye, aim, lang }: { eye: At; aim: At; lang: Lang } = $props();
	/** Front is up, so the car's left is on the left. Ten units a meter. */
	const spot = ([x, , z]: At) => [-x * 10, -z * 10];
	const to = $derived(spot(aim));
	const angle = $derived.by(() => {
		const [x, y] = spot(eye);
		return (Math.atan2(y - to[1], x - to[0]) * 180) / Math.PI;
	});
	const far = $derived(Math.min(Math.hypot(eye[0] - aim[0], eye[2] - aim[2]) * 10, 22));
</script>

<svg viewBox="-26 -47 52 76" role="img" aria-label={WORDS[lang].map}>
	<path
		class="car"
		d="M-6 -22.5Q0 -24.5 6 -22.5Q8.6 -21 8.8 -16V17Q8.6 22 6.5 22.8Q0 24 -6.5 22.8Q-8.6 22 -8.8 17V-16Q-8.6 -21 -6 -22.5Z"
	/>
	<path
		class="glass"
		d="M-7 -10Q0 -13.5 7 -10L6 -5.5Q0 -7.5 -6 -5.5ZM-6 18Q0 19.5 6 18L6.6 21Q0 22 -6.6 21Z"
	/>
	<g transform={`translate(${to.join(' ')}) rotate(${angle})`}>
		<path class="view" d={`M${far} 0L0 ${-far * 0.3 - 1}V${far * 0.3 + 1}Z`} />
		<circle class="eye" cx={far} r="2.4" />
	</g>
	<circle class="aim" cx={to[0]} cy={to[1]} r="1.8" />
	<text y="-39">{WORDS[lang].front}</text>
</svg>

<style>
	svg {
		position: absolute;
		bottom: 6px;
		left: 6px;
		width: 66px;
		border-radius: 12px;
		background: var(--glass);
		pointer-events: none;
	}
	text {
		fill: var(--quiet);
		font-size: 9px;
		text-anchor: middle;
	}
	.car {
		fill: #2a323a;
		stroke: #7b8791;
		stroke-width: 0.8;
	}
	.glass {
		fill: #11161b;
	}
	.view {
		fill: rgb(255 255 255 / 0.22);
	}
	.eye {
		fill: var(--ink);
	}
	.aim {
		fill: var(--point);
	}
	@media (min-width: 900px) {
		svg {
			width: 96px;
		}
	}
</style>
