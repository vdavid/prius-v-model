<script lang="ts">
	/** Where the EGR's test stands in an app: drawn by us, since each app looks different. Only names and numbers that Toyota or the app use. */
	import type { Lang } from '../types';

	let { lang }: { lang: Lang } = $props();
	const words = $derived(
		lang === 'hu'
			? {
					says: 'Rajz egy telefonról: a listában a $31 EGR sor alatt a $BD teszt, mellette 19,50 kPa.',
					here: 'ez a szám kell',
					value: '19,50'
				}
			: {
					says: 'A drawing of a phone: in the list, below the line $31 EGR, test $BD, and beside it 19.50 kPa.',
					here: 'this is the number',
					value: '19.50'
				}
	);
</script>

<svg viewBox="0 0 260 214" role="img" aria-label={words.says}>
	<rect class="phone" x="2" y="2" width="256" height="240" rx="22" />
	<text class="title" x="20" y="34">Noncontinuous Monitors</text>
	<path class="line" d="M2 48H258M2 88H258M2 172H258" />
	<text class="other" x="20" y="73">$21 Catalyst</text>
	<rect class="this" x="8" y="94" width="244" height="72" rx="10" />
	<text x="20" y="116">$31 EGR</text>
	<text class="test" x="20" y="146">Test $BD</text>
	<text class="value" x="240" y="146">{words.value} kPa</text>
	<text class="here" x="240" y="116">{words.here}</text>
	<text class="other" x="20" y="197">$35 VVT</text>
</svg>

<style>
	svg {
		display: block;
		width: min(100%, 320px);
	}
	.phone {
		fill: var(--page);
		stroke: var(--quiet);
		stroke-width: 2;
	}
	.line {
		stroke: var(--line);
	}
	.this {
		fill: none;
		stroke: var(--point);
		stroke-width: 2.5;
	}
	text {
		fill: var(--ink);
		font-size: 14px;
	}
	.title {
		font-weight: 650;
	}
	.other {
		fill: var(--quiet);
	}
	.value,
	.here {
		text-anchor: end;
	}
	.value {
		font-size: 20px;
		font-weight: 650;
	}
	.here {
		fill: var(--point);
		font-size: 13px;
	}
</style>
