<script lang="ts">
	import icons from '../icons.json';

	let { name, size = 22 }: { name: keyof typeof icons; size?: number } = $props();
</script>

<svg viewBox="0 0 24 24" width={size} height={size} aria-hidden="true">
	<path d={icons[name]} />
</svg>

<style>
	svg {
		display: block;
		flex: none;
		fill: none;
		stroke: currentcolor;
		stroke-width: 1.7;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
</style>
